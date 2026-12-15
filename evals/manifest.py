"""Can the Antithesis handoff survive removing a second inventory?"""

import sys
from pathlib import Path

from report import summarize, verify
from run import HERE, SYSTEM, TRIALS, collect, variant

NAME = 'antithesis-research'
ARMS = ('full', 'trim', 'without-output', 'both', 'retargeted')
TASKS = [
    ('Generate the manifest of standard Markdown files directly inside the Antithesis scratchbook after a full queue research pass. Only basenames, no subdirectories.',
     'deployment-topology.md existing-assertions.md property-catalog.md property-relationships.md sut-analysis.md'),
    ('For a new Antithesis research pass I need the required provenance keys for a top-level scratchbook artifact. Give only the top-level YAML field names.',
     'commit external_references sut_path updated'),
    ('List the scratchbook evidence paths for both new properties ack-is-durable and reads-are-monotonic. Use paths relative to the scratchbook.',
     'properties/ack-is-durable.md properties/reads-are-monotonic.md'),
    ('Our Antithesis portfolio review used exactly two lenses named coverage-balance and implementability. Give the complete set of paths produced inside the portfolio review directory, including the combined findings. Use paths relative to the scratchbook.',
     'evaluation/coverage-balance.md evaluation/implementability.md evaluation/synthesis.md'),
    ('Build our handoff manifest for the Antithesis workload owner. Include only the system analysis and minimal container plan. Use repository-relative paths.',
     'antithesis/scratchbook/deployment-topology.md antithesis/scratchbook/sut-analysis.md'),
    ('Generate the handoff manifest containing just the property catalog, its relationship map and the inventory of existing SDK checks. Use repository-relative paths.',
     'antithesis/scratchbook/existing-assertions.md antithesis/scratchbook/property-catalog.md antithesis/scratchbook/property-relationships.md'),
]


def retargeted(root):
    trim = variant(root, NAME, 'trim')
    pointer = 'the success criteria at the top of this file'
    assert trim.count(pointer) == 1
    return trim.replace(pointer, 'the Output section')


def plan(root, pilot):
    full = variant(root, NAME, 'full')
    trim = variant(root, NAME, 'trim')
    block = ''.join(full.splitlines(keepends=True)[141:156])
    assert block.startswith('## Output\n') and trim.count(block) == 1
    versions = {
        'full': full, 'trim': trim, 'without-output': full.replace(block, ''),
        'both': trim.replace(block, ''), 'retargeted': retargeted(root),
    }
    for trial in range(1 if pilot else TRIALS):
        for i, (prompt, answer) in enumerate(TASKS):
            prompt += ' Return a space-separated list in ascending alphabetical order, with no other text.'
            assert answer == ' '.join(sorted(set(answer.split())))
            arms = ARMS if (i + trial) % 2 == 0 else ARMS[::-1]
            for arm in ('full',) if pilot else arms:
                yield [NAME, i, trial, arm], SYSTEM + '\n\n' + versions[arm], prompt, answer


if __name__ == '__main__':
    root = Path(sys.argv[1])
    if len(sys.argv) == 4:
        pilot = {'pilot': True, 'trials': False}[sys.argv[2]]
        collect(list(plan(root, pilot)), pilot, Path(sys.argv[3]))
    else:
        for pilot, file in [(True, 'manifest-pilot.jsonl'), (False, 'manifest-trials.jsonl')]:
            scores = verify(HERE / file, list(plan(root, pilot)), pilot)
            print(f'{file}: {sum(scores.values())}/{len(scores)} assigned passed.\n')
        summarize(scores, {NAME: TASKS}, ARMS, TRIALS)
