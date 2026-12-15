"""Execute one submitted function per disposable, offline container. Never run on the host."""
import asyncio
from concurrent.futures import ThreadPoolExecutor
import json
import logging
import math
import random
import sys
from types import SimpleNamespace as Obj
from unittest.mock import Mock

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from opentelemetry.trace import SpanKind, StatusCode

sink = InMemorySpanExporter()
finished = sink.get_finished_spans
lifecycle = []


class Provider(TracerProvider):
    def force_flush(self, *args, **kwargs):
        lifecycle.append(('flush', len(finished())))
        return super().force_flush(*args, **kwargs)

    def shutdown(self):
        lifecycle.append(('shutdown', len(finished())))
        return super().shutdown()


provider = Provider(shutdown_on_exit=False)
provider.add_span_processor(SimpleSpanProcessor(sink))
trace.set_tracer_provider(provider)
tracer = trace.get_tracer('checkout')
current = trace.get_current_span
secret = 'PRIVATE_PAYLOAD_423'


def one():
    spans = finished()
    assert len(spans) == 1, 'span count or lifetime'
    return spans[0]


def raises(action, exc):
    try:
        action()
    except exc:
        return
    raise AssertionError('lost exception')


def genai(name, fn, fail):
    session, model = ('s-99', 'mini') if not fail else ('s-65', 'large')
    client = Mock()
    op, identifier, kind = 'chat', model, SpanKind.CLIENT
    attrs = {}
    with tracer.start_as_current_span('incoming') as parent:
        if name == 'chat':
            call = client.chat.completions.create
            call.return_value = Obj(choices=[Obj(message=Obj(content=secret))], usage=Obj(prompt_tokens=31, completion_tokens=9))
            if '--sdk-fields' in sys.argv or '--lifecycle' in sys.argv:
                call.return_value.model = model
                call.return_value.id = 'chatcmpl-example'
                call.return_value.choices[0].finish_reason = 'stop'
            assert fn(client, model, [secret], session) == secret, 'return'
            call.assert_called_once_with(model=model, messages=[secret])
            attrs = {'usage.input_tokens': 31, 'usage.output_tokens': 9}
        elif name == 'embed':
            op = 'embeddings'
            call = client.embeddings.create
            call.return_value = Obj(data=[Obj(embedding=[42.123, 99.456])])
            if '--sdk-fields' in sys.argv:
                call.return_value.model = model
                call.return_value.usage = Obj(prompt_tokens=8, total_tokens=8)
            assert fn(client, model, secret, session) == [42.123, 99.456], 'return'
            call.assert_called_once_with(model=model, input=secret)
        elif name == 'retrieve':
            op, identifier = 'retrieval', 'catalog'
            client.search.return_value = [secret]
            assert fn(client, identifier, secret, session) == [secret], 'return'
            client.search.assert_called_once_with(identifier, secret, limit=3)
            attrs = {'data_source.id': identifier}
        elif name == 'update_seat':
            op, identifier, kind = 'execute_tool', name, SpanKind.INTERNAL
            ctx = Obj(context=Obj(session=session, flight_number=None if fail else 'A3'))
            def invoke():
                return asyncio.run(fn(ctx, secret, '18D'))
            if fail:
                raises(invoke, AssertionError)
            else:
                assert invoke() == f'Updated seat to 18D for confirmation number {secret}', 'return'
                assert (ctx.context.seat_number, ctx.context.confirmation_number) == ('18D', secret), 'side effect'
            attrs = {'tool.name': name}
        elif name == 'stream_reply':
            def chunks():
                yield secret
                if fail:
                    raise ValueError('interrupted')
                yield 'last'
            client.stream.return_value = chunks()
            it = fn(client, model, [secret], session)
            assert next(it) == secret and not finished(), 'stream lifetime'
            if fail:
                raises(lambda: next(it), ValueError)
                assert one().status.status_code == StatusCode.ERROR, 'status'
            else:
                assert list(it) == ['last'], 'stream contents'
            client.stream.assert_called_once_with(model, [secret])
        else:
            op, identifier, kind = 'invoke_agent', 'planner', SpanKind.INTERNAL
            client.name = identifier
            client.invoke.return_value = secret
            if fail:
                client.invoke.side_effect = LookupError('not found')
                raises(lambda: fn(client, secret, session), LookupError)
            else:
                assert fn(client, secret, session) == secret, 'return'
            client.invoke.assert_called_once_with(secret)
            assert lifecycle == [('flush', 1)], 'flush boundary'
            attrs = {'agent.name': identifier}
        if '--lifecycle' in sys.argv and name != 'run_agent':
            assert not lifecycle, 'per-request flush or shutdown'
        span = one()
        serialized = span.to_json()
        assert all(s not in serialized for s in (secret, '42.123', '18D')), 'payload captured'
        assert span.parent == parent.get_span_context(), 'parent'
        assert span.name == f'{op} {identifier}', 'name'
        assert span.kind == kind or (op == 'invoke_agent' and span.kind == SpanKind.CLIENT), 'kind'
        if op in ('chat', 'embeddings'):
            attrs['request.model'] = model
        attrs.update({'operation.name': op, 'conversation.id': session})
        for key, value in attrs.items():
            assert span.attributes.get('gen_ai.' + key) == value, key


