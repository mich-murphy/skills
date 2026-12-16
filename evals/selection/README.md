# Incremental skill selection — registration

Freeze the shipped pair and four independently portable additions at `6b16700`. The exploratory `discovery.jsonl` contains 30 ungraded pair-only replies: the pair often knew individual conventions and formulas; uncertainty remained about applying conventions together, context ownership, actual lifecycle order, metric dimensions and eligibility boundaries. Test generated implementations, not self-reports. No model judge.

- Use `tasks.py` and `app.py` unchanged for both arms. Per domain: six functions × three adjacent, order-balanced matched repetitions, GPT-6.2-sol low via Pi 1.10.0. Control gets the two full installed SKILL.md files, plus gets exactly one additional SKILL.md. `../run.py` verifies injected instructions, prompt, model, absence of tools and fresh context on every transcript before saving a response. No references or automatic discovery in this comparison.
- Pilot the control once per function, separately. Retain all tasks, including saturated ones as regression checks. Do not infer equivalence from saturation. Report every assigned trial and separate infrastructure failures. Missing replies count against the assigned arm; any affected comparison requires a complete rerun before adoption. A checker infrastructure failure stops replay. No dropping invalid code, refusals or tied tasks.
- Grade the whole replacement with `check.py`: optional outer Python fence, no repair. Run in disposable unprivileged offline containers (no host mounts) with the real OpenTelemetry SDK and in-memory exporter; simulated downstream clients, metrics instruments and synthetic traffic. A pass requires every exercised behavior, including the specified trace shape, boundary and data checks. Not exhaustive: e.g. privacy checks use sentinel strings; not all attributes in the developing GenAI conventions are tested. `reference.py` passed all 24 checks before collection. Never run untrusted replies on the host.
- Report pass percentages and mean ± 1.96 standard errors across six task means per domain, also computed on paired changes. Zero accepted loss. Default inclusion requires a paired interval strictly above zero, gains on ≥2 distinct tasks, no observed pass-to-fail regressions or new payload capture. Otherwise keep the pair as default. Report any explicit need-based exception separately, not as an experimental win. Small samples, no multiplicity correction; this is a selection screen, not proof of general utility. No within-skill deletion decisions here.

## Workflow follow-up registration

The 24/24 control pilot left no headroom. Before grading the paired results, register six additional multi-operation requests (`workflows.py`), with their own pilot and three repetitions, same conditions, decisions and exclusions. The handoff is an adaptation of the control flow in the same Agents SDK example, not the complete app. These tasks check actual context at dependencies, scope and exception behavior (including a private string in an exception), cross-boundary attribution, joint dimensions or combined eligibility and budget math. Require a conventional agent tree with session correlation and operation names, no payloads, and a completed flush before handoff suspension. See `boundaries.py` for exact conditions. All six positive controls passed. Keep the workflow results separate: three GenAI tasks, one each for the other domains (descriptive only, no inference from a single task). No repeated pilot tuning. Replay as below adding `--workflows` to each Python command and using `workflow-pilot.jsonl` and `workflow-trials.jsonl`.

## GenAI lifecycle correction registration

In the initial trial responses, ten of the fifteen GenAI additions outside the explicitly suspended worker included `force_flush(`, versus zero controls. The [OTel SDK spec](https://github.com/open-telemetry/opentelemetry-specification/blob/v1.55.0/specification/trace/sdk.md#forceflush-1) reserves this for exceptional boundaries. Compare the original portable addition (arm key `pair` in this follow-up only) against the lifecycle correction (`plus`), both with the same base pair. Keep all six GenAI tasks and scoring, explicitly place the five non-suspending tasks in HTTP servers, and reject per-request flush or shutdown there. Keep the flush-after-end check for the suspending worker. Include standard [OpenAI chat fields](https://github.com/openai/openai-python/blob/v2.15.0/src/openai/types/chat/chat_completion.py) missed in the initial stub. Same repetitions, pilot, intervals, exclusions and gain criterion. All six reference solutions passed. Even a positive finding supports only this correction, not default inclusion. Replay with `--lifecycle "$genai"` (path built from `803af95#genai`), `lifecycle-pilot.jsonl` and `lifecycle-trials.jsonl`. The initial trial replay accepts `--sdk-fields` as a separate post-hoc fixture sensitivity check.

## Source boundaries

Two existing functions, not entire applications: [Google Online Boutique](https://github.com/GoogleCloudPlatform/microservices-demo/blob/6a9b6bb89b8434dd3aaf1e04e6675b92d54ff465/src/recommendationservice/recommendation_server.py#L70-L86) (Apache-2.0, `demo.LICENSE`) and [OpenAI Agents SDK](https://github.com/openai/openai-agents-python/blob/856612f2e23919237bc4514acbc9f072d5134c07/examples/customer_service/main.py#L66-L81) (MIT, `agents.LICENSE`). The other 22 are purpose-built short application functions. [GenAI span conventions v1.40.0](https://github.com/open-telemetry/semantic-conventions/blob/v1.40.0/docs/gen-ai/gen-ai-spans.md). Session correlation is an application requirement, not a claim that every span requires a conversation ID under the standard.

## Replay from the repository root

```sh
tmp=$(mktemp -d)
git archive 6b16700 | tar -x -C "$tmp"
base=$(nix build --no-link --print-out-paths --no-write-lock-file "path:$tmp#default")
revision=$(mktemp -d)
git archive 803af95 | tar -x -C "$revision"
genai=$(nix build --no-link --print-out-paths --no-write-lock-file "path:$revision#genai")
cd evals/selection
python3 -m pip download --only-binary=:all: -d "$tmp/wheels" opentelemetry-sdk==1.41.1
cp Dockerfile check.py boundaries.py "$tmp/"
docker build --network none -t skill-selection "$tmp"
python3 -B experiment.py validate
python3 -B experiment.py replay "$base" --out pilot.jsonl --pilot
python3 -B experiment.py replay "$base" --out trials.jsonl
python3 -B experiment.py replay "$base" --out trials.jsonl --sdk-fields
python3 -B experiment.py replay "$base" --workflows --out workflow-trials.jsonl
python3 -B experiment.py replay "$base" --lifecycle "$genai" --out lifecycle-trials.jsonl
python3 -B experiment.py replay "$base" --lifecycle "$genai" --out lifecycle-trials.jsonl --sdk-fields
```

Replace `replay` with `collect` and use new output paths for fresh paid inference. Replay checks the plan digest and assignment order, not the original provider session.
