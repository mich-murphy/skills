# Evals

Read these before you design an eval. The rules below come from them.

- Hamel Husain: [LLM evals FAQ](https://hamel.dev/blog/posts/evals-faq/) and [LLM-as-a-judge guide](https://hamel.dev/blog/posts/llm-judge/)
- Anthropic: [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents), [A statistical approach to model evaluations](https://www.anthropic.com/research/statistical-approach-to-model-evals), and [Infrastructure noise](https://www.anthropic.com/engineering/infrastructure-noise)
- OpenAI: [Evaluation best practices](https://platform.openai.com/docs/guides/evaluation-best-practices) and [Separating signal from noise in coding evaluations](https://openai.com/index/separating-signal-from-noise-coding-evaluations/)

## Before any run

- Start with error analysis. Read at least 30 real outputs or transcripts yourself and name the failure modes before you write a grader.
- Use tasks that look like the user's real work. Validate every task: a reference solution passes it, and hidden checks test only what the prompt states or a user could infer. A task that no arm ever passes is most often broken.
- Preregister the variants, tasks, graders, trials per cell, exclusion rule, and decision rule, including any accepted-loss margin. Freeze them before the first run.
- Pair each variant with an unmodified control arm on the same task and model cells, and change one variable. For a change with several parts, ablate one part at a time so dead parts don't ride along. In an ablation the text carries the burden of proof: drop what shows no measured benefit.
- Pilot the control once to rule out ceiling and floor effects.
- Never call Exa or Parallel in an eval.

## Blinding and isolation

- Candidate prompts read like an organic user request. Names, paths, and prompts that candidates see never say eval, test, judge, rubric, score, or benchmark, and never hint that other candidates exist.
- Keep graders and rubrics away from candidates.
- Start every trial from a clean environment. Candidates can't read git history, sibling runs, other repositories, or anything outside their sandbox. Check this in the transcripts.
- Run every arm in the same harness, with the same resources, time limits, and tools. To compare models, change only the model.
- Record infrastructure errors, such as network drops and timeouts, separately. Exclude them only under the preregistered rule.

## Grading

- Grade outcomes with deterministic code checks first. Use a model judge only for what code can't check.
- Grade each criterion pass or fail, not on a scale, with a separate judge call for each criterion.
- The judge comes from a different vendor than the subject and sees outputs by a neutral label only. Validate it against human labels and report its agreement as true positive and true negative rates. The user's past decisions and outcomes count as labels.
- For pairwise judging, swap the order across two passes and count flips as ties. Check whether winners are just longer.

## Trials and statistics

- Run at least 3 trials per cell, and more when the spread could flip the verdict.
- Report each arm's pass rate with a 95% confidence interval, the mean plus or minus 1.96 standard errors. Cluster standard errors by task, and use paired differences when arms share tasks.
- A gap inside the interval or inside the accepted-loss margin is inconclusive. Say so.

## After the run

- Confirm from transcripts, not self-report, that treatment arms read the variant and control arms didn't. Report totals over every assigned run before any filtered slice.
- Read every output yourself and compare it with the judge's verdict. Disagreement means a biased judge or an ambiguous rubric.
- Report the variants, tasks, graders, runs per arm, pass rates and intervals, exclusions with reasons, judge agreement, and blinded pairs when prose quality matters.
