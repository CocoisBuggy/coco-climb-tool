{
  description = "A python development flake for a GQL CSV CLI tool";

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";
    flake-utils.url = "github:numtide/flake-utils";
  };

  outputs =
    {
      self,
      nixpkgs,
      flake-utils,
    }:
    flake-utils.lib.eachDefaultSystem (
      system:
      let
        pkgs = nixpkgs.legacyPackages.${system};
        pythonPackages = pkgs.python3Packages;
      in
      {
        devShells.default = pkgs.mkShell {
          buildInputs = [
            pkgs.litecli

            (pkgs.python3.withPackages (
              ps: with ps; [
                gql
                requests
                rich
                pandas
                pygments
                requests-toolbelt

                strawberry-graphql
                typer
                libcst
                prompt-toolkit
              ]
            ))
          ];

          shellHook = ''
            echo "GQL CSV CLI development environment loaded."
            echo "Python version: $(python --version)"
          '';
        };
      }
    );
}
