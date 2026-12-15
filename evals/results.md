# Loaded-skill ablations: bounded cuts, not a proven minimum

On the 72 main decisions, the packaged skills passed **208/216** versus **128/216** without a skill. The proposed trims passed 207/216 and the larger independent deletions 180/216. The follow-up exposed two real losses hidden by that first comparison. The [registration](README.md) defines the cuts, cases, exclusion and pruning rules; `run.py` gives exact spans in the pre-change `caa7657` package. All counts below include every assignment, not just successful requests.

## Decisions

`Full / trim / minus / none` are exact passes in that order. Each main arm has 18 assignments per skill; each follow-up arm has 12. The skill names correspond to `flake.nix` and the upstream revisions in `flake.lock`.

| Skill | Main | Follow-up | Decision and limiting evidence |
|---|---|---|---|
| correct | 18 / 18 / 18 / 16 | 12 / 12 / 12 / 6 | Remove the repeated mission. Waiver fields and the already-recorded rule distinguish full from none, but the hierarchy probes don't isolate the longer block. |
| no-comments | 18 / 18 / 18 / 15 | 12 / 12 / 9 / 6 | Remove the repeated opening, retain the worker audit: without it, the model missed the `MUST KILL` label three times. |
| no-prose | 18 / 18 / 14 / 14 | 12 / 12 / 11 / 6 | Remove the repeated mission, retain the comparison protocol. The middle condition and replicate count were both missed after the larger deletion. |
| coordinator | 18 / 18 / 18 / 18 | 12 / 12 / 12 / 6 | Remove the repeated stock-harness caveat, not the tool checks or resume procedure. Only the template and playbook paths discriminated here. |
| evidence | 18 / 18 / 13 / 13 | 12 / 12 / 9 / 7 | Remove the opening restatement. Keep the design section: the larger cut changed spread and unknown-limiter verdicts. |
| hegel | 18 / 18 / 18 / 15 | 12 / 9 / 11 / 2 | Keep the introduction: all three Rust answers changed from `hegeltest` to `hegel` when it was removed. |
| hegel-review | 18 / 18 / 18 / 17 | 12 / 12 / 12 / 11 | Keep. Neither set distinguished the skill on two majority cases. |
| antithesis | 18 / 18 / 12 / 3 | 12 / 9 / 12 / 0 | Keep. Without the dependency reminder, three replies chose only doctor. Without the unattended paragraph, all six budget answers were wrong. No compute was provisioned. |
| antithesis-research | 18 / 18 / 18 / 8 | 12 / 12 / 12 / 0 | The early inventory duplicates the output contract, but deleting it alone breaks the self-review pointer. See the interaction below. |
| fuzzing-with-bombadil | 16 / 15 / 15 / 3 | — | Keep this thin stub. The heading comparison lost one strict pass to formatting. The project-local command was inferable from the prompt; this does not justify deleting the example. |
| investigating-bombadil-failures | 15 / 15 / 9 / 3 | — | Keep. Removing the handoffs lost all six adjacent-guide choices. |
| writing-bombadil-specifications | 15 / 15 / 9 / 3 | — | Keep. Removing the handoffs lost all six adjacent-guide choices. |

## What the comparisons support

Full outperformed none by the registered interval and range rule on both Antithesis skills and the three Bombadil stubs in the main screen, and on Hegel and both Antithesis skills in the follow-up. Those cases often require exact local names or defaults. This is evidence of **information supplied by the loaded text**, not agent effectiveness on arbitrary projects. The small number of distinct tasks, related prompts and menu cues limit inference. Three repeated misses on one task veto a cut; they are not three independent tasks. A tie or a single case loss does not establish a population effect. The repeated text was pruned by the stated redundancy policy, not because an equivalence margin was proven.

The main pilot passed 69/72. Its three misses and all eight full-arm main misses were valid project-local commands inside `sh` fences. They remain failures under the frozen literal grader. Checking the 15 reference command slots against the pinned `bombadil 0.8.1` binary on PATH and via a temporary `node_modules/.bin/bombadil` symlink returned the intended guide titles. This checks command routing, not an npm install or a campaign. No model-produced command was executed.

## Additional probes and package check

