# Which instructions earn their place?

For the later application-level check of eight skills, see the [Flaskr confirmation results](confirmation/results.md).

[Results and decisions](results.md) · Registration for `caa7657`. The request is to ablate “as much as is justified for each of the skills” while tracking upstream. This screen asks which parts of a **loaded** skill change the model's next decision. It cannot measure invocation, reference reading, actual delegation, code quality, live campaigns, or success over a whole session. No agent receives tools, a working checkout, sibling runs, grades or an arm name. No external workloads. No model judge.

## Before running

History (`git log --all --grep=eval`) contains retired suites, not a matched baseline for these twelve skills. In 36 fresh short no-skill replies (`discovery.jsonl`, three per skill in cases order), GPT-6.2-sol often knew general principles like avoiding a noisy speedup claim. It missed worker ownership after restart, the independent Hegel pass, where resource caps belong, the comment review workflow, Antithesis preflight and scratchbook paths, and version-matched Bombadil commands. These exploratory responses are not trials. Cases target those gaps plus safeguards a cut might lose. The oracle is the **current packaged procedure**, not necessarily the only reasonable engineering practice. See [method references](../skills/evidence/references/evals.md).

## Frozen comparison

- Use the pinned Nix output, Pi 1.10.0, hosted `openai/gpt-6.2-sol`, low thinking, fresh empty directory and process per request. One unscored full pilot per task, then three matched trials per case and arm. Six cases per skill sample distinct decisions, not a random population. Three covers each menu position once. Four concurrent requests as in discovery; 90 s timeout is a guard, not a measured performance standard. Reverse submission order on alternate pairs. No timing claims.
- `run.py` defines inclusive line deletions or unique substrings: full, one proposed trim, one independent block removed (minus), and no skill (none). Always compare to full. Minus tests sensitivity, not a proposal to ship broken numbering or remove a safeguard. No combining unmeasured changes. Full and deletions include frontmatter. Check the actual system and user messages, model and absence of tool calls in every terminal transcript before retaining the raw reply. This verifies delivery, not attention. Retain only final answers and plan digest, not private reasoning.
- Each line in `cases.txt` is a task followed by the reference and optionally two distractors. Shuffle then rotate choices identically for all arms. Require the exact menu letter or literal requested command, path, identifier or number after trimming whitespace and surrounding backticks. Review mismatches for alternate valid answers. Validate reference and negative controls before launch. No semantic judge. Do not drop malformed replies. Record process/provider errors and timeouts separately; no replacement trials. Count missing replies as failures in assigned totals and block pruning on any incomplete cell or transcript mismatch.
- Report pass rates, median and range of the three trial rates, and 95% intervals (mean ± 1.96 sample SE across the six task means). Use paired task differences, not 18 independent observations. Report untruncated intervals; all-identical observations give zero estimated spread, **not** zero uncertainty. For a measured directional effect require paired interval excluding zero and nonoverlapping trial ranges. These are exploratory comparisons, not family-wise guarantees. No accepted loss. A tie is inconclusive, not proof of equivalence.
- Prune only redundant text with its operational meaning still present, no individual full pass lost in trim, and a sensitivity check (full beats minus or none on at least two distinct cases by majority). Ceiling in the full pilot is fine for regression probes; if all arms saturate, don't prune. Do not remove bare headings alone, unique constraints, or instructions on the basis of an insensitive comparison. Use targeted follow-ups for larger or uncertain cuts, registering them separately. A narrow tie can support removing a literal duplication under this policy but cannot establish that all remaining prose is necessary.

## Follow-up registration

