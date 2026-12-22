# Coding-agent skills and prompts

- [skills/](skills/) contains locally authored skills. Each has a `SKILL.md` and any supporting files.
- [prompts/](prompts/) contains Pi prompt templates. Type `/property-test-audit` or `/property-test-audit <scope>` to expand the [audit request](prompts/property-test-audit.md). It uses existing skills and does not run automatically.
- [patches/](patches/) contains changes to upstream skills, grouped by flake input.
- [evals/](evals/) contains evaluations of the installed skills.

[home-module.nix](home-module.nix) is a Home Manager module that installs the skills, the Comment Sicko agent, every prompt in `prompts/` and Bombadil for Claude Code and Pi. `nix-config` imports it as `homeModules.default` from its pinned revision of this repository, so adding or renaming a skill or prompt needs only a lock update there. To try the prompt from this checkout without switching, run `pi --prompt-template ./prompts/property-test-audit.md`.

`nix build .#default` builds the skill directories. The default tracing skills are `otel-instrumentation`, `production-investigation` and `otel-genai-instrumentation`. To load just these three in Pi for one session:

```sh
skills=$(nix build --no-link --print-out-paths .#default)
pi --no-skills --skill "$skills/otel-instrumentation" --skill "$skills/production-investigation" --skill "$skills/otel-genai-instrumentation"
```

The standalone `.#genai` output remains available for existing callers. Load it only if you aren't already using the default bundle. GenAI content capture remains opt-in. See the [follow-up evaluation](evals/selection/followup.md).

## Updating upstream skills

Each imported skill uses the input pinned in `flake.lock`. Keep edits as small unified diffs rooted at that input, not at the installed skill directory. Put them in `patches/<flake-input>/*.patch` and `git add` them so Nix sees them. Files apply in lexical order; name dependent patches accordingly. No patches means the source is used directly. Repository-owned skills remain local.

For example, run `nix flake update honeycomb-skills`, inspect the new upstream revision and patch intent, then `nix flake check`. The shared builder uses `-p1 --fuzz=0 --forward`: strip `a/` or `b/`, require all supplied context, and fail when GNU patch detects a reverse or already-applied change. On failure, review the upstream change and remove or rebase the affected patch. Don't increase fuzz. Matching text can still move, and a clean apply does not establish that the advice remains correct. Review the result and rerun the relevant [evaluations](evals/README.md).

GNU patch: [context matching](https://www.gnu.org/software/diffutils/manual/html_node/Inexact.html) and [reversed patches](https://www.gnu.org/software/diffutils/manual/html_node/Reversed-Patches.html).
