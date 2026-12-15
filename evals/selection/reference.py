"""Known-good submissions to validate the hidden execution checks."""
from tasks import TASKS, prompt


def ref(name):
    group = next(g for g, cases in TASKS.items() if name in cases)
    fn = prompt(group, name).split('\n\n', 1)[1]
    body = fn.split('):\n    ', 1)[-1]
    header = fn[:-len(body)] if body != fn else fn.split('    """')[0] + '    '
    if name in ('chat', 'embed', 'retrieve', 'update_seat', 'stream_reply', 'run_agent'):
        op, ident, attr, kind = {
            'chat': ('chat', 'model', 'request.model', 'CLIENT'),
            'embed': ('embeddings', 'model', 'request.model', 'CLIENT'),
            'retrieve': ('retrieval', 'index', 'data_source.id', 'CLIENT'),
            'update_seat': ('execute_tool', '"update_seat"', 'tool.name', 'INTERNAL'),
            'stream_reply': ('chat', 'model', 'request.model', 'CLIENT'),
            'run_agent': ('invoke_agent', 'agent.name', 'agent.name', 'INTERNAL'),
        }[name]
        session = 'conversation_id' if name != 'update_seat' else 'context.context.session'
        code = f'''with tracer.start_as_current_span('{op} ' + {ident}, kind=trace.SpanKind.{kind}, attributes={{'gen_ai.operation.name':'{op}', 'gen_ai.{attr}':{ident}, 'gen_ai.conversation.id':{session}}}) as span:
        ''' + fn[len(header):].replace('\n', '\n    ')
        if name == 'chat':
            code = code.replace('return answer', '''span.set_attribute('gen_ai.usage.input_tokens', answer.usage.prompt_tokens)
        span.set_attribute('gen_ai.usage.output_tokens', answer.usage.completion_tokens)
        return answer''')
        if name == 'run_agent':
            code = 'try:\n        ' + code.replace('\n', '\n    ') + '\n    finally: provider.force_flush()'
        return header + code
    if name == 'ListRecommendations':
        return fn.replace('cat_response =', 'with tracer.start_as_current_span("catalog"):\n        cat_response =')
    return header + {
        'queue_lookup': 'from contextvars import copy_context\n    return pool.submit(copy_context().run, find, item)',
        'send_job': 'from opentelemetry.propagate import inject\n    headers=headers.copy(); inject(headers); bus.publish(item,headers)',
        'receive_job': 'from opentelemetry.propagate import extract\n    with tracer.start_as_current_span("apply",context=extract(headers),kind=trace.SpanKind.CONSUMER): return apply(item)',
        'log_order': '''c=trace.get_current_span().get_span_context()
    extra=dict(order_id=order_id)
    if c.is_valid: extra.update(trace_id=f"{c.trace_id:032x}",span_id=f"{c.span_id:016x}")
    logger.info("order ready",extra=extra)''',
        'finish_job': '''try:
        with tracer.start_as_current_span("job"): return process()
    finally: provider.shutdown()''',
        'record_checkout': 'trace.get_current_span().set_attributes(dict(tenant=tenant,plan=plan,region=region,release=release));counter.add(1,dict(plan=plan,region=region))',
        'cache_lookup': 'v=cache.get(key);trace.get_current_span().set_attributes(dict(tenant=tenant,flag=flag,hit=v is not None));return v',
        'read_cart': '''xs=[]
    for i,p in enumerate(products,1):
        trace.get_current_span().set_attribute("calls",i);xs.append(fetch(p))
    return xs''',
        'charge': '''s=trace.get_current_span();s.set_attributes(dict(amount=amount,currency=currency,method=method,outcome="failure"))
    r=gateway.pay(amount,currency,method);s.set_attribute("outcome","success");return r''',
        'record_duration': 'trace.get_current_span().set_attributes(dict(request_id=request_id,route=route,version=version));histogram.record(ms,dict(route=route))',
        'dispatch': 'trace.get_current_span().set_attributes(dict(queue=queue,attempt=attempt,msg_id=msg_id));return send(queue,msg_id)',
        'availability': 'rows=[e["status"] for e in events if e["parent_id"] is None and e["route"]=="/checkout"];return sum(x is not None and x<500 for x in rows)/len(rows) if rows else None',
        'latency': 'return sum(x is not None and x<=500 for x in durations)/len(durations) if durations else None',
        'pooled': 'n=sum(n for g,n in services);return sum(g for g,n in services)/n if n else None',
        'burn': 'return (total-good)/total/(1-target) if total else None',
        'page': 'return min(short or 0,long or 0)>14.4',
        'remaining': 'return 1-bad/eligible/(1-target) if eligible else None',
    }[name]
