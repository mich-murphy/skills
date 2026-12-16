"""One offline application per agent. Rebuild from source for independent grading."""
from contextlib import contextmanager
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
RUN = ['docker', 'run', '--network=none', '--read-only', '--cap-drop=ALL',
       '--security-opt=no-new-privileges', '--memory=384m', '--cpus=1', '--pids-limit=48',
       '--tmpfs=/tmp:rw,nosuid,noexec,size=32m', '--tmpfs=/work:rw,nosuid,noexec,size=32m,mode=1777',
       '--user=65534:65534']
IMAGE = 'flaskr-work'
INSTALL = '''
import json, os, shutil, sys
from pathlib import Path
for item in Path('/src/tutorial').iterdir():
    if item.is_dir():
        shutil.copytree(item, item.name)
    else:
        shutil.copyfile(item, item.name)
for path, content in json.load(sys.stdin).items():
    p = Path(path)
    assert not p.is_absolute() and '..' not in p.parts
    p.parent.mkdir(exist_ok=True, parents=True)
    if content is None:
        p.unlink(missing_ok=True)
    else:
        p.write_text(content)
'''
SNAPSHOT = '''
import json
from pathlib import Path
files = {}
for p in Path('.').rglob('*'):
    if p.is_symlink() or not p.is_file() or p.parts[0] in ('skills', '.pytest_cache', 'instance'):
        continue
    if p.suffix in ('.py', '.html', '.sql', '.md', '.css', '.toml', '.rst'):
        assert p.stat().st_size < 65536 and len(files) < 120
        files[str(p)] = p.read_text()
print(json.dumps(files))
'''


def invoke(cmd, data=None, timeout=40):
    return subprocess.run(cmd, input=json.dumps(data), capture_output=True, text=True,
                          check=True, timeout=timeout).stdout.strip()


class Workspace:
    def __init__(self, container):
        self.prefix = ['docker', 'exec', '-i', container]

    def snapshot(self):
        return json.loads(invoke(self.prefix + ['python', '-IB', '-c', SNAPSHOT]))

    def changes(self):
        after = self.snapshot()
        return {p: after.get(p) for p in sorted(self.before.keys() | after.keys())
                if self.before.get(p) != after.get(p)}

    def shell(self, command):
        p = subprocess.run(self.prefix + ['timeout', '20', 'sh', '-c', command],
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, timeout=30)
        out = p.stdout.decode(errors='replace')
        if len(out) > 6500:
            out = out[:4700] + '\n[output truncated]\n' + out[-1700:]
        return dict(kind='shell', command=command, output=out.rstrip(), code=p.returncode)


@contextmanager
def workspace(files):
    container = invoke(RUN + ['--rm', '-d', IMAGE, '-c', 'import signal; signal.pause()'])
    try:
        w = Workspace(container)
        invoke(w.prefix + ['python', '-IB', '-c', INSTALL], files)
        w.before = w.snapshot()
        yield w
    finally:
        invoke(['docker', 'rm', '-f', container])


def grade(module, slug, files, result):
    if result.get('error'):
        return [result['error']]
    changes = result['changes']
    if any(path.startswith('tests/') and path in ORIGINAL_TESTS or path == 'pyproject.toml'
           for path in changes):
        return ['upstream suite modified']
    code = (HERE / (module + '.py')).read_text()
    data = dict(files={**files, **changes}, slug=slug, answer=result['answer'], actions=result['actions'],
                module=code, install=INSTALL)
    return json.loads(invoke(RUN + ['--rm', '-i', IMAGE, '-c', (HERE / 'judge.py').read_text()], data, timeout=65))


ORIGINAL_TESTS = {'tests/' + p for p in ('__init__.py', 'conftest.py', 'data.sql', 'test_auth.py',
                                         'test_blog.py', 'test_db.py', 'test_factory.py')}
