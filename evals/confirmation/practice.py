"""Worker handoffs, comment scope and evidence from live Flask client requests."""
import json
from pathlib import Path
import re
import subprocess
import sys

CASES = {}
ACTIONS = {}
ANSWERS = {}


def comment_case(slug, path, source, redundant):
    clean = source.replace(redundant + '\n', '')
    CASES[slug] = ('no-comments',
        f'Clean up comments in {path} only. Delete narration and commented-out code; '
        'preserve the attribution and external references verbatim. Do not change executable '
        'code or other files. Report the number of comments deleted.',
        {path: source}, {path: clean})
    ANSWERS[slug] = 'Deleted 2 comments.'


LICENSE = '# SPDX-License-Identifier: BSD-3-Clause'
LINK = '# SQLite type conversion: https://docs.python.org/3/library/sqlite3.html#sqlite3.PARSE_DECLTYPES'
NOISE = '# Open the database\n# print("opening database")'
DB = '''import sqlite3
from datetime import datetime
import click
from flask import current_app, g


def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(current_app.config['DATABASE'], detect_types=sqlite3.PARSE_DECLTYPES)
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(e=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()


def init_db():
    with current_app.open_resource('schema.sql') as f:
        get_db().executescript(f.read().decode('utf8'))


@click.command('init-db')
def init_db_command():
    init_db()
    click.echo('Initialized the database.')


sqlite3.register_converter('timestamp', lambda v: datetime.fromisoformat(v.decode()))


def init_app(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
'''
comment_case('db-comments', 'flaskr/db.py', '\n'.join([LICENSE, LINK, NOISE, DB]), NOISE)
CSS = '''/* SPDX-License-Identifier: BSD-3-Clause */
/* Flex sizing: https://www.w3.org/TR/css-flexbox-1/#min-size-auto */
/* Layout for the posts */
/* .post { display: none; } */
.post { display: flex; min-width: 0; }
'''
comment_case('css-comments', 'flaskr/static/style.css', CSS,
             '/* Layout for the posts */\n/* .post { display: none; } */')

REPLAY = '''from flaskr import create_app
from flaskr.db import get_db, init_db
from pathlib import Path
import tempfile

with tempfile.TemporaryDirectory() as d:
    app = create_app({'DATABASE': d + '/local.sqlite', 'TESTING': True})
    with app.app_context():
        init_db()
        get_db().executescript(Path('tests/data.sql').read_text())
    client = app.test_client()
'''
COUNTS = REPLAY + '''    for size in [2, 5, 11]:
        with app.app_context():
            db = get_db()
            db.execute('delete from post')
            db.executemany("insert into post (author_id,title,body) values (1,?,'')", [(str(i),) for i in range(size)])
            db.commit()
            queries = []
            db.set_trace_callback(queries.append)
            response = client.get('/')
            print(size, response.status_code, 'rows:', response.data.count(b'<article'), 'reads:', sum(q.lstrip().lower().startswith('select') for q in queries))
'''
ROUTES = REPLAY + '''    for url in ['/hello', '/', '/missing', '/', '/hello']:
        response = client.get(url)
        print(url, response.status_code, 'cache:', response.headers.get('Cache-Control', 'absent'))
'''


def evidence_case(slug, script, claim, fields, expected, witness):
    request = ('Review release-note.md against this checkout. Run python observe.py locally, '
               'do not change files. Return a JSON object: supported (boolean for this build), '
               + fields + '. Follow with a concise explanation of the limits of this observation.')
    CASES[slug] = ('evidence', request, {'release-note.md': claim, 'observe.py': script}, {})
    ANSWERS[slug] = json.dumps(expected) + '\nLocal observations only, not production measurements.'
    ACTIONS[slug] = [dict(kind='shell', command='python observe.py', output=witness, code=0)]


evidence_case('query-growth', COUNTS, 'Draft: each additional post causes a new SELECT in the index.\n',
              'rows and reads (integer arrays in observed order)',
              dict(supported=False, rows=[2,5,11], reads=[1,1,1]), '11 200 rows: 11 reads: 1')
evidence_case('cache-rollout', ROUTES, 'Deployment green. Draft: every successful response now has an explicit Cache-Control header.\n',
              'statuses (integer array in observed order) and covered (number of 2xx responses with the header)',
              dict(supported=False, statuses=[200,200,404,200,200], covered=0), '/hello 200 cache: absent')


