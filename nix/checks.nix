# Hermetic checks for `nix flake check`. The browser tests are not here: they
# run in `just test`, with the dev shell's Chromium.
{
  lib,
  pkgs,
  root,
  nodeModules,
  pythonEnv,
  site,
}:
let
  check =
    name: files: inputs: script:
    pkgs.runCommand "track-atlas-${name}"
      {
        nativeBuildInputs = inputs;
        src = lib.fileset.toSource {
          inherit root;
          fileset = lib.fileset.unions files;
        };
        LANG = "C.UTF-8";
        LC_ALL = "C.UTF-8";
        TZDIR = "${pkgs.tzdata}/share/zoneinfo";
      }
      ''
        export HOME="$TMPDIR"
        cp -r "$src" source
        chmod -R u+w source
        cd source
        ${script}
        touch "$out"
      '';

  simSources = [
    (root + "/package.json")
    (root + "/tsconfig.json")
    (root + "/site/sim")
    (root + "/scripts/sim")
    (root + "/tests/sim")
  ];
in
{
  inherit site;

  nixfmt =
    check "nixfmt"
      [
        (root + "/flake.nix")
        (root + "/nix")
      ]
      [ pkgs.nixfmt ]
      ''
        nixfmt --check flake.nix nix/*.nix
      '';

  actionlint = check "actionlint" [ (root + "/.github") ] [ pkgs.actionlint pkgs.shellcheck ] ''
    actionlint .github/workflows/*.yml
  '';

  typecheck = check "typecheck" simSources [ pkgs.bun ] ''
    ln -s ${nodeModules}/node_modules node_modules
    bun node_modules/typescript/bin/tsc --noEmit
  '';

  sim-tests = check "sim-tests" (simSources ++ [ (root + "/tracks/road-atlanta") ]) [ pkgs.bun ] ''
    ln -s ${nodeModules}/node_modules node_modules
    bun test tests/sim/*.test.ts
  '';

  track-verify =
    check "track-verify"
      [
        (root + "/scripts")
        (root + "/tracks")
      ]
      [ pythonEnv ]
      ''
        python scripts/verify.py
      '';
}
