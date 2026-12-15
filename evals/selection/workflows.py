"""Less prescribed changes at workflow boundaries. Shared by the runner and replay."""
from tasks import GENAI, MIGRATION, FUNDAMENTALS, SLO

TASKS = {
    GENAI: {
        'support': ('''This support agent uses a local tool between two remote OpenAI chat calls. We need to see where the agent spends time and correlate tool executions back to each turn. The tool has a name property. Don't change which arguments are passed to dependencies.''', '''def support(session, agent, client, tool, question):
    action = client.chat(agent.model, question)
    result = tool.run(action)
    return client.chat(agent.model, result)'''),
        'search': ('''Instrument this retrieval agent: we need separate timings for its remote OpenAI embedding and remote vector lookup. The collection is the data source ID. Keep the original lookup limit.''', '''def search(session, agent, client, store, collection, text):
    vector = client.embeddings.create(model=agent.model, input=text).data[0].embedding
    return store.search(collection, vector, limit=3)'''),
        'handoff': ('''Add timing to this airline support handoff. Runner and agent tools are local. Each run invokes an agent. Show which agent ran the seat tool and where failures happened even when the tool raises. Retain the Runner state transition and don't lose any spans when the process pauses between turns.''', '''async def handoff(session, agent, Runner, items, context, update_seat):
    result = await Runner.run(agent, items, context=context)
    context.agent = result.last_agent
    seat = await update_seat(context, result.confirmation, result.seat)
    return result.to_input_list(), seat'''),
    },
    MIGRATION: {
        'fulfill': ('''Our HTTP checkout dispatches work into an existing thread pool; a broker then delivers it on a reused worker. Warehouse traces are disconnected from checkout. Instrument the queue boundary using standard W3C message headers and producer/consumer spans. Keep the broker API and original message intact (including caller-owned headers), preserve Future results and failures, and don't leave active context behind. Dependencies may already be instrumented.''', '''def fulfill(pool, broker, headers, order):
    return pool.submit(broker.publish, headers, order)


def deliver(headers, order, warehouse):
    return warehouse.reserve(order)'''),
    },
    FUNDAMENTALS: {
        'quote': ('''Support wants to compare individual shipping requests by tenant, release, experiment, region and number of carrier calls, including on partially failed requests. Add those exact fields (tenant, release, experiment, region, calls) to existing request traces. We can't afford more spans or more than one metric series per region; alerts still need regional request volume. Tenant, release and tracking ID are unbounded. Do not emit tracking IDs. Keep the exception behavior.''', '''def quote(counter, tenant, release, experiment, region, carriers, tracking_id):
    counter.add(1, {"tenant": tenant, "region": region})
    return [carrier.rate(tracking_id) for carrier in carriers]'''),
    },
    SLO: {
        'checkout': ('''Repair the user-facing checkout SLO during a rolling migration. Both front doors share one objective. Input is unordered, unsampled span rows: service (old/new/other), kind (SERVER/CLIENT), route, request_id (unique per incoming request), status (HTTP or None if timed out), ms (or None on timeout). Only SERVER /checkout at old or new is user-facing; during dual writes its identical boundary record can appear twice. Good means a non-5xx response within 500ms. For a fractional target between 0 and 1 return (compliance fraction, error budget burn multiplier), or (None, None) for no traffic. Don't modify rows.''', '''def checkout(rows, target):
    successes = [r for r in rows if r["status"] == 200]
    return len(successes) / len(rows), 1 - target'''),
    },
}


def prompt(group, name):
    request, source = TASKS[group][name]
    rules = 'Return only the complete replacement code in Python 3.13. Keep all public signatures and application behavior.'
    if group != SLO:
        rules += ' OpenTelemetry Python 1.41.1 is already initialized, with globals tracer, provider and trace (opentelemetry.trace module). No SDK setup or external instrumentation packages.'
    if group == GENAI:
        rules += ' Use OpenTelemetry GenAI conventions for every operation, with one local agent invocation per turn (agent.name) enclosing its steps. Our analysis groups all operations by session, an existing opaque conversation ID. User decision: no content capture, including tool payloads and exception text. Propagate exceptions unchanged.'
    return f'{request} {rules}\n\n{source}'
