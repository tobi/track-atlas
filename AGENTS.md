# AGENTS.md — building track data

Working notes for anyone (human or agent) adding a track. The non-obvious paths
that actually get you to clean data, recorded so nobody re-discovers them.

## The one insight that makes this tractable

**OSM tags individual circuit segments with their corner names.** Query
`highway=raceway` ways in a track's bounding box and many come back named
("Tertre Rouge", "Mulsanne", "Maggotts", ...) with full geometry. That means
geometry AND named-corner coordinates arrive in a single Overpass pull — no
fragile "project the name onto the line by guessing lap distance" step. The
corner-name→coordinate join is solved at the source. This is the backbone of
`generate.py`.

## Source paths that work

### Generated layer inputs (timing sectors, microsectors, slow zones)
- Use the project skill at `skills/layer-tools/SKILL.md` before adding or
  changing generated point/range layers.
- Per-track generated layer inputs are `lap.layer(id, tool, resources, params)`
  calls in `tracks/<slug>/track.py` (the DSL in `scripts/lib/dsl.py`). Each call
  declares the URLs/files, converter tool name, and all params for one layout.
- `scripts/generate.py <slug>` writes base `raw/track.json` and then applies the
  generation config compiled from `track.py`. For config-only edits, use
  `uv run python scripts/build_layers.py <slug>`.
- Converter tools live in `scripts/layer_tools/` and must be pure stdin→stdout:
  the runner resolves every URL/path to `raw/layer-sources/<config-id>/` before
  invocation. Do not make tools fetch their own inputs or guess missing data.
- Range-layer fractions assume the GeoJSON centerline begins at marker `0.0` /
  start-finish. `generate.py` rotates generated centerlines to that origin; keep
  this invariant or every sector/microsector/slow-zone overlay will be offset.
- For corner discovery/apex QA, use `scripts/layer_tools/curvature_apexes.py`
  through a `lap.layer(...)` call in `track.py` or the read-only check `uv run
  python scripts/check_apexes.py <slug>`. It derives a smoothed `κ(s)` profile from the
  centerline and emits both apex candidate points and padded corner ranges;
  apex points and corner ranges are intentionally distinct concepts. Keep layer
  names cohesive: point layer `Corner Apexes`, per-corner range layer `Each
  Corner`, merged complete group layer `Corner Complexes`. Put apexes inside
  range items as `points: [{role: "apex", point_ref: "..."}]`, not by
  narrowing the range to the apex. `corner_complexes` is the corner list with
  adjacent named complexes merged, but solo high-speed corners/kinks (scale 5/6; on measured layouts `character` kink/high_speed)
  are omitted to avoid UI clutter. Multi-apex complexes such as Porsche Curves
  stay grouped even if their members are fast. `verify.py`, `suggest_phases.py`,
  and `annotate.py` also consume these candidates for QA.
### Corner curation workflow
- Start every cleanup pass with:
  `uv run python scripts/check_corner_curation.py <slug>` and
  `uv run python scripts/check_apexes.py <slug>`.
- Treat geometry alarms as blockers for data trust: suspicious long segments
  after densify (>60 m), sharp backtracking kinks (>145°), or apex markers far
  from curvature peaks usually mean the centerline is stitched wrong, the lap
  origin/start-finish is wrong, or corner markers are sitting in straights. Fix
  geometry/origin before trusting names/ranges. Barcelona is the pattern: the
  OSM relation included an old connector/chicane path, while the stitched named
  circuit way was cleaner; then a `start_finish` kwarg on `t.layout(...)` pinned
  the true lap origin so Lovely markers landed on apexes.
- Treat OSM named ways as strong positional evidence, not an automatic rename.
  Use the way's lap fraction and distance-to-outline to decide which turn it
  names; many OSM ways are facility/infrastructure noise.
- Put durable fixes as `lap.corner(...)` calls appended to `tracks/<slug>/track.py`,
  never by editing `raw/track.json` directly. Regenerate after each curation
  pass. Generated `raw/track.json.provenance.geometry[]` records which
  centerline source won (`relation`, `stitched`, or fallback) and why; inspect
  it when a track's origin or shape looks suspicious.
- Prefer `official` for circuit/OSM names and `driver` for what crews say on
  radio. If drivers just say the number, clear `driver` so display falls back to
  `numbered`.
- For pit entry/exit, use the actual pit-lane geometry when OSM provides it:
  project the pit-lane endpoints to the lap centerline. Do not leave speculative
  series-specific fractions in `track.py`.
- After curation run: `uv run python scripts/generate.py <slug>` and
  `uv run python scripts/verify.py <slug>`, then refresh `tracks.jsonl`/site
  artifacts if the local preview is open.

- Known good sources:
  - IMSA / Al Kamel noticeboard `Timing 3 Sector Map.pdf` and
    `Timing All Sections Map.pdf` for timing sectors + microsectors.
  - HH Timing IMSA docs for loop-pair crosschecks:
    `https://help.hhtiming.com/series-specific-info/imsa/`.
  - Al Kamel WEC circuit maps for slow zones, marshal posts and timing loops, and the
    `23_AnalysisEnduranceWithSections` CSVs for the loop times to check them against:
    `https://fiawec.alkamelsystems.com/`.

