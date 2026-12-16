# Coding-agent skills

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
