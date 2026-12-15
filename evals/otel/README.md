# Portable tracing skills: ablation registration

[Results and Pi verification](results.md)

Can we remove guidance from the **portable baseline**, not the unmodified provider plugin, without losing useful decisions? The user asked for “the minimal set of skills” for instrumentation, trace setup and analysis and “the minimal amount of patches”. The two entry points come from [Honeycomb's skills](https://github.com/honeycombio/agent-skills/tree/bfeca3a3cb5418c5f0c65871522ec8caa389871d/honeycomb/skills) at the `flake.lock` revision. Use `otel-instrumentation` for SDK setup, local verification and custom spans, and `production-investigation` for analysis. The latter includes the waterfall guide, not the provider's MCP playbooks or UI guide. No separate search/verification plugin, specialized migration or GenAI skills are needed for this scope.

## Before running

The upstream pressure scenarios assume the plugin. In [30 exploratory replies](discovery.jsonl), the unassisted model handled most ordinary span questions but guessed reference names, mistook a waterfall gap for a browser problem and suggested listing files by modification time to find a recent trace. It correctly computed independent sampling. The upstream example confuses the fraction of *requests* sampled as errors (0.001 × 0.01) with the fraction of *errors* sampled (0.01). Probe both quantities. Reference answers for HTTP follow the [OTLP exporter specification](https://opentelemetry.io/docs/specs/otel/protocol/exporter/); sampler names follow the [SDK environment specification](https://opentelemetry.io/docs/specs/otel/configuration/sdk-environment-variables/). Other keys, workflow and paths are from the built baseline. Resource-free examples are synthetic, not customer telemetry.

Use the [existing protocol](../README.md) and runner: hosted GPT-6.2-sol, Pi 1.10.0, low thinking, empty temporary directories, no tools/MCP, isolated system-prompt injection with transcript checks, paired submission order reversed on alternate tasks/trials. `cases.txt` groups twelve cases per skill with the expected literal after `|` or the correct choice followed by two distractors. Menu order rotates; fixed multiselects use ordered letters. Exact comparison after stripping whitespace and surrounding backticks. No judge. One full pilot per task then three trials per task per arm, covering the three menu positions. No excluded or replaced replies; count infrastructure errors separately as failures and block cuts if any cell is incomplete. Keep the task-clustered 95% intervals and range rule; a tie is inconclusive, not proof of equivalence.

`run.py:OTEL_CUTS` freezes independent deletions relative to `7d9d817`:

- `full`: the Nix package after the two portability patches. `none`: no skill.
- `otel-instrumentation`: `trim` removes only the misleading sampling arithmetic paragraph, preserving the strategy and risk. `minus` removes exception guidance including the compatibility processor.
- `production-investigation`: `trim` removes the repeated “Stay on the Path” block. `minus` removes comparison through reporting (steps 3–6).

Only `trim` is eligible to ship. Require zero lost full passes, all targeted arithmetic or confirmation-bias probes correct, and a majority advantage for full over none or minus on two distinct tasks. Additionally require either demonstrably incorrect text or duplicated instructions whose actions remain explicit. Do not drop unique operational safeguards, even at ceiling. No pooling with the earlier twelve skills. This measures loaded decisions, not reference reading or completed incidents. Check Pi commands and local trace delivery separately.

## Pressure follow-up

The main pilot saturated, and in the first partial main results, most differences were on names, paths or step numbers. Before new runs, register `pressure.txt` as a separate regression check: six additional decisions per skill, including misleading sampling denominators, log promotion, an overconfident incident lead and confounded releases. Same arms, harness, one pilot per case, three scored repeats, grader, and no exclusions. Keep this set separate: any lost full pass or missed arithmetic or verification case vetoes the corresponding cut; it cannot rescue a rejected main result. Stop after this check.

## Replay

```sh
tmp=$(mktemp -d)
git archive 7d9d817 | tar -x -C "$tmp"
base=$(nix build --no-link --print-out-paths --no-write-lock-file "path:$tmp#default")
python3 -B evals/run.py "$base" "$tmp/pilot.jsonl" --suite otel --pilot
python3 -B evals/run.py "$base" "$tmp/trials.jsonl" --suite otel
python3 -B evals/run.py "$base" "$tmp/pressure-pilot.jsonl" --suite pressure --pilot
python3 -B evals/run.py "$base" "$tmp/pressure-trials.jsonl" --suite pressure
python3 -B evals/report.py "$base" otel
```

The report command checks the archived replies. To score new replies instead, copy `evals/{run,report}.py` to a temporary directory with the `otel/` case files and four results JSONL files beneath it and run that copy of `report.py`.
