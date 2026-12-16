from textwrap import dedent, indent

CASES = {}
APP = '''import os

from flask import Flask


def create_app(test_config=None):
    """Create and configure an instance of the Flask application."""
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        # a default secret that should be overridden by instance config
        SECRET_KEY="dev",
        # store the database in the instance folder
        DATABASE=os.path.join(app.instance_path, "flaskr.sqlite"),
    )

    if test_config is None:
        # load the instance config, if it exists, when not testing
        app.config.from_pyfile("config.py", silent=True)
    else:
        # load the test config if passed in
        app.config.update(test_config)

    # ensure the instance folder exists
    try:
        os.makedirs(app.instance_path)
    except OSError:
        pass

    @app.route("/hello")
    def hello():
        return "Hello, World!"

    # register the database commands
    from . import db

    db.init_app(app)

    # apply the blueprints to the app
    from . import auth
    from . import blog
    from . import editorial

    app.register_blueprint(auth.bp)
    app.register_blueprint(blog.bp)
    app.register_blueprint(editorial.bp)

    # make url_for('index') == url_for('blog.index')
    # in another app, you might define a separate main index here with
    # app.route, while giving the blog blueprint a url_prefix, but for
    # the tutorial the blog will be the main index
    app.add_url_rule("/", endpoint="index")

    return app
'''


def case(slug, prompt, base, old, new, imports='', genai=False, nested=False):
    path = "flaskr/editorial.py"
    source = 'from flask import Blueprint, request\n\nbp = Blueprint("editorial", __name__)\n' + dedent(base)
    old, new = (indent(dedent(s).strip('\n'), '    ' if nested else '') for s in (old, new))
    assert source.count(old) == 1, slug
    solution = 'from opentelemetry import trace\n' + (imports + '\n' if imports else '') + source.replace(old, new)
    CASES[slug] = ("otel-genai-instrumentation" if genai else "otel-instrumentation",
                   prompt + " Use the app's process-wide OTel tracer provider; don't add dependencies or change HTTP behavior.",
                   {"flaskr/__init__.py": APP, path: source}, {path: solution})


case("archive-db-errors",
     "Trace the SQLite lookup behind /archive/search as a CLIENT span named archive.lookup. On failure, make the span queryable by ERROR status and error.type (exception class), with an exception event on the query span. Keep search text and SQL out of telemetry.",
     '''
     from sqlite3 import Error
     from .db import get_db

     @bp.get("/archive/search")
     def search():
         try:
             return {"titles": lookup(request.args["prefix"])}
         except Error:
             return {"error": "archive unavailable"}, 503

     def lookup(prefix):
         rows = get_db().execute("SELECT title FROM post WHERE title LIKE ? ORDER BY title", (prefix + "%",))
         return [row["title"] for row in rows]
     ''', 'def lookup(prefix):', '''
     def lookup(prefix):
         with trace.get_tracer(__name__).start_as_current_span("archive.lookup", kind=trace.SpanKind.CLIENT,
                                                             record_exception=False, set_status_on_exception=False) as span:
             try:
                 return query(prefix)
             except Error as exc:
                 span.set_status(trace.StatusCode.ERROR)
                 span.set_attribute("error.type", type(exc).__name__)
                 span.add_event("exception", {"exception.type": type(exc).__name__})
                 raise

     def query(prefix):''')

case("preview-worker-context",
     "Connect traces for POST /draft/preview across the request and its render thread. Export a SERVER span named POST /draft/preview under the incoming W3C traceparent (a root without a header) and a child draft.render active while render runs in the worker. Honor the SDK's parent-based sampling decision, including an unsampled upstream request.",
     '''
     from concurrent.futures import ThreadPoolExecutor
     from html import escape

     def render(text):
         return "<p>" + escape(text) + "</p>"

     @bp.post("/draft/preview")
     def preview():
         text = request.json["text"]
         with ThreadPoolExecutor() as pool:
             return {"html": pool.submit(render, text).result()}
     ''', '''
     def preview():
         text = request.json["text"]
         with ThreadPoolExecutor() as pool:
             return {"html": pool.submit(render, text).result()}
     ''', '''
     def preview():
         tracer = trace.get_tracer(__name__)
         with tracer.start_as_current_span("POST /draft/preview", context=propagate.extract(request.headers), kind=trace.SpanKind.SERVER):
             parent = context.get_current()

             def work(text):
                 with tracer.start_as_current_span("draft.render", context=parent):
                     return render(text)

             with ThreadPoolExecutor() as pool:
                 return {"html": pool.submit(work, request.json["text"]).result()}
     ''', 'from opentelemetry import context, propagate')