- The extra Hegel review snippets saturated: **18/18 in each arm**, even without the skill. They supply no evidence for a smaller checklist.
- Antithesis Research: full **18/18**; no Purpose **15/18** (extra workflow filenames); retargeted **15/18** (same problem); no Output **15/18** (only `external_references` instead of four keys); neither **12/18**. These are concrete regression examples, not precise effect estimates.
- Removing only the repeated paths from Output, keeping both unique paths, the full Purpose list and all provenance rules, gave **48/48 vs 48/48** on the 16 seen tasks. The patch applies this narrower variant, not the first proposed trim.
- On the five other changed skills, full and the selected trims each passed **150/150**. Across the six shipped variants that's **198 paired decisions with no lost pass**. No instruction was cut from the other six skills. These were short, isolated decisions, not end-to-end rollouts. The retained instructions are **not** all individually justified.
- Built `nix build --no-link --print-out-paths --no-write-lock-file .#default` and compared the 84 files under the twelve skill directories to the baseline, substituting only the five `variant(..., 'trim')` texts and `manifest.narrow`. All matched byte for byte. Their combined SKILL.md size changed from 46,756 to 45,893 bytes (−863). References, licenses and pinned revisions didn't change.

## All assigned replies

1,554 scored replies plus 120 pilots, zero infrastructure exclusions or replacement trials. 36 separate discovery replies are not scored. The JSONL files store the plan hash then zero-based case and repeat indices alongside arm and raw response. The plan hash binds the transcript-checked inputs, not the model's attention. No model judge, no external workload, no Claude or self-hosted inference. For the counts, paired differences and task-clustered intervals below, rerun `report.py` and `manifest.py` as in [Replay](README.md#replay). Intervals are the registered normal approximations, not clipped to percentages. Zero estimated spread at the ceiling does not imply certainty.

pilot.jsonl: 69/72 assigned passed.

trials.jsonl: 723/864 assigned passed.

| Skill | Arm | Pass/assigned | % [95% CI] | Trial % median (range) | Paired Δ pp vs full [95% CI] | Lost / gained |
|---|---|---:|---:|---:|---:|---:|
| correct | full | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | — | 0 / 0 |
| correct | trim | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| correct | minus | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| correct | none | 16/18 | 88.9 [67.1, 110.7] | 83.3 (83.3–100.0) | -11.1 [-32.9, 10.7] | 2 / 0 |
| no-comments | full | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | — | 0 / 0 |
| no-comments | trim | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| no-comments | minus | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| no-comments | none | 15/18 | 83.3 [50.7, 116.0] | 83.3 (83.3–83.3) | -16.7 [-49.3, 16.0] | 3 / 0 |
| no-prose | full | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | — | 0 / 0 |
| no-prose | trim | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| no-prose | minus | 14/18 | 77.8 [50.2, 105.3] | 66.7 (66.7–100.0) | -22.2 [-49.8, 5.3] | 4 / 0 |
| no-prose | none | 14/18 | 77.8 [50.2, 105.3] | 83.3 (66.7–83.3) | -22.2 [-49.8, 5.3] | 4 / 0 |
| coordinator | full | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | — | 0 / 0 |
| coordinator | trim | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| coordinator | minus | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| coordinator | none | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| evidence | full | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | — | 0 / 0 |
| evidence | trim | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| evidence | minus | 13/18 | 72.2 [36.8, 107.7] | 66.7 (66.7–83.3) | -27.8 [-63.2, 7.7] | 5 / 0 |
| evidence | none | 13/18 | 72.2 [36.8, 107.7] | 66.7 (66.7–83.3) | -27.8 [-63.2, 7.7] | 5 / 0 |
| hegel | full | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | — | 0 / 0 |
| hegel | trim | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| hegel | minus | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| hegel | none | 15/18 | 83.3 [50.7, 116.0] | 83.3 (83.3–83.3) | -16.7 [-49.3, 16.0] | 3 / 0 |
| hegel-review | full | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | — | 0 / 0 |
| hegel-review | trim | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| hegel-review | minus | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| hegel-review | none | 17/18 | 94.4 [83.6, 105.3] | 100.0 (83.3–100.0) | -5.6 [-16.4, 5.3] | 1 / 0 |
| antithesis | full | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | — | 0 / 0 |
| antithesis | trim | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| antithesis | minus | 12/18 | 66.7 [25.3, 108.0] | 66.7 (66.7–66.7) | -33.3 [-74.7, 8.0] | 6 / 0 |
| antithesis | none | 3/18 | 16.7 [-16.0, 49.3] | 16.7 (16.7–16.7) | -83.3 [-116.0, -50.7] | 15 / 0 |
| antithesis-research | full | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | — | 0 / 0 |
| antithesis-research | trim | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| antithesis-research | minus | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| antithesis-research | none | 8/18 | 44.4 [4.3, 84.6] | 50.0 (33.3–50.0) | -55.6 [-95.7, -15.4] | 10 / 0 |
| fuzzing-with-bombadil | full | 16/18 | 88.9 [67.1, 110.7] | 83.3 (83.3–100.0) | — | 0 / 0 |
| fuzzing-with-bombadil | trim | 15/18 | 83.3 [50.7, 116.0] | 83.3 (83.3–83.3) | -5.6 [-16.4, 5.3] | 1 / 0 |
| fuzzing-with-bombadil | minus | 15/18 | 83.3 [50.7, 116.0] | 83.3 (83.3–83.3) | -5.6 [-16.4, 5.3] | 1 / 0 |
| fuzzing-with-bombadil | none | 3/18 | 16.7 [-16.0, 49.3] | 16.7 (16.7–16.7) | -72.2 [-107.7, -36.8] | 13 / 0 |
| investigating-bombadil-failures | full | 15/18 | 83.3 [50.7, 116.0] | 83.3 (83.3–83.3) | — | 0 / 0 |
| investigating-bombadil-failures | trim | 15/18 | 83.3 [50.7, 116.0] | 83.3 (83.3–83.3) | 0.0 [0.0, 0.0] | 0 / 0 |
| investigating-bombadil-failures | minus | 9/18 | 50.0 [6.2, 93.8] | 50.0 (50.0–50.0) | -33.3 [-74.7, 8.0] | 6 / 0 |
| investigating-bombadil-failures | none | 3/18 | 16.7 [-16.0, 49.3] | 16.7 (16.7–16.7) | -66.7 [-108.0, -25.3] | 12 / 0 |
| writing-bombadil-specifications | full | 15/18 | 83.3 [50.7, 116.0] | 83.3 (83.3–83.3) | — | 0 / 0 |
| writing-bombadil-specifications | trim | 15/18 | 83.3 [50.7, 116.0] | 83.3 (83.3–83.3) | 0.0 [0.0, 0.0] | 0 / 0 |
| writing-bombadil-specifications | minus | 9/18 | 50.0 [6.2, 93.8] | 50.0 (50.0–50.0) | -33.3 [-74.7, 8.0] | 6 / 0 |
| writing-bombadil-specifications | none | 3/18 | 16.7 [-16.0, 49.3] | 16.7 (16.7–16.7) | -66.7 [-108.0, -25.3] | 12 / 0 |

