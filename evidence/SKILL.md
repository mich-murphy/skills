---
name: evidence
description: "Hold the evidence behind every claim of finished work, measurement, experiment, benchmark, or eval to an empirical standard, so the user can trust what you report. Use before you report a result or recommendation, and before you design an experiment, simulation, prototype, benchmark, or eval."
---

# Evidence

The user decides from what you show. Show what happened on the real thing, with nothing rounded up. A claim you can't back is a guess, so label it as one.

## Back every claim

- Check the real artifact: run the feature, read the actual value, inspect the diff, look at the target host. These prove nothing alone: an exit code, green CI, a merge, a deploy, a log line, a passing health check, a file that exists, the name of a dry-run mode, a subagent's summary, and your memory of the docs.
- Exercise the path a user takes, not internal setters or test-only endpoints. Capture the action, the resulting state, and its side effects. Mock only where a production boundary already isolates the external system.
- Show the command and its raw output, trimmed but never reworded, or the path to the artifact. When your summary and the raw output disagree, the raw output wins.
- Label each claim measured, inferred, or unverified. An inferred or unverified claim can't carry a recommendation or a "done".
- Done means the goal the user stated works end to end on the real target. Merged, deployed, or passing on a stand-in is a step, not done.
- A stand-in, such as a container, CI runner, dev copy, or mock, proves only what it shares with the target. List what it skipped as unverified.
- Report every failure, skipped check, exclusion, and rerun. A flaky failure is a finding, and one green rerun doesn't explain it.
- Never make a check pass by weakening it: loosening an assertion, narrowing inputs, adding a tolerance or retry, or skipping a case. Find the root cause, or report it open.
- When a check fails, suspect the observation before the system.
- Derive every number you choose, such as a limit, timeout, or size, from a measurement. If you can't, say it's a guess.

## Design the experiment before you run it

This covers experiments, prototypes, simulations, load tests, and benchmarks. Write these down before the first run, and show them in the report:

1. **Question:** the user's question in their words. Check that the experiment answers it, not an adjacent one.
2. **Decision:** what the result decides, and which result would change that decision.
3. **Baseline:** the current system, measured the same way. Look in history and existing data first; past incidents, CI runs, and logs often answer the question without a new build. Check whether a failure already happens on the base.
4. **One variable:** change only what's under test. Hold the harness, machine, resources, data, versions, and settings equal, and tune every side the way production runs it.
5. **Outcome metric:** measure what the user cares about, not a convenient proxy.
6. **Pass rule:** the threshold, number of runs, and exclusion rule. If you change any of them after seeing data, say so and rerun.
7. **Isolation:** start from a clean state in a disposable environment. Never use live systems, leftovers from earlier runs, or state another run can touch.

Then:

- Repeat each side, alternating A and B. Report the median and range. A gap inside the run-to-run spread is no measurable difference.
- Explain the number. Name what limits it, from a profile or counters taken during a run. Rule out what else it could be measuring: errors, cached or skipped work, code that never ran, a saturated load generator, an untuned side. Check it against physical limits such as bandwidth and core count. Confirm the work happened inside the timed region.
- Lead with the verdict: better, worse, no measurable difference, or inconclusive. Give the number with its unit, run count, range, and limiter. Call it inconclusive when you can't name the limiter or a side ran untuned.

## Evals

For an eval of prompts, skills, agent instructions, models, or agent configurations, also follow [references/evals.md](references/evals.md).

## Report

- Lead with the verdict, then the evidence for each claim.
- Name what you didn't check, and why.
- State results at the certainty they have. Drop words such as robust, significant, or comprehensive unless a number backs them.
- A recommendation built on unverified claims is a hypothesis. Say so, and propose the test that would settle it.
