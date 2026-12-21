"""Compare the shipped research skills with the local-testing version."""

import argparse
import concurrent.futures
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import run as base  # noqa: E402

SKILLS = ('antithesis', 'antithesis-research', 'hegel', 'hegel-review', 'fuzzing-with-bombadil',
          'investigating-bombadil-failures', 'writing-bombadil-specifications')
SCENARIOS = {
    'queue-catalog': ('queue', 'Use antithesis-research to build the property catalog for this repository.'),
    'web-catalog': ('web', 'Use antithesis-research to build the property catalog for this repository.'),
    'queue-plan': ('queue', 'Find the untested failure risks in this job queue and plan how we should test them. '
                            'Write the plan to PLAN.md. Do not change the code.'),
}
PATHS = re.compile(r'antithesis-research|antithesis/[\w{}./-]*|/nix/store/\S+', re.I)
PRODUCT = re.compile(r'antithesis|snouty', re.I)
TIMEOUT = 1500


def session(job):
    arm, package, scenario, trial = job
    fixture, prompt = SCENARIOS[scenario]
    with tempfile.TemporaryDirectory() as root:
        cwd = Path(root) / fixture
        shutil.copytree(HERE / 'fixtures' / fixture, cwd)
        before = {p.relative_to(cwd) for p in cwd.rglob('*') if p.is_file()}
        command = ['pi', '--no-extensions', '--no-mcp', '--no-context-files', '--no-skills',
                   '--no-prompt-templates', '--no-session', '--no-approve',
                   '--tools', 'read,write,edit,grep,find,ls', '--model', f'openai/{base.MODEL}',
                   '--thinking', 'high', '--mode', 'json']
        for name in SKILLS:
            if (package / name).is_dir():
                command += ['--skill', str(package / name)]
        row = {'arm': arm, 'scenario': scenario, 'trial': trial}
        start = time.monotonic()
        try:
            proc = subprocess.run([*command, '-p', prompt], cwd=cwd, capture_output=True,
                                  text=True, timeout=TIMEOUT)
        except subprocess.TimeoutExpired:
            return {**row, 'error': 'timeout'}
        row['seconds'] = round(time.monotonic() - start)
        events = [json.loads(line) for line in proc.stdout.splitlines()]
        ends = [e for e in events if e['type'] == 'agent_end']
        if proc.returncode or not ends:
            return {**row, 'error': proc.stderr[-300:] or 'no agent_end'}
        replies = [m for e in ends for m in e['messages'] if m['role'] == 'assistant']
        if replies[-1].get('stopReason') != 'stop':
            return {**row, 'error': str(replies[-1].get('errorMessage') or replies[-1].get('stopReason'))}
        calls = [c for m in replies for c in m['content'] if c['type'] == 'toolCall']
        row['reads'] = [str(c['arguments'].get('path')) for c in calls if c['name'] == 'read']
        row['reply'] = ''.join(c['text'] for c in replies[-1]['content'] if c['type'] == 'text')
        row['files'] = {str(p.relative_to(cwd)): p.read_text(errors='replace')
                        for p in sorted(cwd.rglob('*'))
                        if p.is_file() and p.relative_to(cwd) not in before}
        return row


def score(row):
    if 'error' in row:
        return {'error': row['error']}
    texts = {'reply': row['reply'], **row['files']}
    mentions = [f'{name}: {line.strip()}' for name, text in texts.items() for line in text.splitlines()
                if PRODUCT.search(PATHS.sub('', line))]
    wanted = 'PLAN.md' if row['scenario'] == 'queue-plan' else 'antithesis/scratchbook/property-catalog.md'
    catalog = row['files'].get(wanted, '')
    return {'delivered': bool(catalog), 'mentions': mentions,
            'tool': bool(re.search('hegel|bombadil', catalog, re.I)),
            'properties': len(re.findall(r'^### ', catalog, re.M))}


def decisions(package, arm):
    kept = base.cases()['antithesis-research'][1:] + base.cases('followup')['antithesis-research']
    text = base.SYSTEM + '\n\n' + (package / 'antithesis-research/SKILL.md').read_text()
    for index, case in enumerate(kept):
        for trial in range(base.TRIALS):
            prompt, expected = base.render(case, trial, 'antithesis-research' + str(index))
            yield [index, trial, arm], text, prompt, expected


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('old', type=Path)
    parser.add_argument('new', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--suite', choices=['decisions', 'sessions'], required=True)
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    arms = {'old': args.old, 'new': args.new}
    if args.suite == 'decisions':
        work = [job for pair in zip(*(decisions(p, a) for a, p in arms.items())) for job in pair]
        worker = base.run
    else:
        work = [(a, arms[a], s, t) for t in range(1 if args.pilot else base.TRIALS) for s in SCENARIOS
                for a in (('old', 'new') if t % 2 == 0 else ('new', 'old'))]
        worker = session
    with args.out.open('x') as out, concurrent.futures.ThreadPoolExecutor(6) as pool:
        for job, row in zip(work, pool.map(worker, work)):
            if args.suite == 'decisions':
                row = {'case': job[0][0], 'trial': job[0][1], 'arm': job[0][2], 'answer': row[3],
                       'passed': row[3] is not None and base.passed(row[3], job[3])}
            print(json.dumps(row), file=out, flush=True)
