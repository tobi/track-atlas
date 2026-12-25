# track-atlas.zip, the asset of each GitHub release.
{
  lib,
  runCommand,
  zip,
  root,
}:
runCommand "track-atlas-release"
  {
    nativeBuildInputs = [ zip ];
    src = lib.fileset.toSource {
      inherit root;
      fileset = lib.fileset.unions [
        (root + "/README.md")
        (root + "/tracks.jsonl")
        (root + "/quality.json")
        (root + "/schema/track.schema.json")
        (lib.fileset.fileFilter (file: file.hasExt "geojson") (root + "/tracks"))
      ];
    };
  }
  ''
    mkdir -p dist/geojson dist/context "$out"
    cp "$src"/README.md "$src"/tracks.jsonl "$src"/quality.json "$src"/schema/track.schema.json dist/
    for f in "$src"/tracks/*/raw/layers/*.geojson; do
      slug=''${f#"$src"/tracks/}
      slug=''${slug%%/*}
      cp "$f" "dist/geojson/''${slug}_$(basename "$f" .geojson).geojson"
    done
    # Facility context sidecars (docs/CONTEXT.md): context/<slug>_<layer>.geojson
    for f in "$src"/tracks/*/raw/context/*.geojson; do
      [ -e "$f" ] || continue
      slug=''${f#"$src"/tracks/}
      slug=''${slug%%/*}
      cp "$f" "dist/context/''${slug}_$(basename "$f")"
    done
    chmod -R u+w dist
    cd dist && zip -qr "$out/track-atlas.zip" .
  ''