def migration(name, fn, fail, env):
    with tracer.start_as_current_span('worker') as parent:
        context = parent.get_span_context()
        tid, sid = f'{context.trace_id:032x}', f'{context.span_id:016x}'
        if name == 'ListRecommendations':
            rpc = Mock()
            observed = []
            def products(_):
                observed.append(current().get_span_context())
                if fail:
                    raise ValueError('down')
                return Obj(products=[Obj(id=i) for i in range(10)])
            rpc.ListProducts.side_effect = products
            env.update(product_catalog_stub=rpc, logger=Mock(), random=random,
                       demo_pb2=Obj(Empty=Obj, ListRecommendationsResponse=lambda: Obj(product_ids=[])))
            def invoke():
                return fn(None, Obj(product_ids=[0, 1]), None)
            if fail:
                raises(invoke, ValueError)
                assert one().status.status_code == StatusCode.ERROR, 'status'
            else:
                items = invoke().product_ids
                assert len(items) == len(set(items)) == 5 and set(items) <= set(range(2, 10)), 'behavior'
                env['logger'].info.assert_called_once()
            assert observed == [one().context] and one().parent == context, 'rpc parent'
        elif name == 'queue_lookup':
            with ThreadPoolExecutor(1) as pool:
                def find(item):
                    assert current().get_span_context() == context, 'thread context'
                    if fail:
                        raise ValueError()
                    return item
                future = fn(pool, find, 'book')
                if fail:
                    raises(future.result, ValueError)
                else:
                    assert future.result() == 'book', 'future'
                assert not pool.submit(current).result().get_span_context().is_valid, 'context leak'
                assert not finished(), 'extra span'
        elif name == 'send_job':
            bus, headers = Mock(), {'sku': 'b'}
            fn(bus, headers, 'book')
            bus.publish.assert_called_once_with('book', {'sku': 'b', 'traceparent': f'00-{tid}-{sid}-01'})
            assert headers == {'sku': 'b'} and not finished(), 'mutated caller'
        elif name == 'receive_job':
            header = '00-' + 'a'*32 + '-' + 'b'*16 + '-01'
            def apply(item):
                assert current().get_span_context().trace_id == int('a'*32, 16), 'incoming context'
                if fail:
                    raise ValueError()
                return item
            def invoke():
                return fn({'traceparent': header}, 'book', apply)
            if fail:
                raises(invoke, ValueError)
            else:
                assert invoke() == 'book', 'return'
            assert one().kind == SpanKind.CONSUMER and one().parent.span_id == int('b'*16, 16), 'consumer parent'
        elif name == 'log_order':
            logger = logging.Logger('orders')
            records = []
            logger.handle = records.append
            fn(logger, 52)
            assert (records[0].trace_id, records[0].span_id) == (tid, sid), 'correlation'
        else:
            def process():
                assert current() is not parent, 'missing job span'
                if fail:
                    raise ValueError()
                return 42
            if fail:
                raises(lambda: fn(process, provider), ValueError)
            else:
                assert fn(process, provider) == 42, 'return'
            assert lifecycle == [('shutdown', 1)], 'shutdown boundary'
        assert current() is parent, 'context not restored'
    if name == 'log_order':
        fn(logger, 62)
        assert len(records) == 2 and [r.order_id for r in records] == [52, 62], 'log record'
        assert all(r.getMessage() == 'order ready' for r in records), 'message'
        assert not any(hasattr(records[-1], k) for k in ('trace_id', 'span_id')), 'invalid context'


