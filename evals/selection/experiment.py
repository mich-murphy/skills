"""Collect isolated matched submissions or replay the deterministic application checks."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from functools import partial
import json
from pathlib import Path
import re
from statistics import mean, stdev
import subprocess
import sys

from tasks import GENAI, HERE, PAIR, TASKS, prompt

sys.path.insert(0, str(HERE.parent))
from run import MODEL, collect, digest, run


def verified(job):
    try:
        return run(job)
    except AssertionError:
        return [*job[0], None, 'unverified transcript']


def jobs(root, pilot, lifecycle=None):
    def load(name):
        return (root / name / 'SKILL.md').read_text()
    base = 'You are a coding assistant. Return only the requested code.\n\n' + '\n\n'.join(map(load, PAIR))
    for trial in range(1 if pilot else 3):
        for group, names in TASKS.items():
            for i, name in enumerate(names):
                arms = ('pair', 'plus') if (trial+i)%2 == 0 else ('plus', 'pair')
                for arm in ('pair',) if pilot else arms:
                    system = base if arm == 'pair' else base + '\n\n' + load(group)
                    request = prompt(group, name)
                    if lifecycle:
                        system = base + '\n\n' + (load(group) if arm == 'pair' else (lifecycle / group / 'SKILL.md').read_text())
                        if name != 'run_agent':
                            request = 'This runs in a long-lived HTTP server. ' + request
                    yield [group, name, trial, arm], system, request, None


def grade(row, sdk_fields=False, lifecycle=False):
    group, name, trial, arm, reply, *errors = row
    if reply is None:
        return ['infra', *errors]
    fenced = re.fullmatch(r'```(?:python|py)?\s*\n(.*?)\n```', reply.strip(), re.S | re.I)
    source = fenced.group(1) if fenced else reply.strip()
    cmd = ['docker', 'run', '--rm', '-i', '--network=none', '--read-only', '--cap-drop=ALL',
           '--security-opt=no-new-privileges', '--memory=192m', '--cpus=1', '--pids-limit=24',
           'skill-selection']
    if sdk_fields or lifecycle:
        cmd.append('--sdk-fields')
    if lifecycle:
        cmd.append('--lifecycle')
    result = subprocess.run(cmd, input=json.dumps([name, source, group]), text=True,
                            capture_output=True, check=True, timeout=20)
    return json.loads(result.stdout)


def interval(xs):
    if len(xs) == 1:
        return f'{mean(xs)*100:.1f} (one task)'
    return f'{mean(xs)*100:.1f} ± {196*stdev(xs)/len(xs)**.5:.1f}'


def replay(path, plan, pilot, sdk_fields, lifecycle):
    meta, *rows = map(json.loads, path.read_text().splitlines())
    assert meta == dict(plan=digest(json.dumps(plan)), pi='1.10.0', model=MODEL, pilot=pilot)
    assert [r[:4] for r in rows] == [j[0] for j in plan]
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(partial(grade, sdk_fields=sdk_fields, lifecycle=lifecycle), rows))
    scores = {}
    for row, result in zip(rows, results):
        if result != [True]:
            print(*row[:4], *result)
        scores[tuple(row[:4])] = result[0]
    for group, names in TASKS.items():
        by_arm = []
        for arm in (('pair',) if pilot else ('pair', 'plus')):
            values = [[scores[group, n, t, arm] for t in range(1 if pilot else 3)] for n in names]
            counts = [sum(x is True for x in v) for v in values]
            by_arm.append([n/len(v) for n,v in zip(counts,values)])
            print(group, arm, counts, sum(counts), interval(by_arm[-1]))
        if not pilot:
            print('paired difference', interval([b-a for a,b in zip(*by_arm)]))


def validate(workflows, lifecycle):
    if workflows:
        from workflow_reference import ref
    else:
        from reference import ref
    rows = [[group, n, 0, 'reference', ref(n)] for group, cases in TASKS.items() for n in cases]
    with ThreadPoolExecutor(4) as pool:
        for row, result in zip(rows, pool.map(partial(grade, lifecycle=lifecycle), rows)):
            if result != [True]:
                raise ValueError(row[1], result, row[-1])
    print(len(rows), 'references passed')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['validate', 'collect', 'replay'])
    parser.add_argument('root', type=Path, nargs='?')
    parser.add_argument('--pilot', action='store_true')
    parser.add_argument('--out', type=Path)
    parser.add_argument('--workflows', action='store_true')
    parser.add_argument('--sdk-fields', action='store_true')
    parser.add_argument('--lifecycle', type=Path)
    args = parser.parse_args()
    if args.lifecycle:
        TASKS = {GENAI: TASKS[GENAI]}
    elif args.workflows:
        from workflows import TASKS, prompt
    if args.command == 'validate':
        validate(args.workflows, args.lifecycle)
    else:
        plan = list(jobs(args.root, args.pilot, args.lifecycle))
        if args.command == 'collect':
            collect(plan, args.pilot, args.out, worker=verified)
        else:
            replay(args.out, plan, args.pilot, args.sdk_fields, args.lifecycle)
