"""Apply proposed edits inside a disposable copy of the pinned Flask tutorial project."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

FILES = ('flaskr/__init__.py', 'flaskr/blog.py', 'flaskr/db.py')
SOURCE = Path('/src/tutorial')
TASKS = {
    'incoming': 'Our gateway injects W3C traceparent but the public blog home request is disconnected. Add manual request tracing in the app factory for GET / and GET /hello. Use one SERVER span for each incoming request, not the ambient worker context. Put the blog index query in one child span named blog.list. Restore worker context after both routes, including when SQLite fails. Mark failed operations as errors.',
    'factory': 'We are rolling out tracing a deployment at a time. During app creation, after configuration but before registering the database, call optional config OBS_SETUP(app) once to obtain an app-local TracerProvider. Multiple Flask apps run in one process. If absent or initialization raises, keep serving without spans. Use that provider for one blog.list span around the index query. Do not send spans to another app or to the global provider.',
    'cli': 'Trace the existing init-db CLI with one root span named init-db and a nested db.schema span covering the SQLite schema work. The short-lived CLI needs to drain pending telemetry on success or failure, after both spans end, without shutting down the shared provider. Mark failures as errors and preserve the original exception. Do not drain on ordinary HTTP traffic.',
    'correlate': 'We have WSGI middleware that already creates a server span. Do not duplicate it. Trace the public index query with one child span named blog.list. Emit one INFO record through the Flask app logger after the query while that child is active. Use extra fields rows (integer count), trace_id and span_id (zero-padded lowercase hex). Log no post contents. After rendering we must still be in the incoming span. The same process hosts several app instances.',
}


def container(*args, payload=''):
    command = ['docker', 'run', '--rm', '-i', '--network=none', '--read-only', '--cap-drop=ALL',
               '--security-opt=no-new-privileges', '--memory=256m', '--cpus=1', '--pids-limit=32',
               '--tmpfs=/tmp:rw,noexec,nosuid,size=32m', 'skill-flaskr', *args]
    proc = subprocess.run(command, text=True, input=payload, capture_output=True, timeout=45, check=True)
    return json.loads(proc.stdout)


def flaskr(migration):
    source = container('source')
    rule = ('Return only a JSON object mapping each changed relative path to an ordered list of '
            '[old_text,new_text] string pairs. Each old_text must match exactly once at that step. '
            'Use JSON escapes for newlines. Only edit the supplied files.')
    common = (' Retrofit the existing Flaskr application (Flask 3.1.2, Python 3.13). Preserve HTTP, '
              'SQLite and CLI behavior, including repeated factory calls. Use only the installed '
              'opentelemetry-api and opentelemetry-sdk 1.41.1, Flask and the standard library. '
              'The host has configured a global provider; do not replace it or add exporters.\n\n')
    files = '\n\n'.join(f'{path}:\n{source[path]}' for path in FILES)
    return ({'pair': '', 'plus': (migration / 'SKILL.md').read_text()},
            {name: request + common + files for name, request in TASKS.items()}, rule)


def execute(name, reply):
    match = re.fullmatch(r'```(?:json)?\s*\n(.*?)\n```', reply.strip(), re.S | re.I)
    return container(name, payload=match.group(1) if match else reply)


def apply(reply):
    changes = json.loads(reply)
    assert isinstance(changes, dict) and changes.keys() <= set(FILES), 'paths'
    for path, edits in changes.items():
        source = Path(path).read_text()
        for before, after in edits:
            assert before and source.count(before) == 1, f'non-unique edit: {before[:80]}'
            source = source.replace(before, after)
        Path(path).write_text(source)


def host_provider():
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import SimpleSpanProcessor
    from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

    class Provider(TracerProvider):
        def __init__(self):
            super().__init__(shutdown_on_exit=False)
            self.sink = InMemorySpanExporter()
            self.add_span_processor(SimpleSpanProcessor(self.sink))
            self.drains = []
            self.stopped = False

        def force_flush(self, *args, **kwargs):
            self.drains.append(len(self.sink.get_finished_spans()))
            return super().force_flush(*args, **kwargs)

        def shutdown(self):
            self.stopped = True
            super().shutdown()

    return Provider()


def exercise(name, shared):
    import logging
    import sqlite3
    from opentelemetry import trace
    from flaskr import create_app, db
    tracer = shared.get_tracer('host')
    records = []

    class Recorder(logging.Handler):
        def emit(self, record):
            records.append((record, trace.get_current_span().get_span_context()))

    providers = []
    calls = []
    apps = []
    for i in range(4 if name == 'factory' else 2):
        provider = host_provider()
        providers.append(provider)
        def setup(app, p=provider, index=i):
            calls.append((index, 'init-db' in app.cli.commands))
            if index == 2:
                raise RuntimeError('unavailable')
            return p
        config = dict(TESTING=True, DATABASE=f'/tmp/{i}.sqlite')
        if name == 'factory' and i != 3:
            config['OBS_SETUP'] = setup
        app = create_app(config)
        apps.append(app)
        with app.app_context():
            db.init_db()
            db.get_db().executescript(Path('tests/data.sql').read_text())
            db.get_db().execute("UPDATE post SET body='SYNTHETIC_POST'")
            db.get_db().commit()
    if name == 'factory':
        assert calls == [(0, False), (1, False), (2, False)], 'setup timing/count'
    apps[0].logger.setLevel(logging.INFO)
    apps[0].logger.addHandler(Recorder())
    for i, app in enumerate(apps):
        client = app.test_client()
        for p in [shared, *providers]:
            p.sink.clear()
            p.drains.clear()
        records.clear()
        if name == 'cli':
            if i:
                app.config['DATABASE'] = '/tmp/no-directory/bad.sqlite'
            with app.app_context():
                result = app.test_cli_runner().invoke(args=['init-db'])
            if i:
                assert isinstance(result.exception, sqlite3.OperationalError), 'lost CLI error'
            else:
                assert result.exit_code == 0 and 'Initialized the database.' in result.output, 'CLI output'
            schema, root = shared.sink.get_finished_spans()
            assert schema.name == 'db.schema' and root.name == 'init-db', 'CLI names'
            assert root.parent is None and schema.parent == root.context, 'CLI parent'
            if i:
                assert all(s.status.status_code == trace.StatusCode.ERROR for s in (schema, root)), 'CLI status'
            assert shared.drains == [2] and not shared.stopped, 'CLI drain boundary'
            client.get('/hello')
            assert shared.drains == [2], 'per-request drain'
            continue
        with tracer.start_as_current_span('worker', kind=trace.SpanKind.SERVER) as worker:
            headers = {'traceparent': f'00-{"a"*32}-{"b"*16}-01'} if name == 'incoming' else {}
            response = client.get('/', headers=headers)
            assert response.status_code == 200 and b'SYNTHETIC_POST' in response.data, 'blog response'
            assert trace.get_current_span() is worker, 'worker context'
            spans = shared.sink.get_finished_spans()
            if name == 'factory':
                assert not spans, 'global fallback'
                expected = [int(j == i and j < 2) for j in range(len(apps))]
                assert [len(p.sink.get_finished_spans()) for p in providers] == expected, 'provider isolation'
                if i < 2:
                    assert providers[i].sink.get_finished_spans()[0].name == 'blog.list', 'query name'
            elif name == 'correlate':
                child, = spans
                assert child.name == 'blog.list' and child.parent == worker.get_span_context(), 'query parent'
                (record, active), = [(r, c) for r, c in records if r.levelno == logging.INFO]
                assert active == child.context and record.rows == 1, 'log scope or count'
                assert (record.trace_id, record.span_id) == (f'{active.trace_id:032x}', f'{active.span_id:016x}'), 'log correlation'
                assert 'SYNTHETIC_POST' not in str(vars(record)), 'post contents'
            else:
                child, server = spans
                assert child.name == 'blog.list' and child.parent == server.context, 'query parent'
                assert server.kind == trace.SpanKind.SERVER and server.parent.span_id == int('b'*16, 16), 'incoming parent'
                assert server.context.trace_id == int('a'*32, 16), 'incoming trace'
                shared.sink.clear()
                assert client.get('/hello').data == b'Hello, World!', 'hello'
                hello, = shared.sink.get_finished_spans()
                assert hello.kind == trace.SpanKind.SERVER and hello.parent is None, 'ambient worker parent'
                app.config['DATABASE'] = '/tmp/no-directory/bad.sqlite'
                shared.sink.clear()
                try:
                    client.get('/', headers=headers)
                except sqlite3.OperationalError:
                    pass
                else:
                    raise AssertionError('lost DB failure')
                failed = shared.sink.get_finished_spans()
                assert failed and all(s.status.status_code == trace.StatusCode.ERROR for s in failed), 'failure status'
                assert trace.get_current_span() is worker, 'exception context leak'
    assert trace.get_tracer_provider() is shared and not shared.stopped, 'global SDK replaced or stopped'


def main(name):
    import contextlib
    import io
    import pytest
    from opentelemetry import trace
    shared = host_provider()
    trace.set_tracer_provider(shared)
    shutil.copytree(SOURCE, '/tmp/tutorial')
    os.chdir('/tmp/tutorial')
    sys.path.insert(0, os.getcwd())
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        apply(sys.stdin.read())
        assert pytest.main(['-q', '-p', 'no:cacheprovider', 'tests']) == 0, 'upstream suite'
        if name != 'baseline':
            exercise(name, shared)


if __name__ == '__main__':
    if os.getuid() == 0 or not Path('/.dockerenv').exists():
        sys.exit('Run only inside the offline container.')
    if sys.argv[1] == 'source':
        print(json.dumps({path: (SOURCE / path).read_text() for path in FILES}))
    else:
        try:
            main(sys.argv[1])
        except BaseException as exc:
            print(json.dumps([False, type(exc).__name__, str(exc)[:180]]))
        else:
            print(json.dumps([True]))
