# Default GenAI and migration follow-up

## GenAI result: retain both prompts

All three arms passed all 18 implementation checks, including the long-lived HTTP and suspended-worker cases. The difference was **asking before coding** when the user had not decided about content capture, not observed disclosure. The full skill asked on all six chat and streaming attempts and one of three embedding attempts. Removing the second question lost that one embedding pass, so keep the upstream repetition. The full arm still missed the question twice. Manual inspection of the undecided responses confirmed the questions were about content; returning metadata-only code instead was a protocol failure, not evidence that it captured content.

| GenAI variant | Passes | % ± 1.96 task SE | Paired points vs full | Median per round (range) |
|---|---:|---:|---:|---:|
| Full | 25/27 | 92.6 ± 14.5 | — | 8 (8–9) |
| Ask once | 24/27 | 88.9 ± 21.8 | −3.7 ± 7.3 | 8 (8–8) |
| No GenAI | 18/27 | 66.7 ± 32.7 | −25.9 ± 28.3 | 6 (6–6) |

Full pilot 8/9, missing the embedding question. No missing trials. Both intervals on differences include zero. This does not establish general superiority. Default inclusion is the requested packaging decision.

A separate SDK smoke check executed the first Python chat example with a synthetic provider exception. In the previous package the sentinel appeared in the exported span; in the revised package it did not, while status remained ERROR and `error.type` remained ValueError. The [Python SDK context manager](https://github.com/open-telemetry/opentelemetry-python/blob/v1.41.1/opentelemetry-api/src/opentelemetry/trace/__init__.py) can record exception details automatically. This check does not cover other loggers or parent spans. All 22 Python, JavaScript and Go snippets in the manual, streaming and MCP guides passed syntax checks, not full integrations. The [v1.40 conventions](https://github.com/open-telemetry/semantic-conventions/blob/v1.40.0/docs/gen-ai/gen-ai-spans.md) qualify the conversation ID by availability and distinguish instrumentor opt-in from manual spans.

## Registration: duplicate content-capture question

“Include the genai skill as standard” decides inclusion, not the measured effect. “Minimal change to upstream” limits this ablation to one redundant instruction: the second ask can contradict an existing decision. Keep all seven guides. At `a33cb74`, freeze the deployed portable skill, including conditional convention and conversation handling and error redaction. Keep `.#genai` compatible. Do not change the provider examples into requirements.

Using the original runner and [selection protocol](README.md), compare the same loaded pair plus (a) full GenAI, (b) GenAI minus the repeated ask, or (c) no GenAI. Three rotated repetitions on GPT-6.2-sol low via Pi 1.10.0 after a separate full pilot. The original selection replies exposed redundant flushes, assumptions about sessions and incomplete fixtures. Reuse six implementation cases with full SDK fields and lifecycle checks. Also remove the consent decision on three distinct operations; require a single pre-implementation question about content. Check wording manually for false positives. All nine positive and negative controls behaved as expected before collection.

Report all assignments, missing responses as failures with separate infrastructure accounting, 95% task-clustered intervals on means and paired differences, and paired wins/losses. No adoption on missing responses. No allowed loss: remove the redundant ask only if the single-ask arm loses no full passes, the consent question is retained, and the absent arm loses on at least two tasks. This is a bounded regression check, not a claim of equivalence. No changes based on a saturated tie alone. No tests of references by the inference arms.

## Migration result: no incremental passes

Keep `otel-migration` out. Pair pilot 4/4. Each arm passed 12/12 (100% ± 0; median 4 per round, range 4–4). Paired difference 0 ± 0 points, no wins or losses. All 24 assigned edits applied and passed Flaskr's 24 upstream tests and the relevant runtime checks. No format or infrastructure failures. The nominal zero interval reflects a ceiling, not evidence of equivalence. This evaluates scoped changes to one existing Python project, not migration planning, other languages, distributed systems or independent repository exploration.

## Registration: migrating a complete project

“1 perform further evaluation” refers to `otel-migration`. The preceding implementation comparison had two infrastructure misses and no verified migration failures. Test the same pair with or without the portable migration skill at `6b16700`, not the GenAI skill. Do not load query-patterns or fundamentals. Use [Flaskr from Flask 3.1.2](https://github.com/pallets/flask/tree/2c1b30d0503cfb064f1cb252e6614a06915a362a/examples/tutorial), including SQLite, templates, blueprints, CLI and upstream tests. The model sees the three relevant source files and returns exact edits. Each submission runs in its own offline, unprivileged container with a writable temporary project and no host mounts. No model shell, no live providers.

Four separate change requests in `flaskr_trial.py`: inbound W3C and worker context, app-local SDK rollout with initialization failure, CLI lifecycle on success/failure, and trace/log correlation with existing middleware. A pass requires applying the edits, passing the upstream suite and meeting that request's runtime checks. The unmodified project passed the 24 upstream tests; all four reference edits passed and all four unmodified controls failed the new checks. During preflight, running the CLI outside Flask application context failed even without changes, and upstream tests needed the promised host provider. Supply both before collection. Use the same protocol as above with one pair-only pilot per request and three alternating matched repetitions. Include migration only with gains on at least two requests, no paired losses or missing submissions, and a paired interval strictly above zero. Separately report edit-format failures; don't repair generated code or discard failed runs.

## Replay

Build the [original selection image](README.md#replay-from-the-repository-root) for the GenAI checks. For the Flaskr replay, download the pinned upstream source rather than vendoring an app. From the repository root on the original Linux/arm64 Docker target:

```sh
tmp=$(mktemp -d)
git archive a33cb74 | tar -x -C "$tmp"
base=$(nix build --no-link --print-out-paths "path:$tmp#default")
old=$(mktemp -d)
git archive 6b16700 | tar -x -C "$old"
migration=$(nix build --no-link --print-out-paths "path:$old#default")/otel-migration
cd evals/selection
python3 -B followup.py replay "$base" genai-pilot.jsonl --pilot
python3 -B followup.py replay "$base" genai-trials.jsonl

build=$(mktemp -d)
cp Flaskr.Dockerfile flaskr_trial.py "$build"
curl -fsSL https://codeload.github.com/pallets/flask/tar.gz/2c1b30d0503cfb064f1cb252e6614a06915a362a -o "$build/source.tar.gz"
python3 -m pip download --only-binary=:all: --no-deps -d "$build/wheels" \
  --platform manylinux2014_aarch64 --python-version 3.13 --implementation cp --abi cp313 \
  Flask==3.1.2 pytest==8.4.2 opentelemetry-api==1.41.1 opentelemetry-sdk==1.41.1 \
  opentelemetry-semantic-conventions==0.62b1 typing_extensions==4.16.0 \
  importlib_metadata==8.7.1 zipp==4.1.2 blinker==1.9.0 click==8.5.1 \
  itsdangerous==2.2.0 Jinja2==3.1.6 MarkupSafe==3.0.4 Werkzeug==3.1.9 \
  iniconfig==2.3.1 packaging==26.4 pluggy==1.7.0 Pygments==2.21.0
docker build --network none -f "$build/Flaskr.Dockerfile" -t skill-flaskr "$build"
python3 -B flaskr_reference.py
python3 -B followup.py replay "$base" flaskr-pilot.jsonl --migration "$migration" --pilot
python3 -B followup.py replay "$base" flaskr-trials.jsonl --migration "$migration"
```

For paid inference substitute `collect` and fresh output paths. Archived JSONL includes the assignment plan digest, Pi version, model and raw replies. Replay checks the digest and assignment order; only the original collection verified the Pi transcripts.