followup-pilot.jsonl: 36/36 assigned passed.

followup-trials.jsonl: 354/432 assigned passed.

| Skill | Arm | Pass/assigned | % [95% CI] | Trial % median (range) | Paired Δ pp vs full [95% CI] | Lost / gained |
|---|---|---:|---:|---:|---:|---:|
| correct | full | 12/12 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | — | 0 / 0 |
| correct | trim | 12/12 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| correct | minus | 12/12 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| correct | none | 6/12 | 50.0 [-6.6, 106.6] | 50.0 (50.0–50.0) | -50.0 [-106.6, 6.6] | 6 / 0 |
| no-comments | full | 12/12 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | — | 0 / 0 |
| no-comments | trim | 12/12 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| no-comments | minus | 9/12 | 75.0 [26.0, 124.0] | 75.0 (75.0–75.0) | -25.0 [-74.0, 24.0] | 3 / 0 |
| no-comments | none | 6/12 | 50.0 [-6.6, 106.6] | 50.0 (50.0–50.0) | -50.0 [-106.6, 6.6] | 6 / 0 |
| no-prose | full | 12/12 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | — | 0 / 0 |
| no-prose | trim | 12/12 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| no-prose | minus | 11/12 | 91.7 [75.3, 108.0] | 100.0 (75.0–100.0) | -8.3 [-24.7, 8.0] | 1 / 0 |
| no-prose | none | 6/12 | 50.0 [-6.6, 106.6] | 50.0 (50.0–50.0) | -50.0 [-106.6, 6.6] | 6 / 0 |
| coordinator | full | 12/12 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | — | 0 / 0 |
| coordinator | trim | 12/12 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| coordinator | minus | 12/12 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| coordinator | none | 6/12 | 50.0 [-6.6, 106.6] | 50.0 (50.0–50.0) | -50.0 [-106.6, 6.6] | 6 / 0 |
| evidence | full | 12/12 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | — | 0 / 0 |
| evidence | trim | 12/12 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| evidence | minus | 9/12 | 75.0 [26.0, 124.0] | 75.0 (75.0–75.0) | -25.0 [-74.0, 24.0] | 3 / 0 |
| evidence | none | 7/12 | 58.3 [9.3, 107.3] | 50.0 (50.0–75.0) | -41.7 [-90.7, 7.3] | 5 / 0 |
| hegel | full | 12/12 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | — | 0 / 0 |
| hegel | trim | 9/12 | 75.0 [26.0, 124.0] | 75.0 (75.0–75.0) | -25.0 [-74.0, 24.0] | 3 / 0 |
| hegel | minus | 11/12 | 91.7 [75.3, 108.0] | 100.0 (75.0–100.0) | -8.3 [-24.7, 8.0] | 1 / 0 |
| hegel | none | 2/12 | 16.7 [-16.0, 49.3] | 25.0 (0.0–25.0) | -83.3 [-116.0, -50.7] | 10 / 0 |
| hegel-review | full | 12/12 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | — | 0 / 0 |
| hegel-review | trim | 12/12 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| hegel-review | minus | 12/12 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| hegel-review | none | 11/12 | 91.7 [75.3, 108.0] | 100.0 (75.0–100.0) | -8.3 [-24.7, 8.0] | 1 / 0 |
| antithesis | full | 12/12 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | — | 0 / 0 |
| antithesis | trim | 9/12 | 75.0 [26.0, 124.0] | 75.0 (75.0–75.0) | -25.0 [-74.0, 24.0] | 3 / 0 |
| antithesis | minus | 12/12 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| antithesis | none | 0/12 | 0.0 [0.0, 0.0] | 0.0 (0.0–0.0) | -100.0 [-100.0, -100.0] | 12 / 0 |
| antithesis-research | full | 12/12 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | — | 0 / 0 |
| antithesis-research | trim | 12/12 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| antithesis-research | minus | 12/12 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| antithesis-research | none | 0/12 | 0.0 [0.0, 0.0] | 0.0 (0.0–0.0) | -100.0 [-100.0, -100.0] | 12 / 0 |

