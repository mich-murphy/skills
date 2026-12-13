{
  description = "Pinned Vale with Google developer documentation and MichMurphy styles";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixpkgs-unstable";

  outputs =
    { nixpkgs, ... }:
    let
      systems = [
        "x86_64-linux"
        "aarch64-linux"
        "aarch64-darwin"
      ];
      forAllSystems = f: nixpkgs.lib.genAttrs systems (system: f nixpkgs.legacyPackages.${system});
    in
    {
      packages = forAllSystems (
        pkgs:
        let
          googleSrc = pkgs.fetchFromGitHub {
            owner = "vale-cli";
            repo = "Google";
            rev = "v0.7.2";
            hash = "sha256-KYnVm9LthNrcPBRUYzIAptyBPP4FXbeAIYiajdBUB6Y=";
          };

          google-style = pkgs.runCommand "vale-style-google-0.7.2-strict" { } ''
            set -euo pipefail
            dest="$out/share/vale/styles/Google"
            mkdir -p "$out/share/vale/styles"
            cp -R ${googleSrc}/Google "$dest"
            chmod -R u+w "$dest"
            rm "$dest/Spelling.yml"
            rewritten=0
            for f in "$dest"/*.yml; do
              if grep -qE '^level:[[:space:]]*warning[[:space:]]*$' "$f"; then
                sed -i -E 's/^level:[[:space:]]*warning[[:space:]]*$/level: error/' "$f"
                rewritten=$((rewritten + 1))
              fi
            done
            if [ "$rewritten" -eq 0 ]; then
              echo "vale-style-google: expected at least one 'level: warning' rule to promote to error" >&2
              exit 1
            fi
            if grep -rnE '^level:[[:space:]]*warning([[:space:]]|$)' "$dest"; then
              echo "vale-style-google: 'level: warning' rule remained after sed rewrite" >&2
              exit 1
            fi
          '';

          michmurphy-style = pkgs.runCommand "vale-style-michmurphy" { } ''
            set -euo pipefail
            mkdir -p "$out/share/vale/styles"
            cp -R ${./vale/MichMurphy} "$out/share/vale/styles/MichMurphy"
          '';

          vale = pkgs.vale.withStyles (_: [
            google-style
            michmurphy-style
          ]);
        in
        {
          inherit google-style michmurphy-style vale;
        }
      );
    };
}
