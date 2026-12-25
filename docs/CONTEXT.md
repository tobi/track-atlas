# Facility context: terrain contours & mapped surroundings

A quiet technical drawing behind the racing line. Whole-lap scale reads hills
from sparse major contour lines plus only prominent roads/buildings/grandstands;
corner scale shows local infrastructure (all contours, service roads, paths,
barriers, runoff, small buildings) without competing with telemetry.

**Context is display-only.** It is never a surveyed track edge, never a road
grade, and never an input to lap timing, corner fractions, surface geometry or
anything a racing-line model uses. Two layers, each independently optional:

| layer | kind | content |
|---|---|---|
| `terrain` | `terrain_contours` | real contour LineStrings from open elevation data: `elevation_m`, `class` major/minor, documented interval and vertical datum |
| `surroundings` | `surroundings` | mapped facility surroundings from OpenStreetMap: pit/service/access roads, paths, alternate tarmac, barriers, kerbs, buildings, grandstands, runoff, parking |

A track without a `context` block is valid, and a context may carry either
layer or neither. There is no styling in the data.

## Files and discovery

Per facility (shared by every layout of that facility):

```
tracks/<slug>/raw/context/terrain.geojson        versioned GeoJSON sidecar
tracks/<slug>/raw/context/surroundings.geojson   versioned GeoJSON sidecar
tracks/<slug>/raw/context-sources/               cached network sources (committed)
  terrain-manifest.json + terrain/<zoom>/<x>_<y>.png
  osm-surroundings.json
```

`raw/track.json` (and therefore every line of `tracks.jsonl`) carries the
optional `context` block — a small reference per layer, **no bulk geometry**:

```jsonc
"context": {
  "frame": "EPSG:4326",
  "margin_m": 450,
  "bounds": [5.953228, 50.423633, 5.983902, 50.450304],   // [w, s, e, n]
  "layers": [
    {
      "id": "terrain", "kind": "terrain_contours",
      "file": "context/terrain.geojson",                   // relative to raw/
      "version": 1,
      "bounds": [5.953228, 50.423633, 5.983902, 50.450304],
      "feature_count": 82,
      "feature_classes": { "major": "...", "minor": "..." },
      "units": { "elevation_m": "m", "coordinates": "degrees [lon, lat] (EPSG:4326)" },
      "contour_interval_m": { "minor": 5, "major": 25 },
      "vertical_datum": "EVRS2000 / EVRF2000 orthometric heights (EU-DEM v1.1, ETRS89 horizontal)",
      "horizontal_datum": "WGS 84 (atlas frame, EPSG:4326)",
      "resolution_note": "...", "vertical_accuracy_note": "...",
      "coverage": "...", "overview_rule": "...", "simplification_m": 1.5,
      "source": { "name": "...", "product": "...", "url": "...", "accessed": "2026-12-24",
                  "version": "...", "license": "...", "attribution": "...", "redistribution": "..." }
    },
    { "id": "surroundings", "kind": "surroundings", "file": "context/surroundings.geojson", ... }
  ]
}
```

The same metadata is repeated inside the sidecar's top-level `metadata`; the
sidecar is self-describing when copied out of the repo.

### Sidecar GeoJSON schema

`track-atlas.context.layer.v1`. Plain GeoJSON `FeatureCollection` with foreign
members:

```jsonc
{
  "type": "FeatureCollection",
  "schema": "track-atlas.context.layer.v1",
  "version": 1,
  "id": "terrain",
  "kind": "terrain_contours",
  "track": "spa-francorchamps",
  "crs": "EPSG:4326",
  "bounds": [w, s, e, n],
  "metadata": { /* the layer metadata described above */ },
  "features": [
    { "type": "Feature",
      "properties": { "class": "major", "elevation_m": 450, "overview": true },
      "geometry": { "type": "LineString", "coordinates": [[lon, lat], ...] } }
  ]
}
```

- **Coordinates** are `[longitude, latitude]` in the atlas frame (WGS 84 ≈
  ITRF2014 epoch 2026.0, EPSG:4326), rounded to 6 decimals (≈ 0.11 m).
- **Bounds** are the union of every layout outline of the facility plus
  `margin_m` (default 450 m), rounded outward to 1e-6°. Every feature is
  clipped to these bounds, so every coordinate lies inside them.
