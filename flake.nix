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
        correct = "${pstackSkills}/correct";
        no-comments = "${pstackSkills}/no-comments";
        no-prose = "${pstackSkills}/no-prose";
        hegel = "${hegel-skill}/skills/hegel";
        hegel-review = "${hegel-skill}/skills/hegel-review";
        antithesis = "${antithesis-plugin}/plugins/antithesis/skills/antithesis";
        antithesis-research = "${antithesis-skills}/antithesis-research";
        fuzzing-with-bombadil = "${bombadil}/.agents/skills/fuzzing-with-bombadil";
        investigating-bombadil-failures = "${bombadil}/.agents/skills/investigating-bombadil-failures";
        writing-bombadil-specifications = "${bombadil}/.agents/skills/writing-bombadil-specifications";
      };

      licenses = {
        correct = "${pstack}/pstack/LICENSE";
        no-prose = "${pstack}/pstack/LICENSE";
        no-comments = "${pstack}/pstack/LICENSE";
        hegel = "${hegel-skill}/LICENSE";
        hegel-review = "${hegel-skill}/LICENSE";
        antithesis = "${antithesis-plugin}/LICENSE";
        antithesis-research = "${antithesis-skills}/LICENSE";
        fuzzing-with-bombadil = "${bombadil}/LICENCE";
        investigating-bombadil-failures = "${bombadil}/LICENCE";
        writing-bombadil-specifications = "${bombadil}/LICENCE";
      };

      evidenceSources = {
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
          for p in ${./patches}/*.patch; do
            patch -d $out -p1 --forward --batch --fuzz=0 < $p
          done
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
          changed = lib.attrNames (
            lib.filterAttrs (
              path: hash: builtins.hashFile "sha256" "${pstackSkills}/${path}" != hash
            ) evidenceSources
          );
        in
        {
          inherit skills agents;
          evidence-sources = pkgs.runCommand "evidence-sources" { } (
            if changed == [ ] then
              "touch $out"
            else
              ''
                echo "evidence/ was cut from these pstack files, and they changed upstream:"
                printf '  %s\n' ${lib.escapeShellArgs changed}
                echo "Read the upstream diff, port what applies into evidence/, then update evidenceSources in flake.nix."
                exit 1
              ''
          );
          no-pstack-references = pkgs.runCommand "no-pstack-references" { } ''
            if grep -n -E 'poteto|pstack|principle-|\.cursor/' ${skills}/correct/SKILL.md ${skills}/no-prose/SKILL.md; then
              echo "These pstack references don't resolve here. Add a hunk to that skill's patch in patches/ that points them at this repository's skills."
              exit 1
            fi
            touch $out
          '';
        }
      );

      formatter = forAllSystems (system: nixpkgs.legacyPackages.${system}.nixfmt-tree);
    };
}