### Track surface: the measured geometry (edges, midline, corners, position)
- Use the project skill at `skills/surface-tools/SKILL.md`. Spec and algorithm:
  [docs/GEOMETRY.md](docs/GEOMETRY.md); sources, licences and served frames:
  [docs/SOURCES.md](docs/SOURCES.md).
- OSM has almost no usable track-surface data (no `area:highway=raceway`, no
  `width`), and its centerline is 2-10 m off. The edges are **measured from
  open orthoimagery** (NAIP, or a sharper state programme) and **positioned by
  registration onto USGS 3DEP lidar**, then moved from NAD83(2011) to the atlas
  frame (WGS 84 ~ ITRF2014, epoch 2026.0). Never trace Esri/Google/Bing imagery.
- On a measured layout the **midline replaces the OSM centerline** as geometry
  and lap basis; placed corners take their apex as marker and entry..exit as
  range. Legacy markers are only inputs.
- Opt in with `t.surface()` in `track.py`: imagery and lidar are chosen
  automatically (every covering imagery source is measured and the best
  `CE95 + 4 m x unseen share` wins; lidar = covering surveys, stated accuracy
  first, then newest). Pin `imagery`/`lidar` kwargs only to investigate a source.
- Workflow: `uv run python scripts/measure_surface.py <slug>` (network; caches
  in the gitignored `raw/imagery/` and `raw/lidar/`, writes the committed
  `raw/surface-<layout>.json`), then `generate.py <slug>` (offline) and
  `verify.py <slug>` (must stay green: the position budget must add up).
- Adding an imagery source: an entry in `lib/imagery.SOURCES` with licence,
  stated accuracy, served `frame` and `coverage` box; the frame is then checked
  against lidar on every measurement (`position.imagery_frame_basis`).
- Coverage: US (NAIP + state imagery, 3DEP) and France (IGN BD ORTHO, LiDAR HD;
  RGF93 -> ITRF2014 in lib/datum.py). Mosport and Silverstone have no surface;
  docs/SOURCES.md lists the open programmes to integrate. The LiDAR HD tile
  index is fetched on every measurement, so re-measuring needs the network even
  with every tile cached.
- Accuracy is stated, never claimed: `layout.surface.absolute_accuracy_ce95_m`
  = hypot(reference, registration, datum). Only a tested source (e.g. CT 2023,
  Indiana 2025 spec) gets below ~1 m; untested lidar is assumed 1.0 m CE95 and
  flagged.
