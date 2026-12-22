{
  description = "Racing circuit metadata, the track atlas site and its Lap Lab";

  nixConfig = {
    extra-substituters = [ "https://tobi-cache.cachix.org" ];
    extra-trusted-public-keys = [
      "tobi-cache.cachix.org-1:i54Mum+xM1UVQI1jqFz7G3SrXfVVTZvzkU+963Yj0tU="
    ];
  };

  inputs = {
    nixpkgs.url = "github:NixOS/nixpkgs/e713fda5ec9fad59317d86214b1ee646a11896ea";
    pyproject-nix = {
      url = "github:pyproject-nix/pyproject.nix/d43f0e74444c1f266c640fc49ce6ce6fb69d33c3";
      inputs.nixpkgs.follows = "nixpkgs";
    };
    uv2nix = {
      url = "github:pyproject-nix/uv2nix/c361746c7d630d98b972378290547c8d35542a7a";
      inputs.nixpkgs.follows = "nixpkgs";
      inputs.pyproject-nix.follows = "pyproject-nix";
    };
    pyproject-build-systems = {
      url = "github:pyproject-nix/build-system-pkgs/bdbc5f8dd2ad6136bb2ccecb14f6ec343965b194";
      inputs.nixpkgs.follows = "nixpkgs";
      inputs.pyproject-nix.follows = "pyproject-nix";
      inputs.uv2nix.follows = "uv2nix";
    };
  };

  outputs =
    inputs@{ self, nixpkgs, ... }:
    let
      lib = nixpkgs.lib;
      systems = [
        "x86_64-linux"
        "aarch64-linux"
        "aarch64-darwin"
      ];
      perSystem =
        f:
        lib.genAttrs systems (
          system:
          let
            pkgs = nixpkgs.legacyPackages.${system};
            root = ./.;
            nodeModules = pkgs.callPackage ./nix/node-modules.nix { lockFile = ./bun.lock; };
            pythonEnv = import ./nix/python.nix {
              inherit
                inputs
                pkgs
                lib
                root
                ;
            };
            site = pkgs.callPackage ./nix/site.nix { inherit nodeModules root; };
            releaseArchive = pkgs.callPackage ./nix/release-archive.nix { inherit root; };

            # Playwright's own Chromium build, for the browser tests (Linux only).
            playwrightChromium =
              let
                browsers = pkgs.playwright-driver.browsers.override {
                  withFirefox = false;
                  withWebkit = false;
                  withFfmpeg = false;
                  withChromiumHeadlessShell = false;
                };
                revision = pkgs.playwright-driver.browsersJSON.chromium.revision;
                dir = if pkgs.stdenv.hostPlatform.isAarch64 then "chrome-linux-arm64" else "chrome-linux64";
              in
              "${browsers}/chromium-${revision}/${dir}/chrome";
          in
          f {
            inherit
              pkgs
              root
              nodeModules
              pythonEnv
              site
              releaseArchive
              playwrightChromium
              ;
          }
        );
    in
    {
      packages = perSystem (
        {
          site,
          pythonEnv,
          releaseArchive,
          pkgs,
          ...
        }:
        {
          inherit site;
          default = site;
          python-env = pythonEnv;
          release-archive = releaseArchive;
          # One path over every check's output, for CI to cache (it is small).
          ci-results = pkgs.linkFarm "track-atlas-ci-results" self.checks.${pkgs.stdenv.hostPlatform.system};
        }
      );

      checks = perSystem (args: import ./nix/checks.nix (args // { inherit lib; }));

      devShells = perSystem (
        {
          pkgs,
          pythonEnv,
          playwrightChromium,
          ...
        }:
        {
          default = pkgs.mkShellNoCC (
            {
              packages = [
                pythonEnv
                pkgs.uv
                pkgs.bun
                pkgs.nodejs
                pkgs.just
                pkgs.nixfmt
                pkgs.actionlint
                pkgs.shellcheck
                pkgs.secretspec
                pkgs.git
                pkgs.jq
              ];

              TZDIR = "${pkgs.tzdata}/share/zoneinfo";
              LANG = "C.UTF-8";
              LC_ALL = "C.UTF-8";

              # `uv run` uses the environment Nix built from uv.lock; after
              # `uv add`, run `just lock` and re-enter the shell.
              UV_PROJECT_ENVIRONMENT = "${pythonEnv}";
              UV_PYTHON = "${pythonEnv}/bin/python";
              UV_PYTHON_DOWNLOADS = "never";
              UV_NO_SYNC = "1";

              # Lock files of this public repo only ever name the public registries.
              UV_DEFAULT_INDEX = "https://pypi.org/simple";
              BUN_CONFIG_REGISTRY = "https://registry.npmjs.org";

              shellHook = ''
                unset PYTHONPATH
              '';
            }
            // lib.optionalAttrs pkgs.stdenv.hostPlatform.isLinux {
              PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH = playwrightChromium;
              PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD = "1";
            }
          );
        }
      );
    };
}
