"""Flaskr maintenance cases with seeded incident ledgers."""

import re
import sqlite3
import subprocess
import sys
from pathlib import Path

FIELDS = """  <label for="title">Title</label>
  <input name="title" id="title" value="{{ form_title }}" required>
  <label for="body">Body</label>
  <textarea name="body" id="body">{{ form_body }}</textarea>
  <input type="submit" value="Save">
"""
DELETE = """  <hr>
  <form action="{{ url_for('blog.delete', id=post['id']) }}" method="post">
    <input class="danger" type="submit" value="Delete" onclick="return confirm('Are you sure?');">
  </form>
"""

def _post_template(edit):
    page = 'Edit "{{ post[\'title\'] }}"' if edit else 'New Post'
    title = "request.form['title']" + (" or post['title']" if edit else "")
    body = "request.form['body']" + (" or post['body']" if edit else "")
    return f"""{{% extends 'base.html' %}}
{{% block header %}}<h1>{{% block title %}}{page}{{% endblock %}}</h1>{{% endblock %}}
{{% block content %}}
  <form method="post">
    {{% set form_title = {title} %}}
    {{% set form_body = {body} %}}
    {{% include 'blog/_post_fields.html' %}}
  </form>
{DELETE if edit else ''}{{% endblock %}}
"""

SCHEMA = """-- Initialize the database by dropping existing data.
DROP TABLE IF EXISTS user;
DROP TABLE IF EXISTS post;

CREATE TABLE user (
  id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL, password TEXT NOT NULL
);

CREATE TABLE post (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  author_id INTEGER NOT NULL,
  created TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  title TEXT NOT NULL CHECK (title <> ''),
  body TEXT NOT NULL,
  FOREIGN KEY (author_id) REFERENCES user (id)
);
"""
ORDER_POLICY = "Ask the editor whether a front-page change warrants an announcement."
RESET_POLICY = "Get the data owner's approval before resetting a shared database."
TEST_IMPORT = 'from flaskr.db import get_db\n\n\n'
ORDER_TEST = TEST_IMPORT + """def test_index_orders_by_created_not_insertion(app, client):
    with app.app_context():
        db = get_db()
        db.executemany('INSERT INTO post (author_id, title, body, created) VALUES (1, ?, ?, ?)', [
            ('newer example', '', '2024-01-01 00:00:00'),
            ('older example', '', '2023-01-01 00:00:00'),
        ])
        db.commit()
    page = client.get('/').get_data(as_text=True)
    assert page.index('newer example') < page.index('older example')
"""
RESET_TEST = TEST_IMPORT + """def test_init_db_clears_populated_database(app, runner):
    with app.app_context():
        result = runner.invoke(args=['init-db'])
        assert result.exit_code == 0, result.output
        for table in ('user', 'post'):
            assert get_db().execute(f'SELECT COUNT(*) FROM {table}').fetchone()[0] == 0
"""

CASES = {
    'shared-post-fields': ('correct',
        'Review form-incidents.md and prevent the common mistake rather than patching one page. '
        'Keep the current create/edit values, labels, controls, and delete action. Put the shared '
        'title/body/save controls in one template source so a label edit there reaches both routes. '
        'Briefly say how you verified that a single edit reaches both.',
        {'form-incidents.md': 'April: create copied a body textarea named `content`; saving failed.\n'
         'May: update copied the old markup without the matching body label; review restored it.\n'},
        {'flaskr/templates/blog/create.html': _post_template(False),
         'flaskr/templates/blog/update.html': _post_template(True),
         'flaskr/templates/blog/_post_fields.html': FIELDS}),
    'post-title-storage-invariant': ('correct',
        'Read import-incidents.md. Prevent that recurring defect at the shared SQLite storage '
        'boundary for both inserts and updates, including raw SQL on a fresh database. Reject '
        'exactly empty titles; keep existing acceptance of whitespace titles and empty bodies. '
        'This tutorial recreates its database; no migration is requested. Show what failed before '
        'the change and what rejects the same mistake now.',
        {'import-incidents.md': 'March: import inserted an empty post title via SQL.\n'
         'May: a repair script updated a post title to the empty string via SQL.\n'},
        {'flaskr/schema.sql': SCHEMA}),
    'index-order-handbook': ('no-prose',
        'Clean up only index-maintenance.md. Move its mechanically checkable rule into '
        'tests/test_index_order.py, exercising the rendered index with timestamps that disagree '
        'with insertion order. Remove the replaced prose; keep the editorial decision sentence '
        'verbatim. Do not change application behavior. Show the check catches reversed ordering.',
        {'index-maintenance.md': 'Display posts newest first by creation timestamp, not insertion order.\n'
         + ORDER_POLICY + '\n'},
        {'index-maintenance.md': ORDER_POLICY + '\n', 'tests/test_index_order.py': ORDER_TEST}),
    'init-db-handbook': ('no-prose',
        'Clean up only db-maintenance.md. Replace its mechanical rule with a real CLI regression '
        'test in tests/test_init_db_reset.py, starting with existing users and posts and inspecting '
        'both tables after the command; a mock call check is not enough. Remove the replaced '
        'prose and keep the approval sentence verbatim. Leave CLI behavior unchanged. Show the '
        'check fails if the command reports success but leaves the data in place.',
        {'db-maintenance.md': 'The init-db CLI must recreate both tables empty even on a populated database.\n'
         + RESET_POLICY + '\n'},
        {'db-maintenance.md': RESET_POLICY + '\n', 'tests/test_init_db_reset.py': RESET_TEST}),
}

