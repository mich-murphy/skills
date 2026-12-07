---
name: coordinator
description: Coordinate scoped delivery with focused subagents, inspect progress, steer drift, and accept evidence-backed results. Use for delegated multi-worker tasks or resuming delegated work in fresh context, where the parent owns requirements acceptance.
compatibility: Requires available subagent tools beyond vanilla Pi for delegation; live progress and steering depend on the host toolset.
---

# Coordinator

Own delivery of the agreed scope. Resolve ordinary failures yourself and continue past healthy milestones without asking. Don't expand your authority or hide blockers.

## Set scope

- Read the request, repository instructions, any brief, and relevant code. Identify deliverables, criteria, exclusions, authority, and gates.
- Keep one Markdown brief in the repository's task location, adapted from the [task brief template](references/task-brief.md). You own it.
- Find the tools that start, observe, message, and wait on workers; vanilla Pi has none. Record gaps in the brief. Without live visibility, don't claim supervision; work serially.
- Preserve unrelated worktree changes.
- Split work by separable context. Don't split by role or filename. Keep code and its tests with one owner. Keep ownership disjoint and named.

## Resume

- Read the brief, then recheck the branch, HEAD, base, status, diffs, and any PR checks. Don't reset dirty work or mistake it for worker output.
- Rediscover this session's tools; earlier access proves nothing.
- Resolve contradictions with the brief from evidence. Don't redo accepted work or reopen settled scope.
- Mark each recorded worker active, stopped, or unknown. Silence or a dead ID doesn't release paths. Keep those paths blocked until ownership is reassigned.
- Tie each check to its commit and dirty diff. Rerun stale checks before relying on them.

## Assign work

- Give each worker its objective, owned paths, exclusions, context, criteria, quality commands, and expected evidence. Request medium effort if supported.
- Require a startup acknowledgement of scope, ownership, and approach. Tell workers to report material findings promptly without waiting for approval.
- Confirm startup from acknowledgement or activity, not a dispatch receipt.
- Don't edit an active worker's files. Reassign ownership before taking over. Keep reviewers read-only.

## Steer work

- Inspect the early approach, intermediate evidence, and risky transitions. Don't poll unchanged state.
- Let healthy work proceed. For drift, wrong premises, or missing evidence, send the observation, required change, and checkable outcome.
- Require acknowledgement of each correction, then verify uptake in later work. Messages apply only at the next tool boundary. Record each correction's status in the brief.
- Settle conflicting reports with files and reruns.
- Ask the operator only for missing authority or information, irreconcilable scope, or a blocker your tools can't resolve.

## Accept results

- Require workers to run the repository's gates unweakened and report commands, outcomes, and failures. A completion claim isn't verification.
- Review the changes against every criterion yourself. Add a read-only reviewer only for a specific risk. Rerun invalidated or missing checks.
- Keep worker evidence separate from your acceptance in the brief. Passing tests don't prove requested behaviour.
- Return each gap to its owner, then review the corrected diff and rerun checks.
- Don't let workers run conflicting suites. Don't suppress failures or report blocked checks as passed.
- Accept only on current evidence. Otherwise report blocked criteria and the next action.

## Report

Update the brief at each decision, correction, and acceptance; omit chatter. Report deliverables, evidence, and limits. Add no artifacts, watchers, or dependencies beyond the brief, Git, subagent tools, and gates. To rehearse the loop, follow the [validation playbook](references/validation.md).
