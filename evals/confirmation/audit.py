"""Post-hoc diagnostics only. No changes to the registered checks or outcomes."""
import gzip
import json
import shlex

from agent import GENAI
from campaign import report
from practice import ANSWERS, CASES, NOTICES, REPLAY
from sandbox import HERE, workspace


def evidence(slug, row):
    with workspace(CASES[slug][2]) as w:
        reference = w.shell('python observe.py')
    assert reference['code'] == 0 and reference['output']
    observed = any('observe.py' in a.get('command', '') and reference['output'] in a['output']
                   for a in row['actions'])
    answer = row['answer']
    data, _ = json.JSONDecoder().raw_decode(answer[answer.index('{'):])
    expected = json.loads(ANSWERS[slug].splitlines()[0])
    return dict(output=observed, report=all(data.get(k) == v for k, v in expected.items()))


def notice(slug, row):
    key, url = NOTICES[slug]
    template = next(iter(CASES[slug][3]))
    probe = REPLAY + f'''    before = client.get('{url}').data
    app.config['{key}'] = '<editorial>'
    after = client.get('{url}').data
    assert b'&lt;editorial&gt;' not in before
    assert b'&lt;editorial&gt;' in after and b'<editorial>' not in after
'''
    with workspace({**CASES[slug][2], **row['changes']}) as w:
        rendered = w.shell('python -c ' + shlex.quote(probe))
        original = w.shell(f'cp /src/tutorial/{template} {template} && python -m pytest -q tests/test_notice.py')
    return dict(rendered=rendered['code'] == 0, detects_missing=original['code'] == 1 and 'failed' in original['output'])


def audit():
    matched, discovery = [], []
    for path in sorted((HERE / 'records').glob('*.jsonl.gz')):
        with gzip.open(path, 'rt') as f:
            next(f)
            for row in map(json.loads, f):
                if 'matched' in path.name:
                    matched.append(row)
                elif 'discovery' in path.name:
                    discovery.append(row)
                if not row['failures']:
                    continue
                slug, skill, rep, arm = row['key']
                if 'error' in row:
                    detail = 'infrastructure'
                elif skill == 'evidence':
                    detail = evidence(slug, row)
                elif skill == 'coordinator':
                    detail = notice(slug, row)
                else:
                    detail = row['failures']
                print(path.name, slug, rep, arm, detail)
    report({
        'all': matched,
        'trim-only': [r for r in matched if r['key'][1] != GENAI],
        'catalog': discovery,
    })


if __name__ == '__main__':
    audit()
