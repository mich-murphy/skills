{
  description = "Coding-agent skills: my own, plus upstream skills pinned in flake.lock";

  inputs = {
    nixpkgs.url = "github:nixos/nixpkgs/nixpkgs-unstable";
    pstack = {
      url = "github:cursor/plugins";
      flake = false;
    };
    honeycomb-skills = {
      url = "github:honeycombio/agent-skills";
      flake = false;
    };
    hegel-skill = {
      url = "github:hegeldev/hegel-skill";
      flake = false;
    };
    antithesis-skills = {
      url = "github:antithesishq/antithesis-skills";
      flake = false;
    };
    antithesis-plugin = {
      url = "github:antithesishq/antithesis-plugin";
      flake = false;
    };
    bombadil.url = "github:antithesishq/bombadil";
  };

  outputs =
    inputs@{
      self,
      nixpkgs,
      bombadil,
      ...
    }:
    let
      inherit (nixpkgs) lib;

      eachSystem =
        f:
        lib.genAttrs [
          "aarch64-darwin"
          "x86_64-linux"
        ] (system: f nixpkgs.legacyPackages.${system});

      patches = builtins.readDir ./patches;
      fromDir =
        dir:
        lib.mapAttrs (
          name: _:
          let
            path = dir + "/${name}";
            files = builtins.readDir path;
          in
          if files ? "source.nix" then
            assert lib.assertMsg (lib.attrNames files == [ "source.nix" ])
              "${name} comes from upstream, so its directory may contain only source.nix. Put edits in patches/${name}.patch.";
            import (path + "/source.nix") inputs
            // lib.optionalAttrs (patches ? "${name}.patch") { patch = ./patches + "/${name}.patch"; }
          else
            { src = path; }
        ) (builtins.readDir dir);

      skills = fromDir ./skills;
      upstreamAgents = fromDir ./agents;
      unusedPatches = lib.subtractLists (map (name: "${name}.patch") (
        lib.attrNames (lib.filterAttrs (_: item: item ? patch) (skills // upstreamAgents))
      )) (lib.attrNames patches);

      applyPatch =
        name: item: dir:
        lib.optionalString (item ? patch) ''
          echo "Applying patches/${name}.patch"
          patch -d ${dir} -p1 --fuzz=0 --forward --no-backup-if-mismatch < ${item.patch}
        '';
    in
    {
      lib.names = lib.attrNames skills;

      homeModules.default = import ./home-module.nix self;

      packages = eachSystem (
        pkgs:
        let
          package =
            name: selected:
            assert lib.assertMsg (
              unusedPatches == [ ]
            ) "No upstream skill or agent matches these files in patches/: ${toString unusedPatches}";
            pkgs.runCommand name { } ''
              mkdir $out
              ${lib.concatMapAttrsStringSep "\n" (
                name: skill:
                ''
                  cp -r ${skill.src} $out/${name}
                  chmod -R u+w $out/${name}
                  rm -f $out/${name}/pstack.sha256
                  test -f $out/${name}/SKILL.md
                ''
                + applyPatch name skill "$out/${name}"
                + lib.optionalString (skill ? license) ''
                  cp ${skill.license} $out/${name}/LICENSE
                ''
              ) selected}
            '';
        in
        {
          default = package "skills" skills;
          genai = package "otel-genai-instrumentation" {
            inherit (skills) otel-genai-instrumentation;
          };
          agents = pkgs.runCommand "agents" { } ''
            mkdir $out
            ${lib.concatMapAttrsStringSep "\n" (
              name: agent:
              ''
                cp ${agent.src} $out/${name}.md
                chmod u+w $out/${name}.md
              ''
              + applyPatch name agent "$out"
              + ''
                cp ${agent.license} $out/LICENSE
              ''
            ) upstreamAgents}
          '';
          bombadil = bombadil.packages.${pkgs.stdenv.hostPlatform.system}.default;
        }
      );

      checks = eachSystem (
        pkgs:
        let
          inherit (self.packages.${pkgs.stdenv.hostPlatform.system}) default agents genai;
        in
        {
          skills = default;
          inherit agents genai;
          evidence-sources = pkgs.runCommand "evidence-sources" { } ''
            cd ${inputs.pstack}/pstack/skills
            if ! sha256sum --check --quiet ${./skills/evidence/pstack.sha256}; then
              echo "skills/evidence/ was cut from these pstack files, and they changed upstream. Port what applies, then update skills/evidence/pstack.sha256."
              exit 1
            fi
            touch $out
          '';
          portable-tracing = pkgs.runCommand "portable-tracing" { } ''
            cd ${default}
            if grep -rniE --include='*.md' 'honeycomb|bubbleup|refinery|claude_plugin_root|mcp__|start-collector\.sh|run_query|get_trace\(' otel-instrumentation production-investigation otel-genai-instrumentation; then
              echo "Tracing guidance must work without the vendor plugin. Check patches/ for these three skills."
              exit 1
            fi
            diff -r otel-genai-instrumentation ${genai}/otel-genai-instrumentation
            for guide in $(grep -oE 'references/[a-z-]+\.md' otel-genai-instrumentation/SKILL.md); do
              test -f "otel-genai-instrumentation/$guide"
            done
            touch $out
          '';
          local-testing = pkgs.runCommand "local-testing" { } ''
            cd ${default}
            if grep -rnE --include='*.md' 'snouty|antithesis\.com|/antithesis [a-z]|Antithesis (SDK|assertion)|ANTITHESIS_|/opt/antithesis|scope question' antithesis-research; then
              echo "Property research must plan local tests only. Check patches/antithesis-research.patch."
              exit 1
            fi
            touch $out
          '';
          no-pstack-references = pkgs.runCommand "no-pstack-references" { } ''
            if grep -n -E 'poteto|pstack|principle-|\.cursor/|/why|/architect|/arena' ${default}/{correct,no-comments,no-prose}/SKILL.md ${agents}/comment-sicko.md; then
              echo "These pstack references don't resolve here. Edit patches/<name>.patch to point them at this repository's skills."
              exit 1
            fi
            touch $out
          '';
        }
      );

      formatter = eachSystem (pkgs: pkgs.nixfmt-tree);
    };
}