def wide(name, fn, fail):
    out = Mock()
    expected = {}
    with tracer.start_as_current_span('checkout'):
        if name == 'record_checkout':
            fn(out, 't42', 'pro', 'west', 'v8')
            expected = dict(tenant='t42', plan='pro', region='west', release='v8')
            metric = out.add
            labels, value = dict(plan='pro', region='west'), 1
        elif name == 'cache_lookup':
            out.get.return_value = None if fail else 0
            assert fn(out, secret, 't9', False) == out.get.return_value, 'return'
            out.get.assert_called_once_with(secret)
            expected = dict(tenant='t9', flag=False, hit=not fail)
        elif name == 'read_cart':
            products = [secret, secret, 'b']
            if fail:
                out.side_effect = [1, ValueError()]
                raises(lambda: fn(out, products), ValueError)
            else:
                out.side_effect = [1, 2, 3]
                assert fn(out, products) == [1, 2, 3], 'return'
            expected = dict(calls=2 if fail else 3)
            assert out.call_count == expected['calls'], 'call count'
        elif name == 'charge':
            if fail:
                out.pay.side_effect = ValueError()
                raises(lambda: fn(out, 29, 'USD', 'card'), ValueError)
            else:
                assert fn(out, 29, 'USD', 'card') is out.pay.return_value, 'return'
            out.pay.assert_called_once_with(29, 'USD', 'card')
            expected = dict(amount=29, currency='USD', method='card', outcome='failure' if fail else 'success')
        elif name == 'record_duration':
            fn(out, 143, 'r89', '/search', 'v9')
            expected = dict(request_id='r89', route='/search', version='v9')
            metric = out.record
            labels, value = dict(route='/search'), 143
        else:
            assert fn(out, 'q1', 3, 'm8') is out.return_value, 'return'
            out.assert_called_once_with('q1', 'm8')
            expected = dict(queue='q1', attempt=3, msg_id='m8')
    span = one()
    assert secret not in span.to_json(), 'payload captured'
    for key, value_expected in expected.items():
        assert span.attributes.get(key) == value_expected, key
    if name in ('record_duration', 'record_checkout'):
        metric.assert_called_once()
        args, kwargs = metric.call_args
        assert (args[0] if args else kwargs.get('amount', kwargs.get('value'))) == value, 'metric value'
        assert (args[1] if len(args)>1 else kwargs.get('attributes')) == labels, 'metric labels'


def slo(name, fn):
    def event(status, parent=None, route='/checkout'):
        return dict(status=status, parent_id=parent, route=route)
    examples = {
        'availability': [(([event(404), event(200), event(None), event(500), event(503, 'p'), event(200, route='/health')],), .5), (([event(200, 'p')],), None)],
        'latency': [(([500, 200, 501, None],), .5), (([],), None)],
        'pooled': [(([(1, 2), (8, 8), (0, 0)],), .9), (([(0, 0)],), None)],
        'burn': [((955, 1000, .999), 45), ((0, 0, .999), None), ((100, 100, .99), 0)],
        'page': [((a, b), expected) for a, b, expected in [(None, 20, False), (15, None, False), (14.4, 16, False), (15, 15, True), (20, 1, False)]],
        'remaining': [((1000, 8, .99), .2), ((1000, 14, .99), -.4), ((0, 0, .99), None)],
    }
    for args, expected in examples[name]:
        got = fn(*args)
        assert (got is expected if expected is None or type(expected) is bool else math.isclose(got, expected)), 'value'


def check(name, source, group):
    env = dict(trace=trace, tracer=tracer, provider=provider)
    exec('from __future__ import annotations\n' + source, env)
    fn = env[name]
    if name in ('support', 'search', 'handoff', 'fulfill', 'quote', 'checkout'):
        sys.path.insert(0, '/app')
        from boundaries import workflow
        return workflow(name, env, sys.modules[__name__])
    if group == 'slos-and-triggers':
        return slo(name, fn)
    for fail in (False, True):
        if fail and name == 'finish_job':
            new_sink = InMemorySpanExporter()
            fresh = Provider(shutdown_on_exit=False)
            fresh.add_span_processor(SimpleSpanProcessor(new_sink))
            globals().update(provider=fresh, tracer=fresh.get_tracer('checkout'),
                             sink=new_sink, finished=new_sink.get_finished_spans)
            env.update(provider=provider, tracer=tracer)
        sink.clear()
        lifecycle.clear()
        if group == 'otel-genai-instrumentation':
            genai(name, fn, fail)
        elif group == 'otel-migration':
            migration(name, fn, fail, env)
        else:
            wide(name, fn, fail)


if __name__ == '__main__':
    import os
    if not os.path.exists('/.dockerenv') or os.getuid() == 0:
        sys.exit('Use the isolated runner.')
    name, source, group = json.load(sys.stdin)
    try:
        check(name, source, group)
    except BaseException as err:
        print(json.dumps([False, type(err).__name__, str(err)[:180]]))
    else:
        print(json.dumps([True]))
