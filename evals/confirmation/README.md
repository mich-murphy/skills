# Can the shipped skills still complete Flaskr work?

[Results and limitations](results.md) · [Ownership and controls](brief.md)

## Registered design

The [earlier decisions](../README.md) were short, loaded prompts. The [migration comparison](../selection/followup.md) used a real project but the model could not interact with it and both arms hit ceiling. Prior replies could compute ordinary sampling but guessed guide names, attributed waterfall gaps without evidence and missed parts of the worker review and restart procedures. Those failure modes motivate executable work and a separate discovery measurement. This is a confirmation screen, **not** a new pruning mandate.

Freeze `agent.py`, `sandbox.py`, `judge.py`, `campaign.py` and each phase's case modules before that phase. Each task gets a full pilot, then three matched repetitions with rotated order. Keep saturated tasks. Test each target in isolation. For seven skills compare original (`caa7657` or portable `7d9d817`), current (`d35fa3b`, asserted identical to the earlier trim), current minus the earlier independent block, and absent. GenAI compares its first portable version (`6b16700`), current, current minus the repeated consent question, and absent. GenAI full → current includes corrections, not just pruning. Keep the current guide library available to loaded arms. No other installed skills are loaded.

Measure discovery separately on the same tasks, three repetitions with the shipped frontmatter catalog instead of injected instructions. Honor `disable-model-invocation` (three explicit-only skills omitted). Count an open only if the model actually requested the target via READ and received its text. This measures selection under this interface, not the native Pi loader. Reference reads are also recorded.

Pi 1.10.0, hosted GPT-6.2-sol low via `../run.py:ask`. Each action is an isolated no-native-tools Pi request with the same system text and cumulative action history. Verify system, user, model, no native tools and successful completion from each transcript; store actions, final answer and source snapshot rather than reasoning. Only the driver has Docker access. One fresh unprivileged offline Flaskr workspace per assignment, no host mounts, no grader, no history, read-only root. Commands may edit and run pytest. TASK uses a real fresh Pi worker with the same workspace, serially; no simulated acknowledgements. Budget guesses: seven parent actions plus final answer, two workers of four actions each, 20 seconds per command, 90 seconds per Pi request, six concurrent assignments per collection (the two phases can overlap). These are bounds, not performance measurements. No open-ended retries. Infrastructure or transcript failures count against assigned totals and block decisions on affected comparisons. Do not replace, exclude, repair or silently drop a response.

Pass = workspace activity, unmodified upstream suite passes in a fresh offline container, plus the task-specific checks on the final files or report. No model judge. Probes are not exhaustive; replaying checks is not re-running inference. Preserve raw final answers, commands and bounded outputs. Report each arm's passes, median and range by repeat and paired differences (means ± 1.96 task-clustered SE). Only two tasks per skill; zero spread is not zero uncertainty. A tie does not establish equivalence. Zero accepted loss: flag any full-pass/current-fail pair for inspection. Restore only a reproduced instruction-linked regression (same failure on ≥2 of 3 pairs on a task, passing controls, no infrastructure ambiguity); otherwise report unresolved. No further deletion based on this screen alone. Separately report failures common to both arms.

## Phase 1: tracing

`telemetry.py`: real Flask routes, SQLite failure telemetry and SQL disclosure, W3C parent sampling through a worker, streaming token totals and early close, tool failure recovery without payload capture. Model calls are local fixtures. `incidents.py`: diagnose misleading release hypotheses using SDK exports from real Flaskr requests. Latency timestamps are scripted, not a speed measurement. Require replay action, unmodified application and correct structured cohort and trace evidence; qualitative handoff is not scored. All six references passed the 24 upstream tests and hidden probes, and all six negative controls failed before collection.

## Phase 2: maintenance and engineering

Apply the same frozen protocol independently. `maintenance.py` checks shared form ownership by changing one template label and rendering both routes, direct SQLite inserts/updates, and replacing prose with executable ordering and database reset tests that reject mutations while retaining policy. `practice.py` checks scoped comment deletion with attribution and reference preservation, observed SQL counts and cache headers rather than stale release claims, and two handoffs requiring a real worker, parent verification and a regression test that fails on the original page. For comments the product is scored; worker use is a separate process observation. For coordinator the user explicitly requests delegation and independent verification; the probes are not a measure of live parallel steering. Unstructured explanations are inspected, not model-graded.

All ten positive controls and all ten negative controls passed their preflight expectations. The first home notice reference overwrote the existing index markup and failed the upstream test; it was corrected to preserve the original, before inference. Synthetic worker action records are used only to validate the grader. Scored sessions run actual workers when requested.

**Pre-scoring clarification after the engineering pilot (7/10):** both `correct` pilots appended tests to existing upstream files, conflicting with the byte-for-byte suite guard, and several replies included multiple action markers in one shell script. Explicitly require new files for additional tests and one action per reply in every engineering arm, including discovery. Retain the untouched pilot, grades and guards. One pilot's delegated worker acknowledged without acting; the parent recovered the edit but failed the worker check. No change to tracing sessions already running.

## Replay

Use the [pinned Flaskr build](../selection/followup.md#replay) to build `skill-flaskr` first. The work image removes the previous grader. The tutorial and excerpts are distributed under [Flaskr's license](Flaskr.LICENSE). Run from the repo root on the same host platform with Pi 1.10.0, Nix, Docker and Python 3.9+:

```sh
set -eu
root=$(mktemp -d)
mkdir "$root/pkgs"
for ref in caa7657 7d9d817 6b16700 d35fa3b; do
  mkdir "$root/$ref"
  git archive "$ref" | tar -x -C "$root/$ref"
  nix build --no-write-lock-file --out-link "$root/pkgs/$ref" "path:$root/$ref#default"
done
nix build --no-write-lock-file --out-link "$root/pkgs/agents" "path:$root/d35fa3b#agents"
cd evals/confirmation
docker build --network none -t flaskr-work - < Dockerfile
for phase in tracing engineering; do
  python3 -B campaign.py controls "$phase"
  for mode in pilot matched discovery; do
    file="$phase-$mode.jsonl"
    gzip -dc "records/$file.gz" > "$root/$file"
    python3 -B campaign.py replay "$phase" "$mode" "$root/pkgs" "$root/$file"
  done
done
```

Replay verifies the prompt plan, assignments, injected instruction and opened-document hashes, and recomputes pass/fail from the saved project changes and action records. It does not replay shell commands from the transcript, or recontact a model. Like any application check, it executes generated code: use only the provided isolated Docker path. Use `collect` instead of `replay` with a fresh output path for paid inference. The JSONL header identifies the plan, model and Pi version. Remaining rows contain the case, skill, repeat and arm in `key`; inspect `actions`, `changes`, `answer`, and `failures` together. Outputs longer than 6,500 characters are head/tail bounded. READ delivers at most 15,000 characters per action; the digest covers the source file. Replaying an archive does not independently re-verify the original Pi provider sessions.

To inspect process failures, run `python3 -B audit.py` in this directory. This post-hoc diagnostic never changes the scores. For failed evidence reports it checks for the entire output of a fresh observation inside an archived action and compares the reported fields. For failed handoffs with a saved project it exercises the rendered page and runs the submitted notice test against the original template. This isolates the saved artifact from whether the worker acted or a shell exited cleanly.
