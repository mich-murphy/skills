"""Verify assignment and regenerate the results from the saved final answers."""

import json
import math
import statistics as stats
import sys
from pathlib import Path

from run import ARMS, HERE, MODEL, TRIALS, cases, digest, jobs, passed


def interval(values):
    mean = 100 * stats.mean(values)
    radius = 196 * stats.stdev(values) / math.sqrt(len(values))
    return f'{mean:.1f} [{mean-radius:.1f}, {mean+radius:.1f}]'


def verify(path, plan, pilot):
    with path.open() as file:
        meta = json.loads(next(file))
        assert meta == dict(plan=digest(json.dumps(plan)), pi='1.10.0', model=MODEL, pilot=pilot)
        rows = [json.loads(line) for line in file]
    assert len(rows) == len(plan)
    scores = {}
    for row, (key, _, _, expected) in zip(rows, plan):
        assert row[:4] == key
        if row[4] is None:
            print('Infrastructure error:', row, file=sys.stderr)
        scores[tuple(key)] = int(passed(row[4] or '', expected))
    return scores


def summarize(scores, tasks, arms, trials):
    print('| Skill | Arm | Pass/assigned | % [95% CI] | Trial % median (range) | Paired Δ pp vs full [95% CI] | Lost / gained |')
    print('|---|---|---:|---:|---:|---:|---:|')
    for name, group in tasks.items():
        for arm in arms:
            matrix = [[scores[name, i, t, arm] for t in range(trials)] for i in range(len(group))]
            values = list(map(stats.mean, matrix))
            runs = [100 * stats.mean(col) for col in zip(*matrix)]
            flat = sum(matrix, [])
            if arm == 'full':
                base, control = values, flat
            diff = [a-b for a, b in zip(values, base)]
            pairs = [a-b for a, b in zip(flat, control)]
            print(f'| {name} | {arm} | {sum(flat)}/{len(flat)} | {interval(values)} | '
                  f'{stats.median(runs):.1f} ({min(runs):.1f}–{max(runs):.1f}) | '
                  f'{interval(diff) if arm != "full" else "—"} | {pairs.count(-1)} / {pairs.count(1)} |')


if __name__ == '__main__':
    root = Path(sys.argv[1])
    suites = ('otel', 'pressure') if sys.argv[2:] == ['otel'] else ('cases', 'followup', 'review')
    for suite in suites:
        prefix = {'cases': '', 'otel': 'otel/', 'pressure': 'otel/pressure-'}.get(suite, suite + '-')
        for pilot, file in [(True, 'pilot.jsonl'), (False, 'trials.jsonl')]:
            scores = verify(HERE / (prefix + file), list(jobs(root, pilot, suite)), pilot)
            print(f'{prefix}{file}: {sum(scores.values())}/{len(scores)} assigned passed.\n')
        summarize(scores, cases(suite), ARMS, TRIALS)
        print()