After the 69/72 pilot (three otherwise correct shell commands wrapped in language-tagged fences) and a partial read of the main run, many menu responses were at ceiling even without instructions. Keep the exact original grading, including those failures. Before running new cases, add `followup.txt` for the nine non-Bombadil skills. The three stubs already have direct executable-command probes and no proposed operational cuts. Use four additional tasks per skill, e.g. supplying a missing path or a set of required actions without ready-made combinations. The answer after `|` is hidden. Letter sets have fixed positions, not randomized; exact paths and numbers have no menu. Same four arms, one full pilot per case then three trials, same controls, grader, intervals and exclusion policy. Report separately; this extension is exploratory, not held-out validation. A candidate must lose **no** full pass on either set. Apply the two-distinct-case sensitivity check within at least one set, not by pooling. Check the Rust crate name in particular: the introductory paragraph may carry unique information. No automatic pruning by a pass-rate tie.

## Scratchbook registration

The longest skill has three overlapping inventories. Before running `manifest.py`, register a second, independent removal of the Output section (lines 142–156) and its combination with the Purpose trim. Check both the isolated and conditional effects. Six manifest requests derived from the pinned `antithesis-research/references/scratchbook-setup.md` file list and provenance schema, no choices, same pilot, three trials, literal grading and isolation. Use one line of sorted entries to expose omissions or additions. Keep the original Output section if dropping it loses any full or trim pass, including metadata, or if it carries a unique obligation. A lost full pass also vetoes the Purpose trim. Report even pure formatting misses. Do not count this study toward the original sensitivity criterion.

Before the manifest pilot, source inspection found that the self-review fallback at line 159 points to the Purpose list. The pure trim would leave a stale reference. Add a fifth arm (`retargeted`), changing only that reference in trim to point at Output. Only this exact variant is eligible to ship, subject to the same zero-loss rule vs full and trim. An inventory-only interaction does not justify deleting the Output section's unique provenance rules.

## Property review registration

The first Hegel review cases were largely at ceiling. Before running the code probes in `review.txt`, register six small property suites for actual finding selection rather than choosing a proposed fix. Same Hegel review arms, one full pilot per case, three trials, exact letter-set grading, no exclusions or pooling. These are snippets, not compiled suites. Keep the earlier decision rule: this additional screen can veto, not rescue, a trim.

## Narrow inventory registration

The first manifest experiment lost three full passes on the top-level file list after deleting Purpose and three on provenance after deleting Output. Before running another comparison, keep Purpose and all Output rules but replace the repeated file list with just the two additional paths, adjusting its local cross-reference (`manifest.py:narrow`). Use the same 16 already-piloted Antithesis Research cases (six manifest, six main, four follow-up), fresh full control and three matched repeats per case. Same settings, literal grader and zero-loss rule. Require no lost full pass and all 48 narrow passes; stop here even if this misses. This is a regression check on seen cases, not a new independent estimate.

## Replay

From the repo root, in a checkout containing `caa7657` and with Pi configured for hosted OpenAI:

```sh
tmp=$(mktemp -d)
git archive caa7657 | tar -x -C "$tmp"
base=$(nix build --no-link --print-out-paths --no-write-lock-file "path:$tmp#default")
python3 evals/run.py "$base" "$tmp/pilot.jsonl" --pilot
python3 evals/run.py "$base" "$tmp/trials.jsonl"
python3 evals/run.py "$base" "$tmp/followup-pilot.jsonl" --suite followup --pilot
python3 evals/run.py "$base" "$tmp/followup-trials.jsonl" --suite followup
python3 evals/run.py "$base" "$tmp/review-pilot.jsonl" --suite review --pilot
python3 evals/run.py "$base" "$tmp/review-trials.jsonl" --suite review
python3 -B evals/manifest.py "$base" pilot "$tmp/manifest-pilot.jsonl"
python3 -B evals/manifest.py "$base" trials "$tmp/manifest-trials.jsonl"
python3 -B evals/manifest.py "$base" confirm "$tmp/manifest-confirm.jsonl"
python3 -B evals/report.py "$base"
python3 -B evals/manifest.py "$base"
```

`report.py` verifies and scores the archived replies next to it. To score new runs, copy the Python files and both case files into the results directory and run that copy of `report.py`. The plan fingerprint covers all prompts, expected answers, assignments and exact skill text. Don't substitute the post-trim output for the baseline.
