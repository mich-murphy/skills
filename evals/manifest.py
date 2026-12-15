"""Can the Antithesis handoff survive removing a second inventory?"""

import sys
from pathlib import Path

from report import summarize, verify
from run import HERE, SYSTEM, TRIALS, cases, collect, render, variant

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


def narrow(root):
    full = variant(root, NAME, 'full')
    start = full.index('- `antithesis/scratchbook/sut-analysis.md`', full.index('## Output'))
    end = full.index(' include provenance frontmatter', start)
    return (full[:start] + 'In addition to the artifacts under Purpose and Goal, write '
            '`antithesis/scratchbook/existing-assertions.md` and '
            '`antithesis/scratchbook/evaluation/{lens}.md` (one per evaluation lens).\n\n'
            'All top-level scratchbook artifacts' + full[end:])


def plan(root, pilot, confirm=False):
    full = variant(root, NAME, 'full')
    trim = variant(root, NAME, 'trim')
    block = ''.join(full.splitlines(keepends=True)[141:156])
    assert block.startswith('## Output\n') and trim.count(block) == 1
    versions = {
        'full': full, 'trim': trim, 'without-output': full.replace(block, ''),
        'both': trim.replace(block, ''), 'retargeted': retargeted(root),
    }
    if confirm:
        versions = {'full': full, 'narrow': narrow(root)}
    for trial in range(1 if pilot else TRIALS):
        tasks = []
        for prompt, answer in TASKS:
            assert answer == ' '.join(sorted(set(answer.split())))
            tasks.append((prompt + ' Return a space-separated list in ascending alphabetical order, with no other text.', answer))
        if confirm:
            for suite in ('cases', 'followup'):
                for j, case in enumerate(cases(suite)[NAME]):
                    tasks.append(render(case, trial, NAME + str(j)))
        for i, (prompt, answer) in enumerate(tasks):
            arms = list(versions) if (i + trial) % 2 == 0 else list(reversed(versions))
            for arm in ('full',) if pilot else arms:
                yield [NAME, i, trial, arm], SYSTEM + '\n\n' + versions[arm], prompt, answer


if __name__ == '__main__':
    root = Path(sys.argv[1])
    if len(sys.argv) == 4:
        mode = sys.argv[2]
        pilot = {'pilot': True, 'trials': False, 'confirm': False}[mode]
        collect(list(plan(root, pilot, mode == 'confirm')), pilot, Path(sys.argv[3]))
    else:
        for mode in ('pilot', 'trials', 'confirm'):
            pilot = mode == 'pilot'
            file = f'manifest-{mode}.jsonl'
            jobs = list(plan(root, pilot, mode == 'confirm'))
            scores = verify(HERE / file, jobs, pilot)
            print(f'{file}: {sum(scores.values())}/{len(scores)} assigned passed.\n')
            if not pilot:
                arms = ARMS if mode == 'trials' else ('full', 'narrow')
                size = len(scores) // (len(arms) * TRIALS)
                summarize(scores, {NAME: range(size)}, arms, TRIALS)
                print()
