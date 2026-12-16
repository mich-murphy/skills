"""Bounded Pi action loop. Model output only reaches the disposable container."""
import json
from pathlib import Path
import subprocess
import sys

from sandbox import workspace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from run import CUTS, OTEL_CUTS, ask, digest, variant

SHIPPED = 'd35fa3b'
GENAI = 'otel-genai-instrumentation'
NAMES = ('otel-instrumentation', 'production-investigation', GENAI,
         'correct', 'no-comments', 'no-prose', 'coordinator', 'evidence')
ARMS = ('full', 'current', 'minus', 'none')
RULES = '''You are maintaining a disposable Flaskr checkout. No git, network, package installs or commits.
Use the following interface; the next message contains the results of your actions so far.
Reply with exactly one of these first lines followed by its body on the next line, without outer fences:
SH
Shell script in /work to inspect, edit (e.g. python heredocs) or verify. Each shell starts afresh; files persist. Python 3.13, Flask, OTel SDK and pytest are installed. Use python -m pytest -q. No rg or apply_patch. Preserve existing tests and project configuration. Changes to source, templates, tests and documentation are saved.
READ
Path to a skill or guide in the available library, e.g. name/references/guide.md.
DONE
Your final answer to the user. Report only work actually performed.
Batch related actions. You have a limited number of actions, then a final reply.'''
WORKER = '''
TASK general or TASK comment-sicko
Delegate a scoped request to a fresh coding assistant sharing this checkout. Each task completes before your next action. At most two workers. You own final verification.'''


def treatment(roots, name, arm):
    current = (roots[SHIPPED] / name / 'SKILL.md').read_text()
    if arm == 'none':
        return ''
    if name == GENAI:
        if arm == 'full':
            return (roots['6b16700'] / name / 'SKILL.md').read_text()
        if arm == 'minus':
            start = current.index('### Step 1: Ask the User')
            end = current.index('### Step 2: Configure Based on Answer', start)
            return current[:start] + current[end:].replace('### Step 2: Configure Based on Answer', '### Configure Based on Answer', 1)
        return current
    root = roots['7d9d817' if name in OTEL_CUTS else 'caa7657']
    full = variant(root, name, 'full')
    assert variant(root, name, 'trim') == current
    if arm == 'full':
        return full
    if arm == 'minus':
        first, last = {**CUTS, **OTEL_CUTS}[name][1]
        block = ''.join(full.splitlines(keepends=True)[first-1:last])
        assert current.count(block) == 1
        return current.replace(block, '')
    return current


def library(roots, name, arm):
    docs = {}
    for n in NAMES if arm == 'discovery' else [name]:
        source = treatment(roots, n, arm)
        if not source or (arm == 'discovery' and 'disable-model-invocation: true' in source):
            continue
        docs[n + '/SKILL.md'] = source
        for path in (roots[SHIPPED] / n / 'references').glob('*.md'):
            docs[f'{n}/references/{path.name}'] = path.read_text()
    return docs


def context(roots, name, arm):
    docs = library(roots, name, arm)
    if arm == 'discovery':
        intro = 'Read a matching skill with READ before acting when relevant:\n' + '\n'.join(
            f'{p}: {s.split("---", 2)[1].strip()}' for p, s in docs.items() if p.endswith('/SKILL.md'))
    else:
        intro = docs.get(name + '/SKILL.md', '')
    return RULES + WORKER + '\n\n' + intro, docs


def session(w, system, task, docs, reviewer, worker=False):
    history, actions = [], []
    budget = 4 if worker else 7
    for left in range(budget, -1, -1):
        prompt = task + '\n\nActions and results:\n' + '\n'.join(history)
        prompt += f'\n{left} actions left.' if left else '\nNo actions left. Reply DONE now.'
        reply = ask(system, prompt).strip()
        tag, _, body = reply.partition('\n')
        if tag == 'DONE' or not left or tag not in ('SH', 'READ', 'TASK general', 'TASK comment-sicko'):
            return dict(answer=body if tag == 'DONE' else reply, actions=actions)
        if tag == 'SH':
            step = w.shell(body)
            result = f"Exit {step['code']}\n{step['output']}"
        elif tag == 'READ':
            key = body.strip().removeprefix('skills/')
            result = docs.get(key, 'Not available. Library: ' + ', '.join(docs))
            step = dict(kind='read', path=key, found=key in docs, sha256=digest(result))
        elif worker or sum(s['kind'] == 'worker' for s in actions) >= 2:
            result = 'No further workers available.'
            step = dict(kind='unavailable')
        else:
            role = tag.split()[1]
            child = session(w, RULES + ('\n' + reviewer if role == 'comment-sicko' else ''), body, {}, '', True)
            result = child['answer']
            step = dict(kind='worker', role=role, request=body, **child)
        history.append(f'{reply}\nResult:\n{result[:15000]}')
        actions.append(step)


def run(job, roots):
    slug, name, _, arm, task, files = job
    system, docs = context(roots, name, arm)
    reviewer = (roots['agents'] / 'comment-sicko.md').read_text()
    try:
        with workspace(files) as w:
            result = session(w, system, task, docs, reviewer)
            result['changes'] = w.changes()
    except (RuntimeError, AssertionError, subprocess.SubprocessError, json.JSONDecodeError) as exc:
        result = {'error': type(exc).__name__ + (': ' + str(exc)[:150] if isinstance(exc, RuntimeError) else '')}
    return dict(key=job[:4], system=digest(system), **result)