- Inspect visually before committing: edges over the imagery at every corner.
  Paved run-off without a painted line, pit merges, bridges and tree shadow
  are the usual failure spots; they show up as `unseen_spans`. Where the edge
  follows the wrong surface while "seen" (Indy's pit-exit merge before T1),
  force a bridge with `t.bridge(side, from, to, note)` and re-measure.
- `measure_surface.py` seeds from `raw/seed-<layout>.geojson` (the OSM
  centerline, written by `generate.py`), never the previous midline.
- The measured curvature is authoritative for a corner's direction. `verify.py`
  warns when the curated direction disagrees (`placement.declared_direction`):
  fix `direction` with a `lap.corner(...)` call in `track.py`, never in `raw/track.json`.
  `placement.marker_offset_m` records how far the input marker was from the apex.
- Corner apex/phases come from a model GT3 lap on the midline
  (`lib/racing.py`, docs/GEOMETRY.md "Racing line and phases"): `apex` is the
  racing-line apex, `geometric_apex` the inside-edge curvature peak,
  `character` kink/high_speed/medium/slow. Corner Complexes contain only
  non-fast corners and span 0.5 s before braking to 0.5 s after full throttle.
- `lib/__init__.py` pins OpenBLAS/OMP to 1 thread (multi-threaded BLAS is
  ~70x slower on a busy machine); import `lib` before numpy in new scripts.
- `surface.unnamed_corners` lists tight curvature peaks no atlas corner claimed:
  usually a missing or mis-numbered corner.

### Facility context: terrain contours & surroundings (display only)
- Full contract, sources, licences and rollout: [docs/CONTEXT.md](docs/CONTEXT.md).
- Opt in per facility with `t.context(margin_m=450, terrain=dict(zoom=14,
  interval_m=5, major_interval_m=25), surroundings=dict(source="osm"))` in
  `track.py`; either `terrain` or `surroundings` may be omitted.
- Network acquisition is separate from generation: `uv run python
  scripts/import_context.py <slug>` fetches Terrarium DEM tiles + an OSM API
  0.6 extract into `tracks/<slug>/raw/context-sources/` (committed). Then
  `generate.py <slug>` (offline, deterministic) writes
  `raw/context/<id>.geojson` and the `context` block of `raw/track.json`;
  `scripts/build_context.py --check --all` verifies byte-identical rebuilds.
- Context is never a surveyed track edge, road grade, lap-timing input or
  surface input. Do not edit sidecars by hand; edit the cached source or
  config and regenerate. Never interpolate across missing elevation tiles —
  generation refuses; no invented geometry; OSM ways only (no relation
  multipolygons).
- `surroundings` is OSM-derived ODbL (share-alike, attribution); the terrain
  layer is separate open elevation data (attribution, not ODbL). Keep the
  licence/attribution fields in metadata intact.
- Preview with the active track overlaid: `uv run python
  scripts/preview_context.py <slug> --out /tmp/oma-context-previews`.

### Lovely-Sim-Racing/lovely-track-data
- Manifest: `https://raw.githubusercontent.com/Lovely-Sim-Racing/lovely-track-data/main/data/manifest.json`
- Per track: `.../main/data/{simId}/{trackId}.json` (the manifest gives the `path`).
- A circuit appears under **multiple sims** (lmu, iracing, f12025, acc...). They
  differ:
  - `lmu/circuit-de-la-sarthe.json` → has turn **numbers**, directions, scale, straights.
  - `f12025/silverstone.json` → **no turn numbers**, names repeat across complexes.
  - `iracing/*` → often names only, `direction: null`.
  - Pick the richest variant per track; `corners_from_lovely` synthesizes
    sequential numbers when the source omits them.
- Everything is **lap fractions [0,1]**: `turn.marker`=apex, `turn.scale`=1–6
  severity, `turn.direction`=0 left / 1 right. `pitentry`/`pitexit` same scale.

### OpenStreetMap / Overpass
- **Use a bbox `highway=raceway` query, not a relation lookup.** Big circuits
  rarely have one clean relation; the Sarthe has none usable (`wikidata=Q270760`
  is not on any OSM relation). Bbox of named ways is the reliable path.
- Overpass request shape that avoids `406 Not Acceptable`: POST/GET with the
  query as a urlencoded `data=` param **and a real User-Agent**. Raw
  `--data-binary @file.ql` without UA gets 406'd.
- Overpass returns an **HTML error page (not JSON)** when overloaded — detect
  `body[:1] not in {[,{}` and retry with backoff + endpoint rotation. See
  `lib/sources.overpass`. Expect to wait through 1–3 "busy" rounds.
- Nominatim is useful to sanity-check a circuit's centroid / osm_id, UA required:
  `https://nominatim.openstreetmap.org/search?q=<circuit>&format=json&extratags=1`

### GitHub (don't bother for full-circuit GeoJSON)
- Code search for `<track> extension:geojson` returns **administrative boundary
  noise** (`le-mans-cantons.geojson` etc.), not circuits. `f1-circuits` repos
  are F1-only (so Bugatti, not the 24h layout). OSM is the real path.
- GitHub **code search requires auth** — use `gh api search/code` (the
  unauthenticated REST endpoint 401s).

## Per-track gotchas

### circuit-de-la-sarthe (Le Mans 24h)
- The **Mulsanne straight (Ligne Droite des Hunaudières) is public road (D338)**,
  only partially tagged `highway=raceway`. Summing the raceway ways gives ~8.1 km
  vs the 13.6 km lap — the missing ~5.5 km is that public-road section. A precise
  full outline needs stitching in the D338 segments (tagged `highway=primary`,
  name "Route de Tours"/"D338"). Documented TODO, not faked.
- **Indianapolis (T11) is not named in OSM** — it's an unnamed segment between
  Mulsanne and Arnage. Keeps its lap-fraction marker; no coordinate yet.
- Lovely has a **typo: "Virage d'Arange"** → OSM "Virage d'Arnage". The fuzzy
  name-join (difflib cutoff 0.82) catches it; 0.85 was too tight (ratio 0.833).
- OSM uses accented names ("Esses de la Forêt", "Bœufs") — `normalize()` strips
  diacritics + connective words ("virage", "courbe", "de/du/des") before matching.

### silverstone (GP)
- Clean: single area, 18/18 corners geo-matched on first pass.
- Lovely repeats names across multi-apex complexes (Maggots×2, Becketts×2,
  Vale×2). Grouped via `complex=` on `lap.corner(...)` calls in `track.py`.
  British circuits mostly use the driver name *as* the official name.

## Matching / normalization rules

- Join key = `normalize(driver or official)` against `normalize(osm_way_name)`.
- `normalize()` (in `lib/osm.py`): NFKD-strip accents, lowercase, drop
  {virage, courbe, chicane, esses, le/la/les/du/de/des/d/s, the}, strip
  non-alphanumerics. Tune here if a track mismatches.
- Infrastructure ways are filtered out by `NON_CORNER` regex (pit, circuit,
  ligne droite, safety car, porsche center, maison blanche, moto, ...).

## Adding a track — checklist

1. `mkdir -p tracks/<slug>/{raw,scripts,layers}`.
2. Write `tracks/<slug>/track.py` (copy a similar track's): slug, name, aka,
   country, wikidata, location centroid, `lovely` map, `osm` bbox, layouts.
3. `python scripts/import.py <slug>` → fills `raw/`.
4. `python scripts/generate.py <slug>` → check the "matched N/M" line.
5. For unmatched / repeated / official names, append `lap.corner(...)` calls
   (keyed by layout id → corner number) to `track.py`, regenerate.
6. Validate against `schema/track.schema.json`. Update the track README.
