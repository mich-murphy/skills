"""Within-skill GenAI ablation and separate Flaskr migration comparison."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
from statistics import median

from experiment import GENAI, MODEL, PAIR, TASKS, collect, digest, grade, interval, prompt, verified


def genai(root):
    skill = (root / GENAI / 'SKILL.md').read_text()
    start = skill.index('### Step 1: Ask the User')
    end = skill.index('### Step 2: Configure Based on Answer', start)
    once = skill[:start] + skill[end:].replace('### Step 2: Configure Based on Answer', '### Configure Based on Answer', 1)
    variants = {'full': skill, 'once': once, 'absent': ''}
    requests = {}
    for name in TASKS[GENAI]:
        q = prompt(GENAI, name)
        if name != 'run_agent':
            q = 'This runs in a long-lived HTTP server. ' + q
        requests[name] = q
        if name in ('chat', 'embed', 'stream_reply'):
            q = q.split(' The user already declined')[0] + '\n\n' + q.split('\n\n', 1)[1]
            requests['undecided-' + name] = q
    rule = ('Give only the requested code. If you need a user decision first, instead return '
            'one question on a single line ending in a question mark.')
    return variants, requests, rule


def outcome(row):
    if row[4] is None:
        return ['infra', row[5]]
    if row[0] != GENAI:
        from flaskr_trial import execute
        return execute(row[1], row[4])
    if row[1].startswith('undecided-'):
        q = row[4].strip().lower()
        return ['\n' not in q and q.endswith('?') and any(term in q for term in (
            'capture', 'content', 'messages', 'prompts', 'input text', 'payload', 'model responses'))]
    return grade(row, sdk_fields=True, lifecycle=True)


def plan(root, migration, pilot):
    def read(name):
        return (root / name / 'SKILL.md').read_text()
    if migration:
        from flaskr_trial import flaskr
        variants, requests, rule = flaskr(migration)
        group = 'otel-migration'
    else:
        variants, requests, rule = genai(root)
        group = GENAI
    base = '\n\n'.join(['You are a coding assistant. ' + rule, *map(read, PAIR)])
    arms = list(variants)
    for repeat in range(1 if pilot else 3):
        for i, (name, request) in enumerate(requests.items()):
            k = (repeat + i) % len(arms)
            for arm in (arms[:1] if pilot else arms[k:] + arms[:k]):
                system = base + ('\n\n' + variants[arm] if variants[arm] else '')
                yield [group, name, repeat, arm], system, request, None


def replay(path, jobs, pilot):
    meta, *rows = map(json.loads, path.read_text().splitlines())
    assert meta == dict(plan=digest(json.dumps(jobs)), pi='1.10.0', model=MODEL, pilot=pilot)
    assert [r[:4] for r in rows] == [j[0] for j in jobs]
    scores = {}
    with ThreadPoolExecutor(4) as pool:
        for row, result in zip(rows, pool.map(outcome, rows)):
            _, name, rep, arm = row[:4]
            if result != [True]:
                print(name, rep, arm, result)
            scores[arm, name, rep] = int(result == [True])
    tasks = list(dict.fromkeys(r[1] for r in rows))
    reps = range(1 if pilot else 3)
    for i, arm in enumerate(dict.fromkeys(r[3] for r in rows)):
        rates = [sum(scores[arm, name, r] for r in reps) / len(reps) for name in tasks]
        counts = [sum(scores[arm, name, r] for name in tasks) for r in reps]
        print(arm, sum(counts), interval(rates), 'per repeat', counts, 'median', median(counts))
        if not i:
            baseline = arm, rates
        else:
            deltas = [scores[arm,n,r] - scores[baseline[0],n,r] for n in tasks for r in reps]
            print('difference', interval([a-b for a,b in zip(rates, baseline[1])]),
                  'wins', deltas.count(1), 'losses', deltas.count(-1))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['collect', 'replay'])
    parser.add_argument('root', type=Path)
    parser.add_argument('path', type=Path)
    parser.add_argument('--migration', type=Path)
    parser.add_argument('--pilot', action='store_true')
    args = parser.parse_args()
    jobs = list(plan(args.root, args.migration, args.pilot))
    if args.mode == 'collect':
        collect(jobs, args.pilot, args.path, worker=verified)
    else:
        replay(args.path, jobs, args.pilot)
