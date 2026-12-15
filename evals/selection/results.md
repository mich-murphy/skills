# No addition cleared the default-inclusion rule

Keep `otel-instrumentation` and `production-investigation` as the default tracing skills. Provide `.#genai` separately for the stated need (“genai instrumentation (this is something i need)”). No automatic installation. Do not ship migration, fundamentals or SLO on this evidence. This is **not** a finding of equivalence or a measurement of automatic skill selection.

## Original comparison

[Registration and replay](README.md). GPT-6.2-sol low, Pi 1.10.0. 144 single-function and 36 workflow assignments, three repeats per arm per task. The table includes every assignment, counting two missing migration controls as failures. Values are passes and percentages ± 1.96 task-clustered standard errors; differences are paired percentage points. Raw normal intervals can extend beyond 0–100%. Zero empirical spread at ceiling does not mean zero uncertainty. No meaningful interval for a single task.

| Change to pair | Pair | Pair + candidate | Difference |
|---|---:|---:|---:|
| GenAI, six functions | 15/18 · 83.3 ± 22.3 | 18/18 · 100 ± 0 | +16.7 ± 22.3 |
| Migration, six functions | 17/18 · 94.4 ± 10.9 | 18/18 · 100 ± 0 | +5.6 ± 10.9 |
| Fundamentals, six functions | 18/18 · 100 ± 0 | 18/18 · 100 ± 0 | 0 ± 0 |
| SLO, six functions | 18/18 · 100 ± 0 | 18/18 · 100 ± 0 | 0 ± 0 |
| GenAI, three workflows | 8/9 · 88.9 ± 21.8 | 7/9 · 77.8 ± 43.6 | −11.1 ± 57.6 |
| Migration, queue workflow | 2/3 · 66.7 | 3/3 · 100 | +33.3 |
| Fundamentals, shipping workflow | 3/3 · 100 | 3/3 · 100 | 0 |
| SLO, checkout workflow | 3/3 · 100 | 3/3 · 100 | 0 |

- **GenAI:** one control used `execute_agent` instead of `invoke_agent`. Two others read a legitimate `answer.id` absent from our mock. Restoring SDK fields (`--sdk-fields`) gives 17/18 vs 18/18, +5.6 ± 10.9 points. The workflow control used the default internal kind for remote chat. One addition assumed `session.conversation_id` on a string. Another added a Runner span; our exact-tree check rejected that extra span, not necessarily a production bug. Do not use these small differences to claim a benefit or harm.
- **Migration:** both apparent gains are infrastructure only: one unverified transcript for `ListRecommendations` and one Pi timeout for `fulfill`, both controls in repeat 3. Every verified migration submission passed. No adoption or inference from unequal completion.
- **Fundamentals and SLO:** ceiling throughout. The explicit requirements may have supplied much of the missing guidance. This does not evaluate planning, designing a service-level objective from scratch, or full repository migrations.

## GenAI lifecycle follow-up

A separate 36 assignments compared the portable GenAI variant to the correction in `803af95`, not to the pair alone. The original passed 13/18 (72.2 ± 35.5%), revised 17/18 (94.4 ± 10.9%), difference +22.2 ± 40.2 points. The original flushed unnecessarily in two chat and three streaming requests; the revision did not. Both drained the suspending worker on all three repetitions. One revised embedding submission accessed [standard response fields](https://github.com/openai/openai-python/blob/v2.15.0/src/openai/types/create_embedding_response.py) missing from the mock. Post-hoc `--sdk-fields` replay: 13/18 vs 18/18, +27.8 ± 35.5 points. Retain the correction for [SDK conformance](https://github.com/open-telemetry/opentelemetry-specification/blob/v1.55.0/specification/trace/sdk.md#forceflush-1), not as a statistically established win. No latency was measured.

## Accounting and limits

- 216 scored assignments, 214 verified responses. Separate control pilots: 24/24, 6/6 and 5/6. 30 exploratory replies. No model judge. The Docker runner timed out once during replay; the same archived outputs were replayed without recollection.
- `interrupted/` preserves the 129 trial and four workflow-pilot replies written before two earlier collections aborted on unexpected transcript structure. Those prefixes scored 125/129 and 4/4 with the original checker (all four misses were missing chat fixture fields). Neither prefix was spliced into the fresh runs. Later unverified replies are recorded as infrastructure failures, never accepted as code. The provider retry cause is unknown.
- The tasks exercise real SDK spans on isolated functions and workflows with simulated services, not full deployments, reference guide discovery, agent-led debugging or real user traffic. Narrow tests can reject defensible designs or miss errors. No performance estimate or cross-model generalization follows.

## Packaging checks

In a disposable checkout a new patch on previously untouched `hegel-skill` changed the packaged frontmatter. Changing a context line failed the hunk; reversing the edit failed as previously applied; a misspelled input directory failed evaluation. The pre-existing default payloads compared byte-for-byte equal (excluded skill not inspected). The separate GenAI package contains its MIT license, instructions and seven guides. Pi 1.10.0 expanded the explicit skill command and read the installed file on a natural-language instrumentation request with the pair available. These are smoke checks, not selection trials.
