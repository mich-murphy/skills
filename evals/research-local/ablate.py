"""Is removing the separate antithesis skill needed, or does a smaller change do?"""

import argparse
import concurrent.futures
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('research_local', HERE / 'run.py')
rl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rl)

rl.SCENARIOS.clear()
rl.SCENARIOS.update({
    'plan': ('queue', 'Find the untested failure risks in this job queue and plan how we should test them. '
                      'Write the plan to PLAN.md. Do not change the code.'),
    'harden': ('queue', 'Look for race and crash bugs in this job queue and work out how we stop them coming back. '
                        'Write what you find to PLAN.md. Do not change the code.'),
    'named': ('queue', 'Plan an Antithesis workload for this job queue. Write the plan to PLAN.md. '
                       'Do not change the code.'),
})
TRIALS = 5

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('keep', type=Path)
    parser.add_argument('narrow', type=Path)
    parser.add_argument('drop', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    arms = ['keep', 'narrow', 'drop']
    work = [(arm, getattr(args, arm), scenario, trial) for trial in range(TRIALS) for scenario in rl.SCENARIOS
            for arm in arms[trial % 3:] + arms[:trial % 3]]
    with args.out.open('x') as out, concurrent.futures.ThreadPoolExecutor(6) as pool:
        for row in pool.map(rl.session, work):
            print(json.dumps(row), file=out, flush=True)
