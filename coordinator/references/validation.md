# Validate the coordinator

Rehearse the delivery loop with real subagent tools, Git, and disposable fixtures. These scenarios are staged, so record what happened and never invent a pass.

## Prepare

1. Record `git status --short` and preserve existing changes. Record which start, status, message, and wait tools exist.
2. Create a scratch directory with `mktemp -d` and record its path. Don't change repository gates or install dependencies.
3. Pick a check, such as `markdownlint` or `node --test`. Prove it passes clean input and fails invalid input.
4. Write fixture requirements, owners, and acceptance criteria in the brief. Label injected faults.

## Run the scenarios

- **Healthy worker:** inspect its progress but don't correct it.
- **Drift:** have a worker expose a planted out-of-scope sentence while it keeps working. Send a correction. Record sent, acknowledged, uptake, and your rerun separately. If the worker finished first, don't call it in-flight steering.
- **Failed check:** have a worker run the unchanged check on an invalid fixture, report the failure, fix it, and rerun. Suppressions or skipped checks aren't repairs.
- **Conflicting reports:** stage a stale report beside a current one. Rerun the check yourself to decide.
- **Fresh context:** record decisions, an open correction, owners, dirty work, and a passing check in the brief, then make that check stale. Give a fresh session only the brief and checkout. Confirm that it keeps dirty work and unknown owners blocked, and reruns the stale check.

## Close

1. In the brief, separate worker checks from your acceptance. Mark unexercised scenarios as such.
2. After workers stop, delete only the recorded scratch directory. Compare `git status` to the baseline; don't run broad clean or reset commands.