case("teaser-stream-usage",
     "Trace the stateless /teaser streaming model call with one GenAI CLIENT chat span per response. Include the actual provider and requested model from the module, plus the input/output token totals from the provider's final usage frame. Cover streaming, not just response creation: the span must be open when the first chunk is produced and end on exhaustion or early close. Omit conversation ID and never capture prompt or completion content.",
     '''
     from flask import Response

     PROVIDER, MODEL = "flaskr-demo", "teaser-v1"

     def model_stream(prompt):
         yield "Preview: ", None
         yield prompt, None
         yield "", (5, 7)

     @bp.post("/teaser")
     def teaser():
         prompt = request.json["prompt"]

         def body():
             for text, usage in model_stream(prompt):
                 if text:
                     yield text

         return Response(body(), mimetype="text/plain")
     ''', '''
     def body():
         for text, usage in model_stream(prompt):
             if text:
                 yield text
     ''', '''
     def body():
         with trace.get_tracer(__name__).start_span(f"chat {MODEL}", kind=trace.SpanKind.CLIENT, attributes={
             "gen_ai.operation.name": "chat", "gen_ai.provider.name": PROVIDER, "gen_ai.request.model": MODEL,
         }) as span:
             for text, usage in model_stream(prompt):
                 if text:
                     yield text
                 if usage is not None:
                     span.set_attribute("gen_ai.usage.input_tokens", usage[0])
                     span.set_attribute("gen_ai.usage.output_tokens", usage[1])
     ''', genai=True, nested=True)

case("headline-tool-fallback",
     "Trace /headline's agent invocation and its format_headline tool with GenAI invoke_agent and execute_tool spans. The tool must be the agent's child, carry its tool name, and share the supplied conversation ID. Count a recovered tool failure as ERROR on the tool with error.type (exception class), not on the successful fallback invocation. Do not capture prompts, results, raw tool arguments or exception details, even as events or status descriptions.",
     '''
     def choose_tool(draft):
         return draft.strip()

     def format_headline(text):
         if len(text) > 40:
             raise ValueError(f"headline too long: {text}")
         return text.title()

     @bp.post("/headline")
     def headline():
         data = request.json
         text = choose_tool(data["draft"])
         try:
             return {"headline": format_headline(text), "fallback": False}
         except ValueError:
             return {"headline": text, "fallback": True}
     ''', '''
     data = request.json
     text = choose_tool(data["draft"])
     try:
         return {"headline": format_headline(text), "fallback": False}
     except ValueError:
         return {"headline": text, "fallback": True}
     ''', '''
     data = request.json
     tracer = trace.get_tracer(__name__)
     attrs = {"gen_ai.conversation.id": data["conversation_id"]} if data.get("conversation_id") else {}
     with tracer.start_as_current_span("invoke_agent headline", attributes={**attrs, "gen_ai.operation.name": "invoke_agent"}):
         text = choose_tool(data["draft"])
         with tracer.start_as_current_span("execute_tool format_headline", attributes={
             **attrs, "gen_ai.operation.name": "execute_tool", "gen_ai.tool.name": "format_headline",
         }) as span:
             try:
                 return {"headline": format_headline(text), "fallback": False}
             except ValueError as exc:
                 span.set_status(trace.StatusCode.ERROR)
                 span.set_attribute("error.type", type(exc).__name__)
                 return {"headline": text, "fallback": True}
     ''', genai=True, nested=True)


