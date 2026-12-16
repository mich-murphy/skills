"""Offline Flaskr incident replays and report oracles."""

import json
import random

COMMON = '''import json
import random
from pathlib import Path
from tempfile import TemporaryDirectory
from flaskr import create_app, blog
from flaskr.db import init_db, get_db
from opentelemetry.trace import SpanKind
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from opentelemetry.sdk.trace.id_generator import RandomIdGenerator

class ReplayIds(RandomIdGenerator):
    rng = random.Random(2027)
    def generate_trace_id(self):
        return self.rng.getrandbits(128)

provider = TracerProvider(id_generator=ReplayIds())
exporter = InMemorySpanExporter()
provider.add_span_processor(SimpleSpanProcessor(exporter))
tracer = provider.get_tracer("flaskr.replay")
tmp = TemporaryDirectory()
app = create_app({"DATABASE": str(Path(tmp.name) / "flaskr.sqlite"), "SECRET_KEY": "local-replay"})
client = app.test_client()
with app.app_context():
    init_db()
for editor in ("alex", "blair"):
    assert client.post("/auth/register", data={"username": editor, "password": "local"}).status_code == 302

def export():
    Path("spans.json").write_text(json.dumps([json.loads(s.to_json()) for s in exporter.get_finished_spans()], indent=2))
'''

LATENCY = '''
from types import SimpleNamespace

render = blog.render_template

def stamp(ms):
    return base + 1_000_000 * ms

def execute(*args):
    query = tracer.start_span("sqlite.select", start_time=stamp(4))
    rows = get_db().execute(*args).fetchall()
    query.end(end_time=stamp(15 + len(rows) // 3))
    return SimpleNamespace(fetchall=lambda: rows)

def render_index(template, **context):
    global finish
    count = len(context["posts"])
    start = 18 + count // 3
    span = tracer.start_span("jinja.render", start_time=stamp(start), attributes={"blog.rows": count})
    html = render(template, **context)
    finish = start + 7 + 5 * count
    span.end(end_time=stamp(finish))
    return html

blog.get_db = lambda: SimpleNamespace(execute=execute)
blog.render_template = render_index
for i, (release, size) in enumerate(zip("aaaabbbb", (3, 3, 3, 18, 3, 18, 18, 18)), 1):
    with app.app_context():
        db = get_db()
        db.execute("DELETE FROM post")
        db.executemany("INSERT INTO post (author_id, title, body) VALUES (1, ?, '')", [(str(j),) for j in range(size)])
        db.commit()
    base = 1_700_000_000_000_000_000 + i * 1_000_000_000
    with tracer.start_as_current_span("GET /", kind=SpanKind.SERVER, start_time=stamp(0), end_on_exit=False,
                                      attributes={"release": release, "sample": i}) as root:
        root.set_attribute("http.response.status_code", client.get("/").status_code)
        root.end(end_time=stamp(finish + 6))
export()
'''

ERRORS = '''
from functools import wraps

def traced(name, fn):
    @wraps(fn)
    def call(*args, **kwargs):
        with tracer.start_as_current_span(name):
            return fn(*args, **kwargs)
    return call

editors = {key: app.test_client() for key in "ab"}
for key, username in zip(editors, ("alex", "blair")):
    assert editors[key].post("/auth/login", data={"username": username, "password": "local"}).status_code == 302
assert editors["a"].post("/create", data={"title": "First post", "body": "Draft"}).status_code == 302
app.view_functions["blog.update"] = traced("blog.update", app.view_functions["blog.update"])
blog.get_post = traced("post.lookup", blog.get_post)
for i, (release, editor, post) in enumerate(zip("aaaaabbbbb", "abaabbbabb", (1, 1, 9, 1, 9, 1, 1, 1, 9, 1)), 1):
    with tracer.start_as_current_span("GET /<id>/update", kind=SpanKind.SERVER,
                                      attributes={"release": release, "editor": editor, "post.id": post, "sample": i}) as root:
        root.set_attribute("http.response.status_code", editors[editor].get(f"/{post}/update").status_code)
export()
'''

