# Portable tracing skills

Clean `main` at `bb15099`, branch `feat/portable-otel-skills`. Scope: “minimal set of skills” for instrumentation, setup and trace analysis, “generic and not coupled to honeycomb”, Pi compatibility, then matched ablations. Keep the upstream pin and license, patch only the portable surface, and separate ablations from portability. No live telemetry, Claude or self-hosted models. Exclude unrelated plugin tools, hooks, agents, dashboards, migrations and specialized instrumentation.

Parent owns the repo, both entry points, source selection, packaging, registration, runs, acceptance and delivery. GPT-6.2-sol workers edit disjoint disposable reference copies only. Pi has live status and steering. Verify references and activation on the built package, inspect diffs and outputs independently, run hooks, flake checks and CI. Pending: review reference adaptations and establish baseline.