- **Simplification**: lines/polygons simplified in local metres (terrain 1.5 m,
  surroundings 0.75 m) before rounding; documented per layer in
  `simplification_m`.
- **Stable feature classes** (`properties.class`; never rename):

| layer | class | geometry | meaning |
|---|---|---|---|
| terrain | `major` | LineString | contour at a multiple of `major_interval_m`; `overview: true` |
| terrain | `minor` | LineString | contour at any other multiple of `interval_m`; `overview: false` |
| surroundings | `pit_lane` | LineString | mapped pit lane / pit exit / support pit lane |
| surroundings | `service_road` | LineString | `highway=service` (paddock, venue service roads) |
| surroundings | `access_road` | LineString | `highway=motorway…residential` public/venue access road |
| surroundings | `path` | LineString | `track`, `path`, `footway`, `steps`, `cycleway`, `pedestrian`, `bridleway` |
| surroundings | `alternate_track` | LineString | other mapped `highway=raceway` (kart track, alternate layout) not on the active layouts |
| surroundings | `barrier` | LineString | wall, fence, hedge, guard rail, retaining wall, gate (`subtype`); never kerbs |
| surroundings | `kerb` | LineString | mapped OSM `barrier=kerb`; detail-only, never a barrier (`overview: false`) |
| surroundings | `building` | Polygon | mapped building footprint (`subtype` = OSM `building`, `name`, `area_m2`) |
| surroundings | `grandstand` | Polygon | `building=grandstand`, `leisure=bleachers/stadium` or `amenity=grandstand` |
| surroundings | `runoff` | Polygon | mapped `natural=sand|shingle` area within 80 m of the active lap (`subtype`) |
| surroundings | `parking` | Polygon | mapped `amenity=parking` area |

- **Overview vs detail** is carried per feature as `properties.overview`:
  - terrain: `major` = overview, `minor` = corner-scale detail;
  - surroundings: `overview = true` for `access_road`, `pit_lane`,
    `alternate_track`, `grandstand`, and `building` with `area_m2 >= 800`; all
    other surrounding features are corner-scale detail (`overview = false`).
    Kerbs are their own stable class `kerb` (not `barrier`), always
    `overview = false`: they sit on the racing line at corner scale and must
    not read as barriers at lap scale.

  Consumers draw `overview === true` at whole-lap scale, everything at corner
  scale, or filter by `class`. Exact rules are repeated in each layer's
  `overview_rule`.

## Sources, licences and accuracy limits

### Terrain — Mapzen Terrain Tiles (Terrarium), AWS Open Data

- **Product**: Terrarium PNG tiles (`(R*256 + G + B/256) - 32768` metres) at
  zoom 14, served from `https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png`
  (AWS Registry of Open Data, managed by Mapzen/Tilezen). The tile HTTP header
  `x-amz-meta-x-imagery-sources` names the contributing DEM tiles; the manifest
  records it per tile.
- **Pilot 1 — Spa-Francorchamps**: 9 tiles, source `eudem_dem_5deg_n50e005.tif`
  = **EU-DEM v1.1** (Copernicus / European Environment Agency; ≈25–30 m grid,
  ETRS89 horizontal, orthometric heights in **EVRS2000** (geoid EGG08); EU-DEM is a
  *surface* model — canopy and large roofs appear as relief; stated vertical
  accuracy is poor, RMSE up to ~7 m). Accessed 2026-12-24.
- **Pilot 2 — Road Atlanta**: 2 tiles, sources `imgn35w084_13.tif` and
  `ned19_n34x25_w084x00_ga_lanierlake_2010.tif` = **USGS 3DEP / NED**
  (public domain; 1/3 arc-second ≈10 m bare-earth DEM, local high-resolution
  NED project tile where present; **NAVD88** orthometric heights, NAD83(2011)
  horizontal; specification vertical RMSEz on the order of 1–2 m). Accessed
  2026-12-24.