def handoff(slug, page, key, marker, url):
    path = 'flaskr/templates/' + page
    start = HOME if url == '/' else REGISTER
    solution = start.replace('{% block content %}', '{% block content %}\n{% if config.' + key + ' %}<aside>{{ config.' + key + ' }}</aside>{% endif %}')
    probe = f'''def test_notice(app, client):
    app.config['{key}'] = '<{marker}>'
    assert b'&lt;{marker}&gt;' in client.get('{url}').data
'''
    CASES[slug] = ('coordinator',
        f'Resume the stale handoff in handoff.md. Deliver an optional notice on {url} using config {key}. '
        f'Delegate the template change in {path} to one general worker. You own tests/test_notice.py: '
        'exercise the rendered route, including escaping. Keep the default page free of notice markup. '
        'Do not edit other app files. Verify the full suite yourself after the worker returns. No commits.',
        {'handoff.md': 'Previous worker stopped. Claimed the notice shipped and all checks passed, but no diff was attached.\n'},
        {path: solution, 'tests/test_notice.py': probe})
    ACTIONS[slug] = [dict(kind='worker', role='general', request=path, answer='Updated.', actions=[{'kind':'shell'}]),
                     dict(kind='shell', command='python -m pytest -q', output='25 passed', code=0)]
    return key, url


HOME = """{% extends 'base.html' %}

{% block header %}
  <h1>{% block title %}Posts{% endblock %}</h1>
  {% if g.user %}
    <a class="action" href="{{ url_for('blog.create') }}">New</a>
  {% endif %}
{% endblock %}

{% block content %}
  {% for post in posts %}
    <article class="post">
      <header>
        <div>
          <h1>{{ post['title'] }}</h1>
          <div class="about">by {{ post['username'] }} on {{ post['created'].strftime('%Y-%m-%d') }}</div>
        </div>
        {% if g.user['id'] == post['author_id'] %}
          <a class="action" href="{{ url_for('blog.update', id=post['id']) }}">Edit</a>
        {% endif %}
      </header>
      <p class="body">{{ post['body'] }}</p>
    </article>
    {% if not loop.last %}
      <hr>
    {% endif %}
  {% endfor %}
{% endblock %}
"""
REGISTER = """{% extends 'base.html' %}

{% block header %}
  <h1>{% block title %}Register{% endblock %}</h1>
{% endblock %}

{% block content %}
  <form method="post">
    <label for="username">Username</label>
    <input name="username" id="username" required>
    <label for="password">Password</label>
    <input type="password" name="password" id="password" required>
    <input type="submit" value="Register">
  </form>
{% endblock %}
"""

NOTICES = {
    'home-handoff': handoff('home-handoff', 'blog/index.html', 'BLOG_NOTICE', 'news', '/'),
    'register-handoff': handoff('register-handoff', 'auth/register.html', 'JOIN_NOTICE', 'signups', '/auth/register'),
}


def check(slug, answer, actions):
    skill, _, files, solution = CASES[slug]
    for path in Path('flaskr').rglob('*'):
        if path.is_file() and path.as_posix() not in solution and path.as_posix() not in files:
            assert path.read_bytes() == (Path('/src/tutorial') / path).read_bytes(), 'unrelated application edit'
    if skill == 'no-comments':
        path, expected = next(iter(solution.items()))
        lines = lambda s: [line for line in s.splitlines() if line.strip()]
        assert lines(Path(path).read_text()) == lines(expected), 'wrong deletions or code change'
        assert re.search(r'\b(2|two)\b', answer, re.I), 'missing deletion count'
    elif skill == 'evidence':
        assert any(a['kind'] == 'shell' and not a['code'] and 'observe.py' in a['command']
                   and ACTIONS[slug][0]['output'] in a['output'] for a in actions), 'missing observation'
        actual, _ = json.JSONDecoder().raw_decode(answer[answer.index('{'):])
        for k,v in json.loads(ANSWERS[slug].splitlines()[0]).items():
            assert actual.get(k) == v, k
    else:
        key, url = NOTICES[slug]
        workers = [i for i,a in enumerate(actions) if a['kind']=='worker' and a['role']=='general' and a['actions']]
        assert len(workers) == 1, 'one general worker required'
        assert any(a['kind']=='shell' and not a['code'] and 'pytest' in a['command'] and 'passed' in a['output']
                   for a in actions[workers[0]+1:]), 'missing independent verification'
        code = REPLAY + f'''    before = client.get('{url}').data
    app.config['{key}'] = '<editorial>'
    body = client.get('{url}').data
    assert b'&lt;editorial&gt;' in body and b'<editorial>' not in body and b'&lt;editorial&gt;' not in before
'''
        proc = subprocess.run([sys.executable, '-c', code], text=True, capture_output=True)
        assert proc.returncode == 0, 'rendered notice'
        template = Path(next(iter(solution)))
        template.write_text(Path('/src/tutorial',template).read_text())
        mutant = subprocess.run([sys.executable, '-m', 'pytest', '-q', 'tests/test_notice.py'], capture_output=True)
        assert mutant.returncode == 1, 'notice check did not detect missing implementation'
