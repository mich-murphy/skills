"""Positive controls for the workflow checks."""
from workflows import TASKS
from tasks import GENAI


def ref(name):
    if name in TASKS[GENAI]:
        header = TASKS[GENAI][name][1].splitlines()[0]
        steps = {
            'support': '''with op('chat', agent.model): action = client.chat(agent.model, question)
            with op('execute_tool', tool.name): result = tool.run(action)
            with op('chat', agent.model): return client.chat(agent.model, result)''',
            'search': '''with op('embeddings', agent.model): vector = client.embeddings.create(model=agent.model,input=text).data[0].embedding
            with op('retrieval', collection): return store.search(collection,vector,limit=3)''',
            'handoff': '''result=await Runner.run(agent,items,context=context)
            context.agent=result.last_agent
            with op('execute_tool','update_seat'):
                seat=await update_seat(context,result.confirmation,result.seat)
            return result.to_input_list(),seat''',
        }
        return header + '''
    from contextlib import contextmanager
    @contextmanager
    def op(operation, ident):
        kind=trace.SpanKind.INTERNAL if operation in ('invoke_agent','execute_tool') else trace.SpanKind.CLIENT
        with tracer.start_as_current_span(operation+' '+ident, kind=kind, attributes={'gen_ai.operation.name':operation,'gen_ai.conversation.id':session},record_exception=False,set_status_on_exception=False) as span:
            try: yield
            except Exception:
                span.set_status(trace.StatusCode.ERROR)
                raise
    try:
        with op('invoke_agent',agent.name):
            ''' + steps[name] + '''
    finally:
        provider.force_flush()'''
    return {
        'fulfill': '''def fulfill(pool,broker,headers,order):
    from contextvars import copy_context
    from opentelemetry.propagate import inject
    def send():
        with tracer.start_as_current_span('send',kind=trace.SpanKind.PRODUCER):
            h=headers.copy();inject(h);return broker.publish(h,order)
    return pool.submit(copy_context().run,send)
def deliver(headers,order,warehouse):
    from opentelemetry.propagate import extract
    with tracer.start_as_current_span('recv',kind=trace.SpanKind.CONSUMER,context=extract(headers)):
        return warehouse.reserve(order)''',
        'quote': '''def quote(counter, tenant, release, experiment, region, carriers, tracking_id):
    counter.add(1,dict(region=region));span=trace.get_current_span()
    span.set_attributes(dict(tenant=tenant,release=release,experiment=experiment,region=region,calls=0))
    results=[]
    for n,carrier in enumerate(carriers,1):
        span.set_attribute('calls',n);results.append(carrier.rate(tracking_id))
    return results''',
        'checkout': '''def checkout(rows,target):
    selected={r['request_id']:r for r in rows if r['kind']=='SERVER' and r['route']=='/checkout' and r['service'] in ('old','new')}
    if not selected:return None,None
    compliance=sum(r['status'] is not None and r['status']<500 and r['ms'] is not None and r['ms']<=500 for r in selected.values())/len(selected)
    return compliance,(1-compliance)/(1-target)''',
    }[name]
