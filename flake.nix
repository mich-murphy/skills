{
  description = "Coding-agent skills: my own, plus upstream skills pinned in flake.lock";

  inputs = {
    nixpkgs.url = "github:nixos/nixpkgs/nixpkgs-unstable";
    pstack = {
      url = "github:cursor/plugins";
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
    {
      self,
      nixpkgs,
      pstack,
      hegel-skill,
      antithesis-skills,
      antithesis-plugin,
      bombadil,
    }:
    let
      inherit (nixpkgs) lib;
      forAllSystems = lib.genAttrs [
        "aarch64-darwin"
        "x86_64-linux"
      ];
      pstackSkills = "${pstack}/pstack/skills";

      sources = {
        bro = ./bro;
        coordinator = ./coordinator;
        evidence = ./evidence;
        correct = ./correct;
        no-comments = ./no-comments;
        no-prose = ./no-prose;
        hegel = "${hegel-skill}/skills/hegel";
        hegel-review = "${hegel-skill}/skills/hegel-review";
        antithesis = "${antithesis-plugin}/plugins/antithesis/skills/antithesis";
        antithesis-research = "${antithesis-skills}/antithesis-research";
        fuzzing-with-bombadil = "${bombadil}/.agents/skills/fuzzing-with-bombadil";
        investigating-bombadil-failures = "${bombadil}/.agents/skills/investigating-bombadil-failures";
        writing-bombadil-specifications = "${bombadil}/.agents/skills/writing-bombadil-specifications";
      };

      licenses = {
        hegel = "${hegel-skill}/LICENSE";
        hegel-review = "${hegel-skill}/LICENSE";
        antithesis = "${antithesis-plugin}/LICENSE";
        antithesis-research = "${antithesis-skills}/LICENSE";
        fuzzing-with-bombadil = "${bombadil}/LICENCE";
        investigating-bombadil-failures = "${bombadil}/LICENCE";
        writing-bombadil-specifications = "${bombadil}/LICENCE";
      };

      forkedFrom = {
        evidence = {
          "create-verification-skill/SKILL.md" =
            "d353973547bf8ad8977eca645f4cd4feaed0d32f4b43d1448f906b0a76c4d694";
          "principle-prove-it-works/SKILL.md" =
            "3d6c482e341974cfcb8d19ebf66fb1d4274d8673af35e36d3c231a6aa9e03f25";
          "principle-explain-the-number/SKILL.md" =
            "e6a3f00991f4949cf18a0b5c77dd3126ca4402b8553f88c9c7905e577512676e";
          "benchmark-checklist/SKILL.md" = "5efd79495e3eebf3b53814861330fe812458212958f8f009492e866c329161f6";
          "poteto-mode/playbooks/eval.md" =
            "196940939bf05151705705e333ef73e12beabe8c362f4a4593aa69fe6705cb9f";
        };
        correct."correct/SKILL.md" = "e347045d00c967a0b831ef883cc6ac79d21329aa10b5968637df95de7febf0ba";
        no-prose."no-prose/SKILL.md" = "95434ab1187858c5f8025a2186d8dbef1b0791d3ea184e246fc1e6b8bbb8d070";
        no-comments."no-comments/SKILL.md" =
          "054a46f2662c725add02d9e0440d8dcb4351f3bd0afcf797acc22a501b527b54";
      };

      skillsFor =
        pkgs:
        pkgs.runCommand "skills" { } ''
          mkdir $out
          ${lib.concatStrings (
            lib.mapAttrsToList (name: src: ''
              cp -rL ${src} $out/${name}
              chmod -R u+w $out/${name}
              test -f $out/${name}/SKILL.md
            '') sources
          )}
          ${lib.concatStrings (
            lib.mapAttrsToList (name: license: ''
              [ -e $out/${name}/LICENSE ] || cp ${license} $out/${name}/LICENSE
            '') licenses
          )}
        '';

      agentsFor =
        pkgs:
        pkgs.runCommand "agents" { } ''
          mkdir $out
          cp ${pstack}/pstack/agents/comment-sicko.md ${pstack}/pstack/LICENSE $out/
        '';
    in
    {
      lib.names = lib.attrNames sources;

      packages = forAllSystems (system: {
        default = skillsFor nixpkgs.legacyPackages.${system};
        agents = agentsFor nixpkgs.legacyPackages.${system};
        bombadil = bombadil.packages.${system}.default;
      });

      checks = forAllSystems (
        system:
        let
          pkgs = nixpkgs.legacyPackages.${system};
          skills = self.packages.${system}.default;
          inherit (self.packages.${system}) agents;
          changed = lib.concatLists (
            lib.mapAttrsToList (
              skill: files:
              map (path: "${skill}/ <- ${path}") (
                lib.attrNames (
                  lib.filterAttrs (path: hash: builtins.hashFile "sha256" "${pstackSkills}/${path}" != hash) files
                )
              )
            ) forkedFrom
          );
        in
        {
          inherit skills agents;
          upstream-sources = pkgs.runCommand "upstream-sources" { } (
            if changed == [ ] then
              "touch $out"
            else
              ''
                echo "These skills were forked from pstack files that changed upstream:"
                printf '  %s\n' ${lib.escapeShellArgs changed}
                echo "Read the upstream diff, port what applies into the skill, then update forkedFrom in flake.nix."
                exit 1
              ''
          );
          no-pstack-references = pkgs.runCommand "no-pstack-references" { } ''
            if grep -n -E 'poteto|pstack|principle-|\.cursor/' ${skills}/correct/SKILL.md ${skills}/no-prose/SKILL.md; then
              echo "These pstack references don't resolve here. Point them at this repository's skills."
              exit 1
            fi
            touch $out
          '';
        }
      );

      formatter = forAllSystems (system: nixpkgs.legacyPackages.${system}.nixfmt-tree);
    };
}
