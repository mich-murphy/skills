"""Check that each proposed migration is achievable and an unmodified app fails it."""
from concurrent.futures import ThreadPoolExecutor
import json
from textwrap import indent

from flaskr_trial import FILES, TASKS, container, execute


def reference(name, source):
    factory, blog, db = FILES
    configure = '    db.init_app(app)'
    index = source[blog].split('def index():\n')[1].split('    return render_template')[0].rstrip()
    schema = '    init_db()'
    if name == 'cli':
        return {db: [[schema, '''    from opentelemetry import trace
    t = trace.get_tracer(__name__)
    try:
        with t.start_as_current_span('init-db'):
            with t.start_as_current_span('db.schema'):
                init_db()
    finally:
        trace.get_tracer_provider().force_flush()''']]}
    if name == 'factory':
        setup = '''    if app.config.get('OBS_SETUP'):
        try:
            app.extensions['tracing'] = app.config['OBS_SETUP'](app)
        except Exception:
            pass
'''
        opening = '''    from contextlib import nullcontext
    from flask import current_app
    provider = current_app.extensions.get('tracing')
    with provider.get_tracer(__name__).start_as_current_span('blog.list') if provider else nullcontext():
'''
    else:
        setup = '' if name == 'correlate' else '''    from flask import request, g
    from opentelemetry import trace, propagate, context
    @app.before_request
    def begin():
        if request.path in ('/', '/hello'):
            ctx = propagate.extract(request.headers, context=context.Context())
            g.scope = trace.get_tracer(__name__).start_as_current_span('request', context=ctx, kind=trace.SpanKind.SERVER)
            g.scope.__enter__()
    @app.teardown_request
    def end(error):
        scope = g.pop('scope', None)
        if scope:
            scope.__exit__(type(error) if error else None, error, None)
'''
        opening = '''    from opentelemetry import trace
    with trace.get_tracer(__name__).start_as_current_span('blog.list') as span:
'''
    query = opening + indent(index, '    ')
    if name == 'correlate':
        query += '''
        from flask import current_app
        ctx = span.get_span_context()
        current_app.logger.info('posts', extra=dict(rows=len(posts),trace_id=f'{ctx.trace_id:032x}',span_id=f'{ctx.span_id:016x}'))'''
    changes = {blog: [[index, query]]}
    if setup:
        changes[factory] = [[configure, setup + configure]]
    return changes


if __name__ == '__main__':
    source = container('source')
    assert execute('baseline', '{}') == [True]
    def check(name):
        good = execute(name, json.dumps(reference(name, source)))
        bad = execute(name, '{}')
        print(name, good, bad)
        assert good == [True] and bad[0] is False
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(check, TASKS))
