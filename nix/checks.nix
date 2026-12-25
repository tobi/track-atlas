# Every gate of `just check` and `just test`, hermetically: CI runs only
# `nix flake check`, so add a new gate here as well as to the justfile.
{
  lib,
  pkgs,
  root,
  nodeModules,
  pythonEnv,
  site,
  releaseArchive,
  playwrightChromium,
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
  release-archive = releaseArchive;

  # Both lock files still match their manifest.
  uv-lock =
    check "uv-lock"
      [
        (root + "/pyproject.toml")
        (root + "/uv.lock")
      ]
      [ pkgs.uv pythonEnv ]
      ''
        UV_CACHE_DIR="$TMPDIR/uv" UV_PYTHON=${pythonEnv}/bin/python UV_PYTHON_DOWNLOADS=never \
          uv lock --check --offline
      '';

  bun-lock =
    check "bun-lock"
      [
        (root + "/package.json")
        (root + "/bun.lock")
      ]
      [ pkgs.bun ]
      ''
        cp -r ${nodeModules}/node_modules node_modules
        chmod -R u+w node_modules
        bun install --frozen-lockfile
      '';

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

  # Context sidecars must rebuild byte-identically from the committed raw sources (offline).
  context-deterministic =
    check "context-deterministic"
      [
        (root + "/scripts")
        (root + "/tracks")
      ]
      [ pythonEnv ]
      ''
        python scripts/build_context.py --check --all
      '';

  context-tests =
    check "context-tests"
      [
        (root + "/scripts/lib")
        (root + "/tests/context")
      ]
      [ pythonEnv ]
      ''
        python -m unittest discover -s tests/context -v
      '';

  # The release archive carries the context sidecars under context/<slug>_<layer>.geojson.
  release-archive-context = check "release-archive-context" [ (root + "/README.md") ] [ pythonEnv ] ''
    python - ${releaseArchive}/track-atlas.zip <<'PY'
    import sys, zipfile
    names = set(zipfile.ZipFile(sys.argv[1]).namelist())
    want = [
        "context/spa-francorchamps_terrain.geojson",
        "context/spa-francorchamps_surroundings.geojson",
        "context/road-atlanta_terrain.geojson",
        "context/road-atlanta_surroundings.geojson",
    ]
    missing = [w for w in want if w not in names]
    if missing:
        raise SystemExit(f"release archive missing context sidecar(s): {missing}")
    print("release context sidecars:", sorted(n for n in names if n.startswith("context/")))
    PY
  '';
}
// lib.optionalAttrs pkgs.stdenv.hostPlatform.isLinux {
  browser-tests =
    check "browser-tests"
      (
        simSources
        ++ [
          (root + "/playwright.config.ts")
          (root + "/tracks/road-atlanta")
        ]
      )
      [
        pkgs.bun
        pkgs.nodejs
      ]
      ''
        cp -r ${nodeModules}/node_modules node_modules
        export CI=1
        export PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH=${playwrightChromium}
        export FONTCONFIG_FILE=${pkgs.makeFontsConf { fontDirectories = [ pkgs.dejavu_fonts ]; }}
        node node_modules/@playwright/test/cli.js test
      '';
}
