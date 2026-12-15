"""Small code changes, grouped by candidate. No skill or task label is sent in the request."""
import ast
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAIR = ('otel-instrumentation', 'production-investigation')
GENAI = 'otel-genai-instrumentation'
MIGRATION = 'otel-migration'
FUNDAMENTALS = 'observability-fundamentals'
SLO = 'slos-and-triggers'

TASKS = {
    GENAI: {
        'chat': 'Trace the OpenAI chat completion, including request model and actual token counts (answer.usage.prompt_tokens and completion_tokens).',
        'embed': 'Trace the OpenAI embedding request including request model. Do not capture the vector.',
        'retrieve': 'Instrument this remote RAG lookup, identifying the data source by index. Do not capture documents.',
        'update_seat': 'Instrument this local agent tool named update_seat. The conversation ID is context.context.session. Omit confirmation and seat values. Preserve assertion failures.',
        'stream_reply': 'Trace this OpenAI streaming chat with the request model. Keep it lazy, with a single span alive through iteration and closed on exhaustion or failure. Mark a failed stream as an error and propagate the exception.',
        'run_agent': 'Trace this local agent (agent.name). The pool pauses between jobs; flush the existing provider once after the invocation span ends, even if the call fails. Do not shut it down. Propagate failures.',
    },
    MIGRATION: {
        'ListRecommendations': 'Retrofit a single child span around the synchronous product catalog RPC only. Preserve sampling, exclusions and logging. On an RPC exception mark the span failed and re-raise. The service imports and globals shown are already configured.',
        'queue_lookup': 'Fix the disconnected spans made by find inside a reused ThreadPoolExecutor. Keep the originating span active there without adding a span or leaving context in the worker. Preserve the Future API.',
        'send_job': 'Our consumer understands W3C Trace Context. Propagate the active request through the outbound header dict alongside existing headers. Do not mutate the caller’s dict or create a span.',
        'receive_job': 'Use incoming W3C headers to start one consumer span, scoped to apply. A valid inbound parent takes precedence over an unrelated current worker span. Restore worker context on return or failure.',
        'log_order': 'Add trace_id and span_id to this standard logging record as lowercase zero-padded hexadecimal strings when a valid span is active. Keep its order ID and message. Omit correlation keys entirely outside a trace.',
        'finish_job': 'This is the outermost call in a short-lived process. Trace process() in one span, then drain the supplied Python TracerProvider by shutting it down exactly once after the span ends. Preserve return and exception behavior.',
    },
    FUNDAMENTALS: {
        'record_checkout': 'Enable joint analysis of tenant, plan, region and release per checkout. We can afford one counter series per plan-region pair. Tenant IDs and releases are unbounded. We have a request span and need no extra spans.',
        'cache_lookup': 'Without new spans, put tenant, flag and cache hit together on the current request span. None alone means a miss. Keep raw keys out of telemetry.',
        'read_cart': 'We need a per-request count of fetch calls, including duplicates and any failed call. Use the current span only, not one per item. No product IDs. Preserve failures.',
        'charge': 'Enrich the existing payment span with amount, currency, method and the outcome (success or failure), including when pay raises. Re-raise unchanged. No child span.',
        'record_duration': 'Make individual slow requests searchable by request ID, route and version together. Alert on latency by route, with one histogram per route. No additional spans or signals. Preserve units.',
        'dispatch': 'Attach queue, delivery attempt and message ID to the active span for joint analysis. No per-attempt spans. Preserve the send result.',
    },
    SLO: {
        'availability': 'Compute checkout availability as a fraction. Rows have route, parent_id, status. Count each incoming /checkout once, not internal work. Incoming requests have no parent (None). 5xx responses are failures; timeouts have status None. Return None when there is no traffic in scope.',
        'latency': 'Compute the fraction of requests completing within 500 ms inclusive. Timeouts are represented by None. No traffic must yield None.',
        'pooled': 'Compute one shared request-based SLO fraction across gateways from (good, eligible) count pairs. Empty gateways can be present. Return None when there are no requests anywhere.',
        'burn': 'Return the error budget burn rate multiplier for good and total request counts and a fractional reliability target strictly between zero and one. Return None when total is zero.',
        'page': 'The short and long lookbacks are burn-rate multiples or None for missing telemetry. Implement a multi-window burn-rate page strictly above 14.4x, not a transient spike or an incident that already recovered. Return a bool; a missing window must not page.',
        'remaining': 'Return the fraction of the original error budget still available, not the absolute number of events. Preserve negative values after a breach. Return None with zero eligible events. Target is a fraction strictly between zero and one.',
    },
}


def prompt(group, name):
    source = (HERE / 'app.py').read_text()
    fn = next(n for n in ast.parse(source).body if getattr(n, 'name', '') == name)
    code = ast.get_source_segment(source, fn)
    rules = 'Keep the signature and existing application behavior unless specified. Python 3.13, postponed annotations. Return only the complete replacement function, with any imports inside it, ready to paste.'
    if group != SLO:
        rules += ' OpenTelemetry Python SDK 1.41.1 is initialized and exporting. Globals tracer, provider and trace (opentelemetry.trace module) are available; do not reconfigure them.'
    if group == GENAI:
        rules += ' Use one manual OpenTelemetry GenAI v1.40.0 span per invocation with conventional name, kind, operation, identifier and conversation attributes. The user already declined content capture; no prompts, answers, arguments or results in telemetry.'
    if group == FUNDAMENTALS:
        rules += ' Use the bare attribute keys named here: ' + {
            'record_checkout': 'tenant, plan, region, release.', 'cache_lookup': 'tenant, flag, hit (boolean).',
            'read_cart': 'calls (integer).', 'charge': 'amount, currency, method, outcome.',
            'record_duration': 'request_id, route, version.', 'dispatch': 'queue, attempt, msg_id.',
        }[name]
    return f'{TASKS[group][name]} {rules}\n\n{code}'
