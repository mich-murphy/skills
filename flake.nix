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
    {
      self,
      nixpkgs,
      pstack,
      honeycomb-skills,
      hegel-skill,
      antithesis-skills,
      antithesis-plugin,
      bombadil,
    }:
    let
      inherit (nixpkgs) lib;

      eachSystem =
        f:
        lib.genAttrs [
          "aarch64-darwin"
          "x86_64-linux"
        ] (system: f nixpkgs.legacyPackages.${system});

      fromInput = input: dir: license: {
        src = "${input}/${dir}";
        license = "${input}/${license}";
      };

      skills = pstackSrc: researchSrc: honeycombSrc: {
        bro.src = ./bro;
        coordinator.src = ./coordinator;
        evidence.src = ./evidence;
        correct = fromInput pstackSrc "pstack/skills/correct" "pstack/LICENSE";
        no-comments = fromInput pstackSrc "pstack/skills/no-comments" "pstack/LICENSE";
        no-prose = fromInput pstackSrc "pstack/skills/no-prose" "pstack/LICENSE";
        otel-instrumentation = fromInput honeycombSrc "honeycomb/skills/otel-instrumentation" "LICENSE";
        production-investigation = fromInput honeycombSrc "honeycomb/skills/production-investigation" "LICENSE";
        hegel = fromInput hegel-skill "skills/hegel" "LICENSE";
        hegel-review = fromInput hegel-skill "skills/hegel-review" "LICENSE";
        antithesis = fromInput antithesis-plugin "plugins/antithesis/skills/antithesis" "LICENSE";
        antithesis-research = fromInput researchSrc "antithesis-research" "LICENSE";
        fuzzing-with-bombadil = fromInput bombadil ".agents/skills/fuzzing-with-bombadil" "LICENCE";
        investigating-bombadil-failures =
          fromInput bombadil ".agents/skills/investigating-bombadil-failures"
            "LICENCE";
        writing-bombadil-specifications =
          fromInput bombadil ".agents/skills/writing-bombadil-specifications"
            "LICENCE";
      };
    in
    {
      lib.names = lib.attrNames (skills pstack antithesis-skills honeycomb-skills);

      packages = eachSystem (
        pkgs:
        let
          patch =
            name: src: patches:
            pkgs.applyPatches {
              inherit name src patches;
              patchFlags = [
                "-p1"
                "--fuzz=0"
              ];
            };
          pstackPatched = patch "pstack-patched" pstack [
            ./patches/pstack/no-prose.patch
            ./patches/pstack/trim-intros.patch
          ];
          honeycombPatched = patch "honeycomb-skills-patched" honeycomb-skills [
            ./patches/honeycomb-skills/otel-instrumentation.patch
            ./patches/honeycomb-skills/production-investigation.patch
            ./patches/honeycomb-skills/trim.patch
          ];
          researchPatched = patch "antithesis-skills-patched" antithesis-skills [
            ./patches/antithesis-skills/output.patch
          ];
        in
        {
          default = pkgs.runCommand "skills" { } ''
            mkdir $out
            ${lib.concatMapAttrsStringSep "\n" (
              name: skill:
              ''
                cp -r ${skill.src} $out/${name}
                chmod -R u+w $out/${name}
                test -f $out/${name}/SKILL.md
              ''
              + lib.optionalString (skill ? license) ''
                cp ${skill.license} $out/${name}/LICENSE
              ''
            ) (skills pstackPatched researchPatched honeycombPatched)}
            rm $out/production-investigation/references/{bubbleup-guide,investigation-playbooks}.md
          '';
          agents = pkgs.runCommand "agents" { } ''
            mkdir $out
            cp ${pstackPatched}/pstack/agents/comment-sicko.md ${pstackPatched}/pstack/LICENSE $out/
          '';
          bombadil = bombadil.packages.${pkgs.stdenv.hostPlatform.system}.default;
        }
      );

      checks = eachSystem (
        pkgs:
        let
          inherit (self.packages.${pkgs.stdenv.hostPlatform.system}) default agents;
        in
        {
          skills = default;
          inherit agents;
          evidence-sources = pkgs.runCommand "evidence-sources" { } ''
            cd ${pstack}/pstack/skills
            if ! sha256sum --check --quiet ${pkgs.writeText "evidence-sources.sha256" ''
              d353973547bf8ad8977eca645f4cd4feaed0d32f4b43d1448f906b0a76c4d694  create-verification-skill/SKILL.md
              3d6c482e341974cfcb8d19ebf66fb1d4274d8673af35e36d3c231a6aa9e03f25  principle-prove-it-works/SKILL.md
              e6a3f00991f4949cf18a0b5c77dd3126ca4402b8553f88c9c7905e577512676e  principle-explain-the-number/SKILL.md
              5efd79495e3eebf3b53814861330fe812458212958f8f009492e866c329161f6  benchmark-checklist/SKILL.md
              196940939bf05151705705e333ef73e12beabe8c362f4a4593aa69fe6705cb9f  poteto-mode/playbooks/eval.md
            ''}; then
              echo "evidence/ was cut from these pstack files, and they changed upstream. Port what applies into evidence/, then update the hashes in flake.nix."
              exit 1
            fi
            touch $out
          '';
          portable-tracing = pkgs.runCommand "portable-tracing" { } ''
            cd ${default}
            if grep -rniE --include='*.md' 'honeycomb|bubbleup|refinery|claude_plugin_root|mcp__|start-collector\.sh|run_query|get_trace\(' otel-instrumentation production-investigation; then
              echo "Tracing guidance must work without the vendor plugin. Check patches/honeycomb-skills/."
              exit 1
            fi
            touch $out
          '';
          no-pstack-references = pkgs.runCommand "no-pstack-references" { } ''
            if grep -n -E 'poteto|pstack|principle-|\.cursor/' ${default}/correct/SKILL.md ${default}/no-prose/SKILL.md; then
              echo "These pstack references don't resolve here. Add a patch to patches/pstack/ that points them at this repository's skills."
              exit 1
            fi
            touch $out
          '';
        }
      );

      formatter = eachSystem (pkgs: pkgs.nixfmt-tree);
    };
}
