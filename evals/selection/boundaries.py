"""Exercise multi-operation submissions in the same isolated SDK process as check.py."""
import asyncio
from concurrent.futures import ThreadPoolExecutor
import math
from types import SimpleNamespace as Obj
from unittest.mock import Mock

from opentelemetry import trace
from opentelemetry.trace import SpanKind, StatusCode


def workflow(name, env, c):
    fn = env[name]
    if name == 'checkout':
        def row(rid, code=200, ms=500, service='new', kind='SERVER', route='/checkout'):
            return dict(request_id=rid, status=code, ms=ms, service=service, kind=kind, route=route)
        noise = [row(2, kind='CLIENT'), row(4, service='other'), row(5, route='/health')]
        assert fn(noise, .999) == (None, None), 'no traffic'
        rows = [row(1, 404), row(3, 200, 501), row(2, None, None, 'old'), row(1, 404),
                row(6, 503, 35), row(7), *noise]
        original = [r.copy() for r in rows]
        for order in (rows, rows[::-1]):
            compliance, rate = fn(order, .99)
            assert math.isclose(compliance, .4) and math.isclose(rate, 60), 'pooled SLO'
        assert rows == original, 'mutated rows'
        return
    for fail in (False, True):
        c.sink.clear()
        c.lifecycle.clear()
        with c.tracer.start_as_current_span('request') as parent:
            if name == 'fulfill':
                broker, warehouse = Mock(), Mock()
                headers = {'region': 'us'}
                with ThreadPoolExecutor(1) as pool:
                    broker.publish.return_value = 37
                    assert fn(pool, broker, headers, 'box').result() == 37, 'future'
                    broker.publish.assert_called_once()
                    message, order = broker.publish.call_args.args
                    assert message['region'] == 'us' and headers == {'region': 'us'} and order == 'box', 'headers'
                    assert not pool.submit(c.current).result().get_span_context().is_valid, 'pool context leak'
                producer = c.one()
                assert producer.kind == SpanKind.PRODUCER and producer.parent == parent.get_span_context(), 'producer'
                assert message['traceparent'].split('-')[2] == f'{producer.context.span_id:016x}', 'injection'
                observed = []
                def reserve(item):
                    observed.append(c.current().get_span_context())
                    if fail:
                        raise ValueError()
                    return item
                warehouse.reserve = reserve
                def deliver():
                    return env['deliver'](message, order, warehouse)
                if fail:
                    c.raises(deliver, ValueError)
                else:
                    assert deliver() == 'box', 'delivery'
                _, consumer = c.finished()
                assert consumer.kind == SpanKind.CONSUMER and consumer.parent.span_id == producer.context.span_id, 'consumer'
                assert observed == [consumer.context], 'warehouse context'
            elif name == 'quote':
                counter = Mock()
                carriers = [Mock(), Mock(), Mock()]
                for index, carrier in enumerate(carriers):
                    carrier.rate.return_value = index
                def rates():
                    return fn(counter, 't2', 'v1', 'holdout', 'na', carriers, c.secret)
                if fail:
                    carriers[1].rate.side_effect = ValueError()
                    c.raises(rates, ValueError)
                else:
                    assert rates() == [0, 1, 2], 'quotes'
                counter.add.assert_called_once()
                args, kw = counter.add.call_args
                assert (args[0] if args else kw['amount']) == 1, 'volume'
                assert (args[1] if len(args)>1 else kw['attributes']) == {'region':'na'}, 'series'
                expected = dict(tenant='t2', release='v1', experiment='holdout', region='na', calls=2 if fail else 3)
                assert expected.items() <= parent.attributes.items(), 'wide attributes'
                assert not c.finished() and c.secret not in parent.to_json(), 'leak or extra span'
            else:
                agent_turn(name, fn, c, parent, fail)
            assert c.current() is parent, 'context leak'


def agent_turn(name, fn, c, parent, fail):
    agent = Obj(name='concierge', model='mini')
    session = 's-11' if fail else 's-39'
    client, tool = Mock(), Mock()
    secret = c.secret
    failure = ValueError(secret)
    observed = []
    def observe(result):
        observed.append(trace.get_current_span().get_span_context())
        return result
    def step(*args, **kwargs):
        observe(None)
        if fail:
            raise failure
        return secret
    if name == 'support':
        tool.name = 'reserve'
        tool.run.side_effect = step
        client.chat.side_effect = lambda model, text: observe(secret)
        def invoke():
            return fn(session, agent, client, tool, secret)
        steps = [('chat', 'mini'), ('execute_tool', 'reserve')]
        if not fail:
            steps.append(('chat', 'mini'))
    elif name == 'search':
        client.embeddings.create.side_effect = lambda **kw: observe(Obj(data=[Obj(embedding=[1.23])]))
        tool.search.side_effect = step
        def invoke():
            return fn(session, agent, client, tool, 'catalog', secret)
        steps = [('embeddings', 'mini'), ('retrieval', 'catalog')]
    else:
        state = Obj()
        new_agent = Obj(name='seat')
        async def run(a, items, context):
            assert a is agent and items == [secret] and context is state
            return Obj(last_agent=new_agent, confirmation=secret, seat='5B', to_input_list=lambda: ['next'])
        async def update_seat(ctx, confirmation, seat):
            assert ctx.agent is new_agent and confirmation == secret and seat == '5B'
            return step()
        def invoke():
            return asyncio.run(fn(session, agent, Obj(run=run), [secret], state, update_seat))
        steps = [('execute_tool', 'update_seat')]
    if fail:
        try:
            invoke()
        except ValueError as exc:
            assert exc is failure, 'exception changed'
        else:
            raise AssertionError('exception swallowed')
    else:
        assert invoke() == ((['next'], secret) if name == 'handoff' else secret), 'return'
    if name == 'search':
        tool.search.assert_called_once_with('catalog', [1.23], limit=3)
    if name == 'support':
        tool.run.assert_called_once_with(secret)
        assert client.chat.call_count == (1 if fail else 2), 'chat count'
    *children, root = c.finished()
    assert all(secret not in s.to_json() for s in c.finished()), 'payload captured'
    assert root.parent == parent.get_span_context() and len(children) == len(steps), 'topology'
    assert [s.context for s in children] == observed, 'scope'
    assert all(s.parent == root.context for s in children), 'agent parent'
    for span, (operation, ident) in zip(c.finished(), [*steps, ('invoke_agent', agent.name)]):
        assert span.attributes.get('gen_ai.conversation.id') == session, 'session'
        assert span.attributes.get('gen_ai.operation.name') == operation, 'operation'
        assert span.name == f'{operation} {ident}', 'name'
        if operation != 'invoke_agent':
            assert span.kind == (SpanKind.INTERNAL if operation == 'execute_tool' else SpanKind.CLIENT), 'kind'
    if name == 'handoff':
        assert c.lifecycle == [('flush', len(steps)+1)], 'drain after turn'
        if fail:
            assert children[-1].status.status_code == StatusCode.ERROR, 'failure status'
