self:
{
  config,
  lib,
  pkgs,
  ...
}:
let
  packages = self.packages.${pkgs.stdenv.hostPlatform.system};
  piDir = config.programs.pi-coding-agent.configDir;
in
{
  home.packages = [ packages.bombadil ];

  home.file = {
    ".agents/skills".source = packages.default;
    "${piDir}/agents/comment-sicko.md".source = "${packages.agents}/comment-sicko.md";
  }
  // lib.mapAttrs' (
    file: _: lib.nameValuePair "${piDir}/prompts/${file}" { source = "${self}/prompts/${file}"; }
  ) (builtins.readDir ./prompts)
  // lib.genAttrs' self.lib.names (
    name: lib.nameValuePair ".claude/skills/${name}" { source = "${packages.default}/${name}"; }
  );

  programs.claude-code.agents.comment-sicko = "${packages.agents}/comment-sicko.md";
}
