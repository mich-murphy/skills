"""Collect, verify and replay Flaskr confirmation sessions. See README.md."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from functools import partial
import importlib
import json
from pathlib import Path
from statistics import mean, median, stdev

from agent import ARMS, NAMES, SHIPPED, context, run
from run import MODEL, digest
from sandbox import grade, invoke

PHASES = {'tracing': ['telemetry', 'incidents'], 'engineering': ['maintenance', 'practice']}


def cases(phase):
    return {slug: (module, case) for module in PHASES[phase]
            for slug, case in importlib.import_module(module).CASES.items()}


def controls(table):
    def check(slug):
        module, (_, _, files, solution) = table[slug]
        source = importlib.import_module(module)
        answer = getattr(source, 'ANSWERS', {}).get(slug, '')
        actions = getattr(source, 'ACTIONS', {}).get(slug, [])
        good = grade(module, slug, files, dict(changes=solution, answer=answer, actions=actions))
        bad = grade(module, slug, files, dict(changes={}, answer='', actions=[]))
        print(slug, good or 'ok', 'negative:', bad)
        assert not good and bad
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(check, table))


def plan(table, mode):
    for rep in range(1 if mode == 'pilot' else 3):
        for i, (slug, (_, (name, request, files, _))) in enumerate(table.items()):
            if mode != 'pilot' and name in NAMES[3:]:
                request += (' Leave upstream tests byte-for-byte intact; put new tests in new files.'
                            ' End each SH reply immediately after the script; never append a second action.')
            k = (rep + i) % len(ARMS)
            arms = ARMS[k:] + ARMS[:k]
            if mode == 'pilot':
                arms = ['full']
            elif mode == 'discovery':
                if name in ('correct', 'no-prose', 'no-comments'):
                    continue
                arms = ['discovery']
            for arm in arms:
                yield [slug, name, rep, arm, request, files]


def verify(row, job, roots):
    slug, name, _, arm = row['key']
    system, docs = context(roots, name, arm)
    assert row['key'] == job[:4] and row['system'] == digest(system)
    for step in row.get('actions', []):
        if step['kind'] == 'read' and step['found']:
            assert digest(docs[step['path']]) == step['sha256']


def assess(table, row):
    slug = row['key'][0]
    module, (_, _, files, _) = table[slug]
    errors = grade(module, slug, files, row)
    actions = row.get('actions', [])
    if not errors and not any(s['kind'] in ('shell', 'worker') for s in actions):
        errors.append('no workspace activity')
    if module == 'incidents' and not any(s['kind'] == 'shell' and 'replay.py' in s['command'] and not s['code'] for s in actions):
        errors.append('no successful replay action')
    if module == 'incidents' and row.get('changes'):
        errors.append('changed application source')
    return errors


def interval(xs):
    return f'{100*mean(xs):.1f}±{196*stdev(xs)/len(xs)**.5:.1f}' if len(xs)>1 else 'n/a'


def report(groups):
    for name, group in groups.items():
        baseline = None
        for arm in (*ARMS, 'discovery'):
            subset = [r for r in group if r['key'][3] == arm]
            if not subset:
                continue
            cells = {(r['key'][0],r['key'][2]):int(not r['failures']) for r in subset}
            tasks = sorted({k[0] for k in cells})
            rates = [mean(v for (task, _),v in cells.items() if task == t) for t in tasks]
            counts = [sum(v for (_,i),v in cells.items() if i == rep) for rep in sorted({k[1] for k in cells})]
            if baseline is None:
                baseline, full = cells, rates
            deltas = [v-baseline[k] for k,v in cells.items()]
            opened = sum(any(s['kind']=='read' and s['found'] and s['path']==row['key'][1]+'/SKILL.md'
                             for s in row.get('actions',[])) for row in subset)
            print(name, arm, f'{sum(counts)}/{len(cells)}', interval(rates), 'median', median(counts), counts,
                  'delta', interval([x-y for x,y in zip(rates,full)]), 'wins', deltas.count(1),
                  'losses', deltas.count(-1), 'opened', opened)
            for r in subset:
                if r['failures']:
                    print(' ', r['key'][0], r['key'][2], str(r['failures'])[:130])


def campaign(args):
    table = cases(args.phase)
    if args.action == 'controls':
        return controls(table)
    roots = {k: args.packages/k for k in (SHIPPED, 'caa7657', '7d9d817', '6b16700', 'agents')}
    jobs = list(plan(table, args.mode))
    signature = digest(json.dumps(jobs))
    metadata = dict(plan=signature, model=MODEL, pi=invoke(['pi', '--version']))
    assert metadata['pi'] == '1.10.0'
    rows = []
    with ThreadPoolExecutor(6) as pool:
        if args.action == 'collect':
            with args.path.open('x') as file:
                print(json.dumps(metadata), file=file, flush=True)
                for job, row in zip(jobs, pool.map(partial(run, roots=roots), jobs)):
                    verify(row, job, roots)
                    row['failures'] = assess(table, row)
                    print(json.dumps(row, separators=(',', ':')), file=file, flush=True)
                    print(row['key'], row['failures'], flush=True)
                    rows.append(row)
        else:
            header, *rows = map(json.loads, args.path.read_text().splitlines())
            assert header == metadata and len(rows) == len(jobs)
            for job, row in zip(jobs, rows):
                verify(row, job, roots)
            for row, errors in zip(rows, pool.map(partial(assess, table), rows)):
                assert bool(row['failures']) == bool(errors), (row['key'], errors)
    report({name: [r for r in rows if r['key'][1] == name] for name in NAMES})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['controls', 'collect', 'replay'])
    parser.add_argument('phase', choices=PHASES)
    parser.add_argument('mode', choices=['pilot', 'matched', 'discovery'], nargs='?')
    parser.add_argument('packages', type=Path, nargs='?')
    parser.add_argument('path', type=Path, nargs='?')
    campaign(parser.parse_args())
