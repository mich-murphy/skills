# Coding-agent skills and prompts

Everything installed for Claude Code and Pi is listed here. A linked patch is the complete difference between the upstream version and the installed one.

## My skills

| Skill | Purpose |
| --- | --- |
| [bro](skills/bro/SKILL.md) | Restate the last message in plain language |
| [coordinator](skills/coordinator/SKILL.md) | Coordinate work delegated to subagents |
| [evidence](skills/evidence/SKILL.md) | Hold claims, benchmarks and evals to an empirical standard |

## Upstream skills

| Skill | Upstream | Patch |
| --- | --- | --- |
| `antithesis` | [antithesishq/antithesis-plugin](https://github.com/antithesishq/antithesis-plugin/tree/HEAD/plugins/antithesis/skills/antithesis) | [Load only on request](patches/antithesis.patch) |
| `antithesis-research` | [antithesishq/antithesis-skills](https://github.com/antithesishq/antithesis-skills/tree/HEAD/antithesis-research) | [Plan local tests only](patches/antithesis-research.patch) |
| `correct` | [cursor/plugins](https://github.com/cursor/plugins/tree/HEAD/pstack/skills/correct) | [Drop the introduction](patches/correct.patch) |
| `no-comments` | [cursor/plugins](https://github.com/cursor/plugins/tree/HEAD/pstack/skills/no-comments) | [Drop the introduction and missing skills](patches/no-comments.patch) |
| `no-prose` | [cursor/plugins](https://github.com/cursor/plugins/tree/HEAD/pstack/skills/no-prose) | [Drop the introduction, link local skills](patches/no-prose.patch) |
| `otel-genai-instrumentation` | [honeycombio/agent-skills](https://github.com/honeycombio/agent-skills/tree/HEAD/honeycomb/skills/otel-genai-instrumentation) | [Work without Honeycomb](patches/otel-genai-instrumentation.patch) |
| `otel-instrumentation` | [honeycombio/agent-skills](https://github.com/honeycombio/agent-skills/tree/HEAD/honeycomb/skills/otel-instrumentation) | [Work without Honeycomb](patches/otel-instrumentation.patch) |
| `production-investigation` | [honeycombio/agent-skills](https://github.com/honeycombio/agent-skills/tree/HEAD/honeycomb/skills/production-investigation) | [Work without Honeycomb](patches/production-investigation.patch) |
| `hegel` | [hegeldev/hegel-skill](https://github.com/hegeldev/hegel-skill/tree/HEAD/skills/hegel) | None |
| `hegel-review` | [hegeldev/hegel-skill](https://github.com/hegeldev/hegel-skill/tree/HEAD/skills/hegel-review) | None |
| `fuzzing-with-bombadil` | [antithesishq/bombadil](https://github.com/antithesishq/bombadil/tree/HEAD/.agents/skills/fuzzing-with-bombadil) | None |
| `investigating-bombadil-failures` | [antithesishq/bombadil](https://github.com/antithesishq/bombadil/tree/HEAD/.agents/skills/investigating-bombadil-failures) | None |
| `writing-bombadil-specifications` | [antithesishq/bombadil](https://github.com/antithesishq/bombadil/tree/HEAD/.agents/skills/writing-bombadil-specifications) | None |

## Upstream agents

| Agent | Upstream | Patch |
| --- | --- | --- |
| `comment-sicko` | [cursor/plugins](https://github.com/cursor/plugins/blob/HEAD/pstack/agents/comment-sicko.md) | [Drop a missing skill](patches/comment-sicko.patch) |

## Prompts

| Prompt | Purpose |
| --- | --- |
| [/property-test-audit](prompts/property-test-audit.md) | Build a property catalog and local tests, and report faults without fixing them |

## How it fits together

- [upstream.nix](upstream.nix) maps each upstream skill and agent to its path in a flake input. `flake.lock` pins the revisions.
- `patches/<name>.patch` applies to the upstream skill or agent of that name. Paths inside it are relative to the skill's directory.
- [home-module.nix](home-module.nix) installs everything above, plus Bombadil. `nix-config` imports it as `homeModules.default`, so a change here needs only a lock update there.
- `evals/` is ignored by Git. Keep experiments there.

`nix build .#default` builds the installed skills. `nix flake check` fails if a patch no longer applies, or if this README misses a skill, agent, patch or prompt.

## Updating an upstream

Run `nix flake update <input>`, then `nix flake check`. Patches apply without fuzz, so a change to the patched text fails the build. When that happens, review the upstream change and rebase or remove the patch. A clean apply doesn't prove that the advice is still right, so read the upstream diff too.