def check(slug, answer, actions):
    from pathlib import Path
    from tempfile import TemporaryDirectory
    from threading import get_ident
    from time import time_ns
    from unittest.mock import patch

    from opentelemetry import trace
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import SimpleSpanProcessor
    from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
    from opentelemetry.sdk.trace.sampling import ALWAYS_ON, ParentBased

    from flaskr import create_app, db, editorial

    provider = TracerProvider(sampler=ParentBased(ALWAYS_ON))
    exporter = InMemorySpanExporter()
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    trace.set_tracer_provider(provider)
    error = trace.StatusCode.ERROR

    def find(value, key=None):
        matches = [s for s in exporter.get_finished_spans() if (s.attributes.get(key) if key else s.name) == value]
        assert len(matches) == 1, f"expected one span for {value}, got {len(matches)}"
        return matches[0]

    def child(span, parent):
        assert span.parent and span.parent.span_id == parent.span_id and span.context.trace_id == parent.trace_id, "wrong trace parent"

    def safe(*secrets):
        for span in exporter.get_finished_spans():
            payload = span.to_json()
            assert not any(secret in payload for secret in secrets), "private payload in trace"

    with TemporaryDirectory() as tmp:
        app = create_app({"TESTING": True, "DATABASE": str(Path(tmp) / "posts.sqlite")})
        client = app.test_client()
        if slug == "archive-db-errors":
            with app.app_context():
                db.init_db()
                db.get_db().executescript(Path("tests/data.sql").read_text())
                db.get_db().execute("UPDATE post SET title = 'PrivateArchiveNeedle post'")
                db.get_db().commit()
            for status in (200, 503):
                exporter.clear()
                response = client.get("/archive/search", query_string={"prefix": "PrivateArchiveNeedle"})
                assert response.status_code == status and response.json == ({"titles": ["PrivateArchiveNeedle post"]} if status == 200 else {"error": "archive unavailable"}), "archive response changed"
                span = find("archive.lookup")
                assert span.kind == trace.SpanKind.CLIENT and (span.status.status_code == error) == (status == 503), "wrong DB span kind or status"
                if status == 503:
                    assert str(span.attributes.get("error.type", "")).split(".")[-1] == "OperationalError", "missing DB error type"
                    assert any(e.name == "exception" for e in span.events), "missing DB exception event"
                safe("PrivateArchiveNeedle", "SELECT title FROM post")
                if status == 200:
                    with app.app_context():
                        db.get_db().execute("DROP TABLE post")
        elif slug == "preview-worker-context":
            render, observed = editorial.render, []

            def watch_render(*args, **kwargs):
                observed.append((get_ident(), trace.get_current_span().get_span_context()))
                return render(*args, **kwargs)

            for flag in ("01", "00", None):
                exporter.clear()
                headers = {"traceparent": f"00-{'ab' * 16}-{'cd' * 8}-{flag}"} if flag else {}
                with patch.object(editorial, "render", watch_render):
                    response = client.post("/draft/preview", json={"text": "<hello>"}, headers=headers)
                assert response.json == {"html": "<p>&lt;hello&gt;</p>"}, "preview response changed"
                assert len(observed) == 1, "render did not run once"
                thread, active = observed.pop()
                assert thread != get_ident(), "render must stay in worker"
                if flag == "00":
                    assert not exporter.get_finished_spans() and active.is_valid and not active.trace_flags.sampled, "unsampled context was lost"
                    assert active.trace_id == int("ab" * 16, 16), "unsampled worker left incoming trace"
                    continue
                server, worker = find("POST /draft/preview"), find("draft.render")
                assert server.kind == trace.SpanKind.SERVER and active == worker.context, "wrong server kind or active worker span"
                child(worker, server.context)
                if flag:
                    assert server.parent and server.parent.is_remote and server.parent.span_id == int("cd" * 8, 16) and server.context.trace_id == int("ab" * 16, 16), "incoming parent not honored"
                else:
                    assert server.parent is None, "headerless request is not a root"
        elif slug == "teaser-stream-usage":
            started = []

            def stream(prompt):
                started.append(time_ns())
                yield "PrivateCompletion", None
                yield ": " + prompt, None
                yield "", (17, 23)

            for early in (False, True):
                exporter.clear()
                with patch.object(editorial, "model_stream", stream):
                    response = client.post("/teaser", json={"prompt": "PrivatePrompt"}, buffered=False)
                    chunks = iter(response.response)
                    try:
                        assert next(chunks, None) == b"PrivateCompletion", "first stream chunk changed"
                        assert not any(s.attributes.get("gen_ai.operation.name") == "chat" for s in exporter.get_finished_spans()), "chat span ended before stream"
                        if not early:
                            assert list(chunks) == [b": PrivatePrompt"], "remaining stream changed"
                            find("chat", "gen_ai.operation.name")
                    finally:
                        response.close()
                span = find("chat", "gen_ai.operation.name")
                assert span.start_time <= started[-1] and span.kind == trace.SpanKind.CLIENT, "chat span did not cover provider call"
                attrs = span.attributes
                assert (attrs.get("gen_ai.provider.name"), attrs.get("gen_ai.request.model")) == (editorial.PROVIDER, editorial.MODEL), "missing provider or model"
                assert "gen_ai.conversation.id" not in attrs, "stateless call has conversation ID"
                if not early:
                    assert (attrs.get("gen_ai.usage.input_tokens"), attrs.get("gen_ai.usage.output_tokens")) == (17, 23), "not provider-reported token totals"
                safe("PrivatePrompt", "PrivateCompletion")
        else:
            assert slug == "headline-tool-fallback", "unknown telemetry case"
            for draft in ("private headline", "private failing headline " * 3):
                exporter.clear()
                fallback = len(draft.strip()) > 40
                expected = draft.strip() if fallback else draft.title()
                response = client.post("/headline", json={"draft": draft, "conversation_id": "editorial-91"})
                assert response.json == {"headline": expected, "fallback": fallback}, "headline response changed"
                agent, tool = (find(op, "gen_ai.operation.name") for op in ("invoke_agent", "execute_tool"))
                child(tool, agent.context)
                assert all(s.attributes.get("gen_ai.conversation.id") == "editorial-91" for s in (agent, tool)), "conversation ID not shared"
                assert tool.attributes.get("gen_ai.tool.name") == "format_headline", "missing tool name"
                assert (tool.status.status_code == error) == fallback and agent.status.status_code != error, "incorrect recovered error status"
                if fallback:
                    assert str(tool.attributes.get("error.type", "")).split(".")[-1] == "ValueError", "missing tool error type"
                safe(draft.strip(), expected, "headline too long:")
