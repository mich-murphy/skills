---
name: create-verification
description: Generate a project-local verification skill that drives your app the way a user does, in any language, framework, or platform. Use when asked to make a control skill for a repository, or when a project has no scripted way to prove UI, command-line, or service behavior.
disable-model-invocation: true
---

# Create a verification skill

Generate `.agents/skills/verify-<app>/`, a skill that launches the real app, drives it as a user would, and captures evidence. Write for an agent reading it cold.

## Survey the repository

Answer these from the code. Ask the user only what you can't observe.

- **Surface:** the primary thing the user touches, such as a web UI, terminal app, or API.
- **Run:** the dev command, ports, environment variables, seed data, and auth.
- **Drive:** existing harnesses first. Otherwise use CDP for web and Electron, tmux or a PTY for terminal apps, and HTTP for services.
- **Observe:** screenshots, transcripts, responses, logs, exit codes, or database state.
- **Isolate:** whether two instances can run side by side. If not, the skill refuses to drive a shared instance.

If the checkout doesn't build or start, fix or report that first. The skill may create an irrelevant missing asset as marked scaffolding and remove it in cleanup.

## Write the skill

Write `SKILL.md` with frontmatter `name: verify-<app>` and a `description` naming the app, surface, and when to use it. Without frontmatter, the skill never registers. Ground each section in the survey, with no placeholders:

- **Launch:** the start command, ready signal, and teardown. Reach a usable state from an empty data directory, including migrations and seed data; a passing health check isn't readiness. For a short-lived terminal app, build once and run each drive in its own PTY.
- **Doctor:** one read-only check that the process is up, the build is expected, this run owns the port, and auth is valid.
- **Drive:** real selectors and commands. Prefer stable handles, such as ARIA labels or routes. Avoid coordinates and tab order.
- **Evidence:** what to capture and where. Use the real user path, not test-only endpoints. Capture the action, resulting state, and side effects. Mock only at an existing production boundary. Observe what a dry-run mode actually skips.
- **Cleanup:** stop only what this run started, never by process name. Keep evidence in a named location.
- **Helpers:** make each shipped script executable and show its invocation.

## Seed the feature map

Create `features/README.md` and a file for each of the top three to five features, following [the feature map example](references/feature-map-example/). Each feature file has these H2 sections: `Sub-features`, `How to get to it (user POV)`, `Driving it with <harness>`, and `Gotchas`.

If seed data lacks a precondition, fail the journey and record why in `Gotchas`; never weaken it. A proof covering one entry point is incomplete if the map lists others.

## Prove the skill

1. Run the skill end to end on one mapped feature, including cleanup.
2. Confirm that the evidence survives cleanup.
3. Fix each failure, running cleanup after every failed attempt.
4. If you used a stand-in target, such as a container for a VM, list the setup steps it covered as unverified.

An unexecuted skill is a draft.