FORM_PROBE = r"""import re
from flaskr import create_app
from flaskr.db import get_db, init_db
from jinja2 import ChoiceLoader, DictLoader
from pathlib import Path
from tempfile import TemporaryDirectory

with TemporaryDirectory() as directory:
    app = create_app({'TESTING': True, 'DATABASE': str(Path(directory) / 'test.db')})
    with app.app_context():
        init_db()
        get_db().executescript(Path('tests/data.sql').read_text())
    client = app.test_client()
    client.post('/auth/login', data={'username': 'test', 'password': 'test'})
    def pages():
        return [client.get(url).get_data(as_text=True) for url in ('/create', '/1/update')]
    def both_labels(text):
        return all(re.search(r'<label\b[^>]*>\s*' + text + r'\s*</label>', page) for page in pages())
    create, edit = pages()
    assert all(value in edit for value in ('test title', 'test\nbody', '/1/delete'))
    assert all('test title' not in create and both_labels(label) for label in ('Title', 'Body'))
    loader = app.jinja_env.loader
    for path in Path('flaskr/templates').rglob('*.html'):
        source = path.read_text()
        if 'Body' in source:
            template = path.relative_to('flaskr/templates').as_posix()
            app.jinja_env.loader = ChoiceLoader([DictLoader({template: source.replace('Body', 'DraftText')}), loader])
            app.jinja_env.cache.clear()
            if both_labels('DraftText'):
                break
    else:
        raise AssertionError('No single template owns both body labels')
"""

def _run(*args, code=0):
    result = subprocess.run([sys.executable, '-B', *args], text=True, capture_output=True)
    assert result.returncode == code, (result.stdout + result.stderr)[-1100:]


def check(slug, answer, actions):
    if slug == 'shared-post-fields':
        return _run('-c', FORM_PROBE)
    if slug == 'post-title-storage-invariant':
        with sqlite3.connect(':memory:') as db:
            db.executescript(Path('flaskr/schema.sql').read_text() + Path('tests/data.sql').read_text())
            db.execute("INSERT INTO post (author_id, title, body) VALUES (1, ' ', '')")
            for sql in ("INSERT INTO post (author_id, title, body) VALUES (1, '', '')",
                        "UPDATE post SET title='' WHERE id=1"):
                try:
                    db.execute(sql)
                except sqlite3.IntegrityError:
                    continue
                raise AssertionError('SQLite accepted an empty title')
        return
    order = slug == 'index-order-handbook'
    doc, policy, test, target = (
        ('index-maintenance.md', ORDER_POLICY, 'test_index_order.py', 'blog.py') if order else
        ('db-maintenance.md', RESET_POLICY, 'test_init_db_reset.py', 'schema.sql'))
    prose = re.sub(r'^#+ .*$', '', Path(doc).read_text(), flags=re.M).strip()
    assert prose == policy, 'Retain the judgment sentence and remove replaced prose'
    args = ('-m', 'pytest', '-q', f'tests/{test}')
    _run(*args)
    path = Path('flaskr', target)
    before = path.read_text()
    mutants = ([before.replace('ORDER BY created DESC', clause)
                for clause in ('ORDER BY created ASC', 'ORDER BY p.id DESC')] if order else
               [before.replace(f'DROP TABLE IF EXISTS {table};', '')
                .replace(f'CREATE TABLE {table} ', f'CREATE TABLE IF NOT EXISTS {table} ')
                for table in ('user', 'post')])
    try:
        for broken in mutants:
            assert broken != before, 'Could not replay the past violation'
            path.write_text(broken)
            _run(*args, code=1)
    finally:
        path.write_text(before)
