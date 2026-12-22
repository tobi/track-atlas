# The GitHub Pages site: what pages.yml deploys. build_site.py is stdlib only.
{
  lib,
  stdenvNoCC,
  python3,
  bun,
  nodeModules,
  root,
}:
stdenvNoCC.mkDerivation {
  name = "track-atlas-site";
  # Only what the site is built from, so other edits do not rebuild it.
  src = lib.fileset.toSource {
    inherit root;
    fileset = lib.fileset.unions [
      (root + "/site")
      (root + "/scripts/build_site.py")
      (root + "/scripts/quality.py")
      (root + "/scripts/lib")
      (root + "/scripts/sim/build.ts")
      (root + "/tracks")
      (root + "/tracks.jsonl")
      (root + "/package.json")
      (root + "/tsconfig.json")
    ];
  };
  nativeBuildInputs = [
    python3
    bun
  ];
  dontConfigure = true;
  buildPhase = ''
    runHook preBuild
    export HOME="$TMPDIR"
    # Copied, not linked: a link would put store paths into the published source maps.
    cp -r ${nodeModules}/node_modules node_modules
    python3 scripts/build_site.py
    bun scripts/sim/build.ts
    runHook postBuild
  '';
  installPhase = ''
    runHook preInstall
    cp -r site "$out"
    runHook postInstall
  '';
}