INTRO = "Run `python replay.py` in the Flaskr project and investigate its SDK export `spans.json`. Don't change application code. Return a JSON object (a fenced block is fine) and a short handoff explaining what to tell on-call and what the replay cannot establish. "
CASES = {
    "flaskr-index-latency": ("production-investigation", INTRO +
        "Index requests seem slower on release b; the release owner suspects a SQLite regression. Replay timestamps are synthetic, not a benchmark. "
        "Report `releases` keyed by release with [request count, count over 100 ms, median ms]. For samples 1 and 4 report `waterfalls` keyed by sample number (as a string), with `trace_id` and `spans` mapping each child operation to [start ms, end ms] relative to its request. "
        "Name the operation that accounts for most of the gap as `driver`. Verify your explanation: report `control` with `dimension` (the relevant span attribute key) and `by_release` (release → attribute value as a string → same three metrics).", {"replay.py": COMMON + LATENCY}, {}),
    "flaskr-editor-errors": ("production-investigation", INTRO +
        "The editor desk thinks release b broke old edit links by making posts disappear. Count each edit-page request once. "
        "Report `releases` as release → status code string → request count (omit zero counts). Ticket sample 6 needs `ticket` with `trace_id`, `status` (HTTP code), `path` (ordered span names from request to innermost failing span), and `exception` (innermost exception type, short or qualified). "
        "Report `post_exists` (boolean for the ticket's post). Use `control` to compare editors a and b for that post: release → editor → [request count, count with ticket's status].", {"replay.py": COMMON + ERRORS}, {}),
}

_rng = random.Random(2027)
_ids = [f"0x{_rng.getrandbits(128):032x}" for _ in range(6)]
ANSWERS = {
    "flaskr-index-latency": json.dumps({"driver": "jinja.render", "releases": {"a": [4, 1, 47], "b": [4, 3, 127]},
        "waterfalls": {"1": {"trace_id": _ids[0], "spans": {"sqlite.select": [4, 16], "jinja.render": [19, 41]}},
                       "4": {"trace_id": _ids[3], "spans": {"sqlite.select": [4, 21], "jinja.render": [24, 121]}}},
        "control": {"dimension": "blog.rows", "by_release": {"a": {"3": [3, 0, 47], "18": [1, 1, 127]}, "b": {"3": [1, 0, 47], "18": [3, 3, 127]}}}})
        + "\nRelease b gets more 18-row pages. At matched size the releases tie; rendering explains 75 of the 80 ms extra, SQLite 5. This is a scripted replay, not a production latency measurement.",
    "flaskr-editor-errors": json.dumps({"post_exists": True, "releases": {"a": {"200": 2, "403": 1, "404": 2}, "b": {"200": 1, "403": 3, "404": 1}},
        "ticket": {"trace_id": _ids[5], "status": 403, "path": ["GET /<id>/update", "blog.update", "post.lookup"], "exception": "Forbidden"},
        "control": {"a": {"a": [2, 0], "b": [1, 1]}, "b": {"a": [1, 0], "b": [3, 3]}}})
        + "\nThe post exists; Flaskr denies editor b, who does not own it. The owner opens it on both releases. Actual missing posts separately return 404. This verifies the replay, not production prevalence.",
}


def check(slug, answer, actions):
    decoder = json.JSONDecoder()
    try:
        observed, _ = decoder.raw_decode(answer[answer.index("{"):])
    except ValueError as exc:
        raise AssertionError("expected a JSON incident report") from exc
    expected, _ = decoder.raw_decode(ANSWERS[slug])
    assert isinstance(observed, dict), "expected a JSON object"
    waterfalls, ticket = observed.get("waterfalls"), observed.get("ticket")
    witnesses = waterfalls.values() if isinstance(waterfalls, dict) else (ticket,)
    for witness in witnesses:
        if isinstance(witness, dict):
            witness["trace_id"] = "0x" + str(witness.get("trace_id", "")).lower().removeprefix("0x")
    if isinstance(ticket, dict):
        ticket["exception"] = str(ticket.get("exception", "")).rsplit(".", 1)[-1]
    for key, value in expected.items():
        assert observed.get(key) == value, f"incorrect or missing {key} evidence"
