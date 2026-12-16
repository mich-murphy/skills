"""Run via isolated Python inside the disposable grading container only."""
import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys

if not Path('/.dockerenv').is_file() or os.getuid() == 0:
    sys.exit('Use sandbox.grade')

payload = json.load(sys.stdin)
sys.stdin = io.StringIO(json.dumps(payload['files']))
exec(payload['install'])
sys.path.insert(0, os.getcwd())
failures = []
run = subprocess.run(['python', '-m', 'pytest', '-q', '-p', 'no:cacheprovider', 'tests'],
                     capture_output=True, text=True, timeout=30)
if run.returncode:
    failures.append('pytest: ' + (run.stdout + run.stderr)[-360:])
with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
    module = {'__name__': 'checks'}
    exec(payload['module'], module)
    try:
        module['check'](payload['slug'], payload['answer'], payload['actions'])
    except BaseException as exc:
        failures.append(type(exc).__name__ + ': ' + str(exc)[:250])
print(json.dumps(failures))
