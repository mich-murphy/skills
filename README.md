<h1>
<picture>
  <source media="(max-width: 1150px)" srcset="docs/images/header-narrow.svg">
  <img src="docs/images/header.svg" alt="Coding-agent skills">
</picture>
</h1>

This flake builds one set of skills for Claude Code, Pi, and other coding agents. It combines two skills of my own with upstream skills that are pinned and patched.

## How it works

The following diagram shows how a skill reaches an agent:

<picture>
  <source media="(max-width: 1150px)" srcset="docs/images/build-narrow.svg">
  <img src="docs/images/build.svg" alt="Nix combines pinned upstream skills with the ones in this repository, and applies patches. Home Manager links the result into each agent's skills directory.">
</picture>

**Figure 1.** Nix builds one set of skills, and Home Manager links it for each agent.

Each upstream skill is a `source.nix` file that points to a pinned input. Local edits are in `patches/`, so you can always see how a skill differs from upstream.

The following diagram shows what happens when an upstream skill changes:

<picture>
  <source media="(max-width: 1150px)" srcset="docs/images/update-narrow.svg">
  <img src="docs/images/update.svg" alt="An update moves a pinned input. The build applies the patches, the checks run, and then nix-config installs the result.">
</picture>

**Figure 2.** If an upstream change breaks a patch, the build stops until you fix it.

## Get started

Before you begin, install [Nix](https://nixos.org/) with flakes turned on.

To build the skills without installing them, run the following command. The skills are in `result/`:

```sh
nix build github:mich-murphy/skills
```

To install them with Home Manager, you need a Home Manager version that includes the `programs.pi-coding-agent` and `programs.claude-code` options. Your flake must also pass `inputs` to its Home Manager modules, for example with `extraSpecialArgs`.

The module replaces `~/.agents/skills` with a single link. If you already keep skills there, move that directory aside first. The module also installs Bombadil, the `comment-sicko` agent, and the prompts for Pi.

To install the skills, do the following:

1. In `flake.nix`, add the input:

   ```nix
   inputs.skills.url = "github:mich-murphy/skills";
   ```

1. In a Home Manager module, import the skills module:

   ```nix
   imports = [ inputs.skills.homeModules.default ];
   ```

1. Switch to the new Home Manager configuration. Home Manager then links the skills into `~/.claude/skills` and `~/.agents/skills`.

## Choose a skill

The following table lists the skills for each kind of task:

| To do this | Use |
| --- | --- |
| Delegate work to subagents | `coordinator` |
| Back up claims and design experiments | `evidence` |
| Write and review property-based tests | `hegel`, `hegel-review` |
| Plan what to test | `antithesis-research`, `antithesis` |
| Fuzz a web or terminal UI | `fuzzing-with-bombadil`, `writing-bombadil-specifications`, `investigating-bombadil-failures` |
| Add traces and investigate production | `otel-instrumentation`, `otel-genai-instrumentation`, `production-investigation` |
| Edit code and prose | `correct`, `no-comments`, `no-prose`, `bro` |

## Repository layout

The following table shows where to find the main files:

| Path | Contents |
| --- | --- |
| `skills/` | One directory for each skill |
| `patches/` | Local edits to upstream skills and agents |
| `agents/` | The `comment-sicko` agent |
| `prompts/` | Prompt templates for Pi |
| `home-module.nix` | The Home Manager module |

## Learn more

- [Agent Skills format](https://agentskills.io/)
- [Home Manager manual](https://nix-community.github.io/home-manager/)

## Get help

To ask a question or report a problem, [open an issue](https://github.com/mich-murphy/skills/issues).

## License

[MIT](LICENSE). Upstream skills keep their own licenses. The `evidence` skill is adapted from pstack and keeps [its MIT notice](skills/evidence/LICENSE). The font in the diagrams uses the [SIL Open Font License](docs/images/LICENSE-Monaspace.txt).
