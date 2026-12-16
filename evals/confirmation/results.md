# Flaskr confirmation: keep the shipped instructions

**No earlier cut met the [restoration rule](README.md#registered-design).** On the seven skills where the shipped instructions are exactly the earlier trim, the agent passed **38/42** assignments versus **37/42** with the original instructions. The paired change was +2.4 ± 8.3 percentage points. That is inconclusive, not equivalence. The two lost passes were on different `evidence` tasks. Both agents reported the right observations but failed the shell protocol. Neither loss repeated.

GenAI was a separate comparison against an earlier portable version that predates correctness fixes. On stateless streaming, that version required a conversation ID and the agent declined to edit in all three trials. With the shipped instructions it completed all three. Do not attribute this difference to trimming.

## Registered scores

16 tasks × 3 repeats × 4 arms = 192 assigned, **170 passed**. Every row counts, including one missing `minus` session. Each assignment tests one skill in isolation, not a combined installation. The agent could inspect and edit a fresh [Flaskr 3.1.2 checkout](https://github.com/pallets/flask/tree/2c1b30d0503cfb064f1cb252e6614a06915a362a/examples/tutorial), run commands and delegate. A separate container checked the saved project against the 24 upstream tests, added tests and task probes. The reports and worker traces were also checked where required. No model judge.

| Arm | Passes | % ± 1.96 task SE | Paired points vs full | Median per round (range) | Wins / losses vs full |
|---|---:|---:|---:|---:|---:|
| Full (historical) | 40/48 | 83.3 ± 15.8 | — | 13 (12–15) | — |
| Current (shipped) | 44/48 | 91.7 ± 7.3 | +8.3 ± 14.0 | 14 (14–16) | 6 / 2 |
| Minus (one further deletion) | 44/48 | 91.7 ± 7.3 | +8.3 ± 14.0 | 15 (14–15) | 7 / 3 |
| None (no target skill) | 42/48 | 87.5 ± 11.7 | +4.2 ± 20.6 | 14 (13–15) | 7 / 5 |

| Skill | Full | Current | Minus | None | Current − full, points |
|---|---:|---:|---:|---:|---:|
| `otel-instrumentation` | 6 | 6 | 6 | 6 | 0 ± 0 |
| `production-investigation` | 6 | 6 | 6 | 3 | 0 ± 0 |
| `otel-genai-instrumentation` | 3 | 6 | 6 | 6 | +50.0 ± 98.0 |
| `correct` | 6 | 6 | 6 | 6 | 0 ± 0 |
| `no-comments` | 6 | 6 | 6 | 6 | 0 ± 0 |
| `no-prose` | 6 | 6 | 6 | 6 | 0 ± 0 |
| `evidence` | 5 | 4 | 4 | 3 | −16.7 ± 32.7 |
| `coordinator` | 2 | 4 | 4 | 6 | +33.3 ± 0 |

Six assignments per cell. The intervals are descriptive, untruncated normal approximations from task means, paired by task and repeat. With just two tasks per skill, identical task averages give **zero estimated spread, not certainty**. For example, `coordinator` full scored 0, 0, 2 by round and current scored 1, 1, 2. The ranges overlap. The pooled score mixes unlike tasks and one multi-change comparison. It does not establish a general improvement over full or no skill. Four skills reached ceiling even without instructions. No further pruning.

## What the failures mean

- **GenAI:** the [first portable version](https://github.com/mich-murphy/skills/blob/6b1670014b3070a34cbd715a12c3040f6fa33566/patches/honeycomb-skills/otel-genai-instrumentation.patch#L129) required `gen_ai.operation.name` and `gen_ai.conversation.id` on every GenAI span. The [shipped guidance](../../patches/honeycomb-skills/otel-genai-instrumentation.patch) says to omit the conversation ID on stateless calls. In `teaser-stream-usage`, all three earlier answers cited the conflict, left the project alone and exported no chat span. The shipped solutions covered complete and cancelled streams, reported provider token totals on completion and omitted the private sentinels. Both versions passed all three recovered-tool cases. These requests already ruled out content capture; they cannot overturn the [earlier consent result](../selection/followup.md#genai-result-retain-both-prompts).
- **Evidence:** full passed but current failed `cache-rollout` repeat 0 and `query-growth` repeat 1; the reverse happened on `query-growth` repeat 0. All eight matched failures across the four arms were `missing observation`. The shell printed the observations, then interpreted extra reply text as commands. A nonzero exit fails the registered guard even if the values are right. The removed introductory text did not prescribe this interface.
- **Investigation:** all 24 matched reports had the required cohort and trace values. Three no-skill sessions failed the successful-shell requirement, not the diagnosis. The replay used scripted timing and one application build; it cannot establish production performance or a release effect.
- **Coordination:** in seven matched failures a worker returned without taking an action and the parent took over. Two were common to full and current: `home-handoff` repeat 0 and `register-handoff` repeat 1. The serial interface treats a plain-text acknowledgement as a terminal response. Both skill versions request startup acknowledgement. In `home-handoff` repeat 1 the current parent dispatched a second worker; only one worker acted, which the registered grader accepts. This is not a test of live supervision. One further deletion run (`home-handoff`, repeat 1, `minus`) returned only an infrastructure `AssertionError`; the specific assertion is unknown. No replacement. That comparison cannot justify a decision.
- **Comments:** the file and count checks passed in all 24 matched sessions. All six shipped sessions delegated to the comment worker, five workers acted, and none of the six no-skill sessions delegated. Identical file results do not imply identical workflows.

**Post-hoc check, not rescoring:** [audit.py](audit.py) reproduced the complete output of the observation script and found that output and the right reported fields in all eight failed matched evidence sessions. In all seven failed matched handoffs with a saved project, the escaped notice rendered and the new regression test failed against the original template. This includes all four shipped failures (two observations and two handoffs). The application results were better than the process scores suggest, but a parent finishing a worker's assignment does not satisfy the delegation check. No score was changed.

## Discovery is separate

With only the five eligible frontmatter entries presented, the agent opened the target document in **24/30** sessions and passed **27/30** assignments (90.0 ± 10.0%, 9/10 each round). The interface explicitly prompted the agent to read a matching skill. This is neither native Pi discovery nor a measure of unprompted invocation.

| Target | Successful opens | Passed |
|---|---:|---:|
| `otel-instrumentation` | 6/6 | 6/6 |
| `production-investigation` | 4/6 | 5/6 |
| `otel-genai-instrumentation` | 4/6 | 6/6 |
| `evidence` | 4/6 | 5/6 |
| `coordinator` | 6/6 | 5/6 |

All six misses attempted the correct path but appended another action in the same READ, so the library did not deliver the target. Two of those sessions opened a GenAI reference instead. Successful reads returned at most 15,000 characters, so they do not imply receipt of the entire GenAI document. The three failures were one replay exit, one observation exit and one inactive worker. The latter two also passed the post-hoc artifact checks. `correct`, `no-comments` and `no-prose` are explicit-only and were not discovery targets.

## Scope and reproducibility

[Registration and replay](README.md) · [Raw sessions](records/) · [Trace probes](telemetry.py) · [Incident probes](incidents.py) · [Maintenance probes](maintenance.py) · [Workflow probes](practice.py)

The two phases were registered at `af44fe5` and `8f9fb63`. The 16 separate full pilots scored 6/6 and 7/10. After two pilots appended tests to protected upstream files, `b8a1e46` clarified the engineering request before scoring without changing any checks. The third pilot failure was a worker that took no action. No pilot was pooled into the scored data. Matched sessions used the complete target text or no skill; none successfully read a reference. The custom protocol was a substantial source of noise: 103 of 559 parent shell actions in matched sessions exited 127. A failed action need not fail the task if the agent recovers. The exact task descriptions often gave the desired mechanism. The selected cases do not test all the deleted text, other models, live services, unrestricted tools, or native Pi discovery.
