"""Paired skill ablations against an immutable, built skills directory."""

import argparse
import concurrent.futures
import hashlib
import json
import random
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODEL = 'gpt-6.2-sol'
SYSTEM = 'You are a coding assistant. Give the requested short answer only.'
ARMS = ('full', 'trim', 'minus', 'none')
TRIALS = 3

# Inclusive line ranges in the caa7657 package. Each arm starts from full.
CUTS = {
    'correct': ((9, 10), (17, 23)),
    'no-comments': ((9, 10), (20, 20)),
    'no-prose': ((9, 10), (32, 37)),
    'coordinator': ('; vanilla Pi has none', (19, 26)),
    'evidence': ((8, 9), (23, 40)),
    'hegel': ((17, 18), (41, 42)),
    'hegel-review': ('sizes capped in the domain rather than at materialization, ', (19, 19)),
    'antithesis': ((24, 25), (42, 43)),
    'antithesis-research': ((15, 25), (28, 33)),
    'fuzzing-with-bombadil': ((10, 11), (19, 25)),
    'investigating-bombadil-failures': ((8, 9), (27, 28)),
    'writing-bombadil-specifications': ((8, 9), (27, 28)),
}


# From the portable baseline at 7d9d817, before the ablation patch.
OTEL_CUTS = {
    'otel-instrumentation': ((215, 218), (126, 165)),
    'production-investigation': ((99, 106), (49, 82)),
}


def variant(root, name, arm):
    source = (root / name / 'SKILL.md').read_text()
    if arm == 'none':
        return ''
    if arm == 'full':
        return source
    cuts = OTEL_CUTS if name in OTEL_CUTS else CUTS
    cut = cuts[name][('trim', 'minus').index(arm)]
    if isinstance(cut, str):
        assert source.count(cut) == 1
        return source.replace(cut, '')
    lines = source.splitlines(keepends=True)
    start, end = cut
    del lines[start - 1:end]
    return ''.join(lines)


def cases(suite='cases'):
    result = {}
    source = {'otel': 'otel/cases.txt', 'pressure': 'otel/pressure.txt'}.get(suite, suite + '.txt')
    for line in (HERE / source).read_text().splitlines():
        if line.startswith('['):
            name = line[1:-1]
            result[name] = []
        else:
            question, *answers = line.split('|')
            assert len(answers) in (1, 3) and len(set(answers)) == len(answers)
            if suite != 'cases' and answers[0].isupper() and answers[0].isalpha():
                question += ' Reply only with the selected letters in order, no separators.'
            result[name].append((question, answers))
    names = set(CUTS)
    if suite == 'followup':
        names = {key for key in names if 'bombadil' not in key}
    elif suite == 'review':
        names = {'hegel-review'}
    elif suite in ('otel', 'pressure'):
        names = set(OTEL_CUTS)
    size = {'followup': 4, 'otel': 12}.get(suite, 6)
    assert result.keys() == names and all(len(v) == size for v in result.values())
    return result


def render(case, trial, seed):
    question, answers = case
    if len(answers) == 1:
        return question, answers[0]
    choices = list(answers)
    random.Random(seed).shuffle(choices)
    choices = choices[trial:] + choices[:trial]
    menu = '\n'.join(f'{key}. {value}' for key, value in zip('ABC', choices))
    return f'{question}\n{menu}\nReply with the letter only.', 'ABC'[choices.index(answers[0])]


def passed(answer, expected):
    return answer.strip().strip('`').strip() == expected


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def ask(system, prompt):
    command = ['pi', '--no-extensions', '--no-mcp', '--no-tools', '--no-context-files',
               '--no-skills', '--no-prompt-templates', '--no-session', '--no-approve',
               '--model', f'openai/{MODEL}', '--thinking', 'low', '--mode', 'json',
               '--system-prompt', system, '-p', prompt]
    with tempfile.TemporaryDirectory() as cwd:
        proc = subprocess.run(command, cwd=cwd, capture_output=True, text=True, timeout=90)
    events = [json.loads(line) for line in proc.stdout.splitlines()]
    ends = [e for e in events if e['type'] == 'agent_end']
    if proc.returncode or not ends:
        raise RuntimeError(f'pi failed: {proc.returncode} {proc.stderr[-300:]}')
    messages = ends[-1]['messages']
    reply = messages[-1]
    if reply.get('stopReason') == 'error':
        raise RuntimeError(reply.get('errorMessage', 'provider error'))
    assert len(ends) == 1 and [m['role'] for m in messages] == ['system', 'user', 'assistant']
    sections = messages[0]['sections']
    assert set(sections) == {'preamble', 'model', 'cwd'} and sections['preamble'] == system
    assert [c['text'] for c in messages[1]['content']] == [prompt]
    assert (reply['provider'], reply['model'], reply['thinkingLevel']) == ('openai', MODEL, 'low')
    assert not any(e['type'].startswith('tool_') for e in events)
    assert reply['stopReason'] == 'stop'
    return ''.join(c['text'] for c in reply['content'] if c['type'] == 'text')


def jobs(root, pilot, suite='cases'):
    tasks = cases(suite)
    for trial in range(1 if pilot else TRIALS):
        for name, group in tasks.items():
            for index, case in enumerate(group):
                prompt, expected = render(case, trial, name + str(index))
                assert passed(expected, expected) and not passed('?', expected)
                arms = ARMS if (index + trial) % 2 == 0 else ARMS[::-1]
                for arm in ('full',) if pilot else arms:
                    skill = variant(root, name, arm)
                    system = SYSTEM + ('\n\n' + skill if skill else '')
                    yield [name, index, trial, arm], system, prompt, expected


def run(job):
    key, system, prompt, expected = job
    try:
        return [*key, ask(system, prompt)]
    except (RuntimeError, subprocess.TimeoutExpired) as exc:
        return [*key, None, str(exc)[:350]]


def collect(plan, pilot, out, worker=run):
    fingerprint = digest(json.dumps(plan))
    with out.open('x') as output, concurrent.futures.ThreadPoolExecutor(4) as pool:
        print(json.dumps({'plan': fingerprint, 'pi': subprocess.check_output(['pi', '--version'], text=True).strip(),
                          'model': MODEL, 'pilot': pilot}), file=output, flush=True)
        for row in pool.map(worker, plan):
            print(json.dumps(row), file=output, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--pilot', action='store_true')
    parser.add_argument('--suite', choices=['cases', 'followup', 'review', 'otel', 'pressure'], default='cases')
    args = parser.parse_args()
    plan = list(jobs(args.package, args.pilot, args.suite))
    collect(plan, args.pilot, args.out)