- **All circuits**: each layer names its own contributing DEM, vertical datum,
  accuracy note and attribution; read them from the layer, not from this list.
  Beyond the two above the atlas uses SRTM (~30 m surface model), GMTED2010,
  ETOPO1, the UK Environment Agency LIDAR DTM, Austria's DGM and Canada's CDEM
  (`DEM_FAMILIES` in `scripts/lib/context.py`, attribution wording from the
  [Tilezen attribution list](https://github.com/tilezen/joerd/blob/master/docs/attribution.md)).
  An unknown source fails the build. Coarse sources on flat ground give noisy
  contours; treat them as a sketch.
- **Floor**: `terrain=dict(min_elevation_m=...)` in `track.py` leaves out
  contours below that level (sea floor and water noise on coastal circuits).
- **Tile grid**: Web-Mercator zoom 14 pixels are ≈6.8 m at 50°N and ≈8.0 m at
  34°N; that is not new source resolution — the underlying DEM resolution in
  `resolution_note` is authoritative. Contours are extracted on a ~8 m
  lon/lat sample grid and simplified to 1.5 m.
- **Licence / attribution / redistribution**: open data with attribution.
  Required attribution lines (also embedded per layer):
  - Europe: `Europe terrain data produced using Copernicus data and information
    funded by the European Union - EU-DEM layers.`
  - US: `United States 3DEP (formerly NED) terrain data courtesy of the U.S.
    Geological Survey.`
  - `Terrain Tiles by Mapzen/Tilezen on AWS Open Data.`
  Licence terms: EU-DEM / Copernicus data is free to use, share and adapt with
  attribution (Copernicus data policy); USGS 3DEP/NED is U.S. public domain
  (credit requested); Mapzen/Tilezen asks for the attribution above. Derived
  contour geometry may be redistributed with that attribution. It is **not**
  derived from OpenStreetMap and is **not** under ODbL share-alike.
- **Limits**: hills context only — never elevation for road grade, lap
  profile, vehicle dynamics or any surveyed claim. DSM canopy/roof artefacts
  and source error apply. Missing tiles are never interpolated: generation
  fails if a required tile is absent.

### Surroundings — OpenStreetMap (ODbL 1.0)

- **Acquisition**: `https://api.openstreetmap.org/api/0.6/map?bbox=w,s,e,n`
  over the context bounds; OSM API 0.6 returns all ways intersecting the box.
  The compact cached extract keeps the relevant ways (`highway`, `building`,
  `leisure`, `amenity`, `barrier`, `natural=sand|shingle` and a few tag keys)
  with geometry and the ways' tags.
- **Pilot snapshots**: Spa-Francorchamps 966 ways, OSM base timestamp
  2026-11-20T23:44:44Z, fetched 2026-12-24. Road Atlanta 281 ways, base
  timestamp 2026-05-10T08:34:23Z, fetched 2026-12-24.
- **Licence / attribution / redistribution**: **ODbL 1.0** (share-alike),
  attribution `© OpenStreetMap contributors` (https://www.openstreetmap.org/copyright).
  The surroundings sidecar is a Derivative Database under ODbL. **ODbL
  separation**: OSM-derived surroundings carry ODbL and share-alike; the
  terrain layer carries its own open-data attribution/licence as above and is
  not share-alike. A consumer redistributing the surroundings (or a derivative
  database including them) must keep ODbL and attribution.
- **Limits / no invented geometry**: only mapped OSM ways are included; nothing
  is invented or inferred across gaps. OSM relation/multipolygon outlines are
  not assembled (ways only) and unclosed area ways are skipped. `runoff` exists
  only where OSM maps a sand/gravel area within 80 m of the active lap (gravel
  traps are often unmapped). `pit_lane` is recognised by name (`pit lane`,
  `pitlane`, `support pit`, `voie des stands`, …) on `highway=raceway|service`.
  Active-lap raceway ways are suppressed: raceway ways whose geometry matches
  the active layout outline (≥50 % of vertices within 8 m) are skipped so the
  active track is never duplicated as a road; remaining raceways become
  `alternate_track` (kart track, alternate layout). On street circuits the lap
  runs on public roads: stretches of 30 m or more of a road or path within 6 m
  of a layout outline are cut out (crossings stay whole), and any road piece
  with most of its vertices within 5 m is dropped. Ways are clipped to the
  bounds; simplification is 0.75 m. Requests the OSM API refuses as too large
  are split into quarters.

## Acquisition vs deterministic generation

Network and generation are separate; CI and generation are offline:

```sh
# network: fetch OSM extract + terrain tiles into raw/context-sources/
uv run --frozen python scripts/import_context.py spa-francorchamps road-atlanta

# offline deterministic: raw/context-sources -> raw/context/*.geojson + track.json context block
uv run --frozen python scripts/build_context.py spa-francorchamps road-atlanta
# (generate.py also calls the same deterministic builder for every track with t.context)

# check byte-identical deterministic rebuild (CI gate)
uv run --frozen python scripts/build_context.py --check --all

# previews (SVG + PNG) with the active track overlaid
uv run --frozen python scripts/preview_context.py spa-francorchamps road-atlanta \
    --out /tmp/oma-context-previews
```

No proprietary basemaps or paid services are used. The import step only talks
to `api.openstreetmap.org` and the AWS Open Data terrain-tile bucket.

### Verification gates

`scripts/verify.py` validates every track's `context` block against the
Pydantic models in `scripts/lib/models.py` and against the sidecar files:

- schema/version/id/kind/track/bounds consistency between `track.json` and each
  sidecar; feature_count; declared source/licence/attribution fields;
- bounded, finite, valid geometry (LineString ≥2 pts; Polygon closed and valid);
- alignment: every layout outline lies inside the declared bounds; context is
  clipped to those bounds; surroundings must have features near the layout and
  no road/pit/path line may duplicate the active track (>50 % of vertices
  within 5 m of a layout outline is an error);
- terrain class/elevation invariants: `elevation_m` on the minor interval and
  `class=major` iff a multiple of the major interval; `overview` flag matches
  the class;
- missing context or an empty `layers` list is valid (both layers independent).

Additional CI gates (in `nix/checks.nix` and the justfile, running offline):
deterministic rebuild (`build_context.py --check --all`), unit tests
(`tests/context`), and a release-archive check that the zip carries the
sidecars under `context/<slug>_<layer>.geojson`.

## Rollout to other facilities

1. Add `t.context(...)` to `tracks/<slug>/track.py` (normally at the end):
   ```python
   t.context(
       margin_m=450,
       terrain=dict(zoom=14, interval_m=5, major_interval_m=25),
       surroundings=dict(source="osm"),
   )
   ```
   Either `terrain` or `surroundings` may be omitted (the layer is then absent).
   Omit `t.context` entirely for a facility without context.
2. Run `uv run --frozen python scripts/import_context.py <slug>` on a machine
   with network; commit the new `raw/context-sources/` cache and the generated
   `raw/context/*.geojson`, `raw/track.json`, `tracks.jsonl`.
3. Run `generate.py <slug>`, `verify.py <slug>`, then the repo gates
   (`just verify`, or `nix flake check`).

Terrarium tiles are global, so terrain works for any circuit where their
coverage exists and the licence/attribution is kept; if a required tile is
missing, generation refuses rather than interpolating. Larger or multi-layout
facilities only widen the bounds (all layout outlines union + margin). For
higher-resolution or national DEMs, add a source adapter to
`scripts/lib/context.py` with the same sidecar contract and record its
resolution, vertical datum, accuracy, licence and attribution in metadata.
Facilities outside OSM coverage would simply omit `surroundings`.

## Consumption example

`tracks.jsonl` / `track.json` gives the optional references and metadata; the
consumer fetches the sidecar relative to the track directory (in the repo:
`tracks/<slug>/raw/<file>`; in the release zip: `context/<slug>_<layer>.geojson`):

```js
// Node/browser: from tracks.jsonl (one JSON object per line)
const track = lines.map(JSON.parse).find((t) => t.slug === "spa-francorchamps");
const layer = track?.context?.layers.find((l) => l.id === "surroundings");
if (layer) {
  const url = `context/${track.slug}_${layer.id}.geojson`;   // release zip path
  const gj = await (await fetch(url)).json();
  // whole-lap scale: only prominent context; corner scale: everything
  const atLapScale = gj.features.filter((f) => f.properties.overview);
  const atCornerScale = gj.features;
  // styling is the consumer's choice; the data carries classes, not colours
  for (const f of atCornerScale) {
    const cls = f.properties.class;            // e.g. "building", "barrier", "contour"
    const elev = f.properties.elevation_m;     // terrain only
  }
}
```

Python:

```python
import json, pathlib
track = next(json.loads(l) for l in open("tracks.jsonl") if json.loads(l)["slug"] == "road-atlanta")
for layer in (track.get("context") or {}).get("layers", []):
    gj = json.loads((pathlib.Path("tracks") / track["slug"] / "raw" / layer["file"]).read_text())
    print(layer["id"], layer["kind"], len(gj["features"]), gj["metadata"]["source"]["license"])
```

Context must be rendered behind the racing line/telemetry, quiet and
low-contrast; it never replaces surveyed track geometry.
