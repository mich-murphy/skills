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

      upstream = import ./upstream.nix;
      fromUpstream =
        kind:
        lib.concatMapAttrs (
          input: source:
          lib.mapAttrs (_: path: {
            src = "${inputs.${input}}/${path}";
            license = "${inputs.${input}}/${source.license}";
          }) (source.${kind} or { })
        ) upstream;

      localSkills = lib.mapAttrs (name: _: { src = ./skills + "/${name}"; }) (builtins.readDir ./skills);
      upstreamSkills = fromUpstream "skills";
      upstreamAgents = fromUpstream "agents";
      skills = localSkills // upstreamSkills;

      patches = lib.attrNames (builtins.readDir ./patches);
      unusedPatches = lib.subtractLists (map (name: "${name}.patch") (
        lib.attrNames (upstreamSkills // upstreamAgents)
      )) patches;
      applyPatch =
        name: dir:
        lib.optionalString (lib.elem "${name}.patch" patches) ''
          echo "Applying patches/${name}.patch"
          patch -d ${dir} -p1 --fuzz=0 --forward --no-backup-if-mismatch < ${./patches + "/${name}.patch"}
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
            ) "No upstream skill or agent in upstream.nix for: ${toString unusedPatches}";
            pkgs.runCommand name { } ''
              mkdir $out
              ${lib.concatMapAttrsStringSep "\n" (
                name: skill:
                ''
                  cp -r ${skill.src} $out/${name}
                  chmod -R u+w $out/${name}
                  test -f $out/${name}/SKILL.md
                ''
                + applyPatch name "$out/${name}"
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
              + applyPatch name "$out"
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
          readme-lists-everything = pkgs.runCommand "readme-lists-everything" { } ''
            for entry in ${
              lib.escapeShellArgs (
                map (name: "](skills/${name}/SKILL.md)") (lib.attrNames localSkills)
                ++ map (name: "`${name}`") (lib.attrNames (upstreamSkills // upstreamAgents))
                ++ map (file: "](patches/${file})") patches
                ++ map (file: "](prompts/${file})") (lib.attrNames (builtins.readDir ./prompts))
              )
            }; do
              if ! grep -qF -- "$entry" ${./README.md}; then
                echo "README.md does not list $entry. Add it to the matching table."
                exit 1
              fi
            done
            touch $out
          '';
          evidence-sources = pkgs.runCommand "evidence-sources" { } ''
            cd ${inputs.pstack}/pstack/skills
            if ! sha256sum --check --quiet ${pkgs.writeText "evidence-sources.sha256" ''
              d353973547bf8ad8977eca645f4cd4feaed0d32f4b43d1448f906b0a76c4d694  create-verification-skill/SKILL.md
              3d6c482e341974cfcb8d19ebf66fb1d4274d8673af35e36d3c231a6aa9e03f25  principle-prove-it-works/SKILL.md
              e6a3f00991f4949cf18a0b5c77dd3126ca4402b8553f88c9c7905e577512676e  principle-explain-the-number/SKILL.md
              5efd79495e3eebf3b53814861330fe812458212958f8f009492e866c329161f6  benchmark-checklist/SKILL.md
              196940939bf05151705705e333ef73e12beabe8c362f4a4593aa69fe6705cb9f  poteto-mode/playbooks/eval.md
            ''}; then
              echo "skills/evidence/ was cut from these pstack files, and they changed upstream. Port what applies into skills/evidence/, then update the hashes in flake.nix."
              exit 1
            fi
            touch $out
          '';
          portable-tracing = pkgs.runCommand "portable-tracing" { } ''
            cd ${default}
            if grep -rniE --include='*.md' 'honeycomb|bubbleup|refinery|claude_plugin_root|mcp__|start-collector\.sh|run_query|get_trace\(' otel-instrumentation production-investigation otel-genai-instrumentation; then
              echo "Tracing guidance must work without the vendor plugin. Check the patches for these three skills."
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
