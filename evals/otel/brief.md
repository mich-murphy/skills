# Portable tracing skills

Clean `main` at `bb15099`, branch `feat/portable-otel-skills`. Scope: “minimal set of skills” for instrumentation, setup and trace analysis, “generic and not coupled to honeycomb”, Pi compatibility, then matched ablations. Keep the upstream pin and license, patch only the portable surface, and separate ablations from portability. No live telemetry, Claude or self-hosted models. Exclude unrelated plugin tools, hooks, agents, dashboards, migrations and specialized instrumentation.

Parent owns the repo, both entry points, source selection, packaging, registration, runs, acceptance and delivery. GPT-6.2-sol workers edit disjoint disposable reference copies only. Pi has live status and steering. Verify references and activation on the built package, inspect diffs and outputs independently, run hooks, flake checks and CI.

## Worker evidence

All three GPT-6.2-sol workers started (observed tool activity) and stopped normally. `3409cd38-a5ae-441` adapted SDK and Collector guides and checked YAML, shell snippets and links. `30a1200f-531a-48c` adapted code and attribute examples and left architectural patterns unchanged. `b61f5372-29c6-408` adapted trace exploration. Each compared their disposable files with the pin and checked for vendor residue. No worker ran CI, model calls or live services. No corrections needed.

## Parent decisions

Reviewed the source diffs. The upstream plugin script doesn't ship; replaced the references to its side effects with one local traces-only config and aligned the skill's summary. Omitted the dedicated vendor comparison guide and MCP playbooks. The immutable portable baseline is `7d9d817`. Both skill commands expanded under Pi, both were read from plain-language requests, and a real SDK exported linked spans into a temporary local Collector. See [registration](README.md) and [results](results.md) for decisions and limits. Hook and flake status belong to the delivery commit and CI run.