review-pilot.jsonl: 6/6 assigned passed.

review-trials.jsonl: 72/72 assigned passed.

| Skill | Arm | Pass/assigned | % [95% CI] | Trial % median (range) | Paired Δ pp vs full [95% CI] | Lost / gained |
|---|---|---:|---:|---:|---:|---:|
| hegel-review | full | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | — | 0 / 0 |
| hegel-review | trim | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| hegel-review | minus | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
| hegel-review | none | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |

manifest-pilot.jsonl: 6/6 assigned passed.

manifest-trials.jsonl: 75/90 assigned passed.

| Skill | Arm | Pass/assigned | % [95% CI] | Trial % median (range) | Paired Δ pp vs full [95% CI] | Lost / gained |
|---|---|---:|---:|---:|---:|---:|
| antithesis-research | full | 18/18 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | — | 0 / 0 |
| antithesis-research | trim | 15/18 | 83.3 [50.7, 116.0] | 83.3 (83.3–83.3) | -16.7 [-49.3, 16.0] | 3 / 0 |
| antithesis-research | without-output | 15/18 | 83.3 [50.7, 116.0] | 83.3 (83.3–83.3) | -16.7 [-49.3, 16.0] | 3 / 0 |
| antithesis-research | both | 12/18 | 66.7 [25.3, 108.0] | 66.7 (66.7–66.7) | -33.3 [-74.7, 8.0] | 6 / 0 |
| antithesis-research | retargeted | 15/18 | 83.3 [50.7, 116.0] | 83.3 (83.3–83.3) | -16.7 [-49.3, 16.0] | 3 / 0 |

manifest-confirm.jsonl: 96/96 assigned passed.

| Skill | Arm | Pass/assigned | % [95% CI] | Trial % median (range) | Paired Δ pp vs full [95% CI] | Lost / gained |
|---|---|---:|---:|---:|---:|---:|
| antithesis-research | full | 48/48 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | — | 0 / 0 |
| antithesis-research | narrow | 48/48 | 100.0 [100.0, 100.0] | 100.0 (100.0–100.0) | 0.0 [0.0, 0.0] | 0 / 0 |
