"""Facility context sidecars: terrain contours and mapped surroundings.

Display context only (docs/CONTEXT.md): never a surveyed track edge, never a
road grade, never input to lap timing, corner fractions or surface geometry.

Two independently optional vector layers, stored as compact, versioned GeoJSON
sidecars per facility under tracks/<slug>/raw/context/ and shared across every
layout of that facility:

  terrain       contour LineStrings from open elevation data
  surroundings  mapped roads, pit lanes, barriers, buildings, grandstands,
                runoff and parking from OpenStreetMap (ODbL, separate licence)

Network acquisition lives in scripts/import_context.py (cached under
raw/context-sources/); everything here is deterministic and offline.
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any

import numpy as np
from shapely.geometry import LineString, MultiLineString, MultiPolygon, Point, Polygon, box
from shapely.ops import unary_union
from shapely.ops import transform as shp_transform

LAYER_SCHEMA = "track-atlas.context.layer.v1"
SOURCE_SCHEMA_OSM = "track-atlas.context.source.osm.v1"
SOURCE_SCHEMA_TERRAIN = "track-atlas.context.source.terrain.v1"
MARGIN_DEFAULT_M = 450.0

TERRAIN_DEFAULTS = dict(zoom=14, interval_m=5, major_interval_m=25, sample_m=8.0, simplify_m=1.5)
SURROUNDINGS_DEFAULTS = dict(simplify_m=0.75)

OVERVIEW_BUILDING_AREA_M2 = 800.0
RUNOFF_NEAR_TRACK_M = 80.0
ON_TRACK_ROAD_M = 6.0       # roads this close to a layout outline are the track itself
ON_TRACK_ROAD_MIN_M = 30.0  # shorter shared stretches are crossings, not duplicates

# Stable feature classes (do not rename; clients filter on properties.class).
SURROUNDINGS_CLASSES = {
    "pit_lane": "Mapped pit lane, pit exit or support pit lane (LineString).",
    "service_road": "Venue service and paddock road, highway=service (LineString).",
    "access_road": "Public or venue access road, highway=motorway..residential (LineString).",
    "path": "Mapped track, path, footway, steps or cycleway (LineString).",
    "alternate_track": "Other mapped raceway (kart track, alternate layout) not part of the active layouts (LineString).",
    "barrier": "Mapped wall, fence, hedge, guard rail, gate or retaining wall (LineString).",
    "kerb": "Mapped kerb (barrier=kerb); detail-only, never a barrier (LineString; properties.overview = false).",
    "building": "Mapped building footprint (Polygon); properties.subtype = OSM building value.",
    "grandstand": "Mapped grandstand or bleachers footprint (Polygon).",
    "runoff": "Mapped sand/gravel area within 80 m of the active lap (Polygon); runoff only where mapped.",
    "parking": "Mapped parking area (Polygon).",
}
TERRAIN_CLASSES = {
    "major": "Index contour every major interval, overview scale (properties.overview = true).",
    "minor": "Intermediate contour every minor interval, corner-scale detail (properties.overview = false).",
}

ACCESS_HIGHWAYS = {"motorway", "trunk", "primary", "secondary", "tertiary", "unclassified", "residential"}
PATH_HIGHWAYS = {"track", "path", "footway", "steps", "cycleway", "pedestrian", "bridleway"}
BARRIER_TYPES = {"wall", "fence", "hedge", "guard_rail", "retaining_wall", "gate"}
KERB_TYPES = {"kerb"}
PIT_RE = re.compile(r"(pit\s*lane|pitlane|pit\s*exit|pit\s*entry|support\s*pit|pit\s*box|"
                    r"voie des stands|sortie des stands|stands exit|pit\s*road)", re.I)


# ---------------------------------------------------------------------------
# small geometry helpers (local equirectangular metres for length/area/tolerance)
# ---------------------------------------------------------------------------
class LocalProjector:
    """Equirectangular local projection around lat0 (adequate for a few km)."""

    def __init__(self, lat0: float):
        self.k = math.cos(math.radians(lat0)) * 111320.0
        self.m = 111320.0

    def xy(self, lon: float, lat: float) -> tuple[float, float]:
        return lon * self.k, lat * self.m

    def lonlat(self, x: float, y: float) -> tuple[float, float]:
        return x / self.k, y / self.m

    def to_xy_geom(self, geom):
        return shp_transform(lambda x, y, z=None: (x * self.k, y * self.m), geom)

    def to_lonlat_geom(self, geom):
        k, m = self.k, self.m
        return shp_transform(lambda x, y, z=None: (x / k, y / m), geom)


def _round_pt(lon: float, lat: float, nd: int = 6) -> list[float]:
    return [round(float(lon), nd), round(float(lat), nd)]


def _clean_coords(coords, nd: int = 6) -> list[list[float]]:
    out: list[list[float]] = []
    for c in coords:
        p = _round_pt(c[0], c[1], nd)
        if not out or out[-1] != p:
            out.append(p)
    return out


def _outline_coords(raw: Path, layout_id: str) -> list[list[float]]:
    p = raw / "layers" / f"{layout_id}.geojson"
    if not p.exists():
        raise FileNotFoundError(f"layout outline missing (run generate.py first): {p}")
    gj = json.loads(p.read_text())
    f = next((f for f in gj.get("features", []) if f.get("properties", {}).get("role") == "outline"), None)
    if not f:
        raise ValueError(f"no outline feature in {p}")
    return f["geometry"]["coordinates"]


def facility_bounds(raw: Path, layout_ids: list[str], margin_m: float) -> list[float]:
    """Union of every layout outline + margin_m, rounded outward to 1e-6 deg."""
    lons: list[float] = []
    lats: list[float] = []
    for lid in layout_ids:
        for lon, lat in _outline_coords(raw, lid):
            lons.append(lon)
            lats.append(lat)
    w, e, s, n = min(lons), max(lons), min(lats), max(lats)
    lat_mid = (s + n) / 2.0
    dlat = margin_m / 111320.0
    dlon = margin_m / (111320.0 * max(0.1, math.cos(math.radians(lat_mid))))
    w, s, e, n = w - dlon, s - dlat, e + dlon, n + dlat
    return [math.floor(w * 1e6) / 1e6, math.floor(s * 1e6) / 1e6,
            math.ceil(e * 1e6) / 1e6, math.ceil(n * 1e6) / 1e6]


def _geom_parts(geom) -> list:
    """Flatten clipping output into simple LineString / Polygon parts."""
    if geom is None or geom.is_empty:
        return []
    if isinstance(geom, (LineString, Polygon)):
        return [geom]
    if isinstance(geom, (MultiLineString, MultiPolygon)):
        return list(geom.geoms)
    if hasattr(geom, "geoms"):
        out = []
        for g in geom.geoms:
            out.extend(_geom_parts(g))
        return out
    return []


# ---------------------------------------------------------------------------
# terrain contours: Terrarium PNG tiles -> marching squares
# ---------------------------------------------------------------------------
TERRARIUM_URL = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"
TERRAIN_ATTRIBUTION_COMMON = ("Terrain Tiles by Mapzen/Tilezen on AWS Open Data "
                              "(https://registry.opendata.aws/terrain-tiles/).")
EU_DEM_ATTRIBUTION = ("Europe terrain data produced using Copernicus data and information funded by the European Union "
                      "- EU-DEM layers.")
US_3DEP_ATTRIBUTION = "United States 3DEP (formerly NED) terrain data courtesy of the U.S. Geological Survey."


USGS = "courtesy of the U.S. Geological Survey."
US_LAND = ("NAVD88 orthometric heights (USGS 3DEP, NAD83(2011) horizontal)",
           "USGS 3DEP 10 m (1/3 arc-second) bare-earth DEM; 3DEP specification vertical RMSEz is on the order of "
           "1-2 m. Contours are hills context, not survey elevations.",
           "USGS 3DEP 1/3 arc-second (~10 m) bare-earth DEM", US_3DEP_ATTRIBUTION)
# Keyed on the folder of each tile's x-amz-meta-x-imagery-sources entry:
# (vertical datum, accuracy note, native product, required attribution)
DEM_FAMILIES = {
    "eudem": ("EVRS2000 orthometric heights (EU-DEM v1.1; ETRS89 horizontal, geoid EGG08)",
              "EU-DEM v1.1 (25-30 m grid, surface model) has poor stated vertical accuracy (RMSE up to ~7 m) and is "
              "a DSM: canopy and large roofs appear as relief. Contours are hills context, not survey elevations.",
              "EU-DEM v1.1 ~30 m DSM", EU_DEM_ATTRIBUTION),
    "ned": US_LAND,
    "ned13": US_LAND,
    "srtm": ("EGM96 orthometric heights (SRTM)",
             "SRTM (~30 m grid, radar surface model) is accurate to several metres at best: canopy, roofs and noise "
             "appear as relief, above all on flat ground. Contours are hills context, not survey elevations.",
             "SRTM ~30 m DSM", "SRTM terrain data " + USGS),
    "gmted": ("mean sea level (GMTED2010)",
              "GMTED2010 (~230 m grid at best) only shows broad relief.",
              "GMTED2010 global DEM", "GMTED2010 terrain data " + USGS),
    "etopo1": ("mean sea level (ETOPO1)",
               "ETOPO1 (~1.8 km grid, includes sea floor) only shows very broad relief.",
               "ETOPO1 global relief", "Global ETOPO1 terrain data: U.S. National Oceanic and Atmospheric "
               "Administration (DOC/NOAA/NESDIS/NCEI)."),
    "uk_lidar": ("Ordnance Datum Newlyn (Environment Agency LIDAR)",
                 "Environment Agency LIDAR composite terrain model (2 m source). Contours are context, not survey data.",
                 "Environment Agency LIDAR DTM 2 m",
                 "United Kingdom terrain data \u00a9 Environment Agency copyright and/or database right 2015. "
                 "All rights reserved."),
    "austria": ("Austrian national height datum, as delivered",
                "Austrian national terrain model (10 m source). Contours are context, not survey elevations.",
                "DGM Austria 10 m", "Austria terrain data \u00a9 offene Daten \u00d6sterreichs - Digitales "
                "Gel\u00e4ndemodell (DGM) \u00d6sterreich (CC BY 3.0 AT)."),
    "nrcan_cdem": ("Canadian Geodetic Vertical Datum, as delivered (CDEM)",
                   "Canadian Digital Elevation Model (~20 m source); accuracy varies by area. Contours are context.",
                   "NRCan CDEM", "Contains information licensed under the Open Government Licence - Canada."),
}


def _dem_family(source_name: str) -> str:
    folder = source_name.split("/")[0]
    if folder in DEM_FAMILIES:
        return folder
    name = source_name.split("/")[-1].lower()  # bare file names
    for key, family in (("eudem", "eudem"), ("etopo1", "etopo1"), ("gmted", "gmted"), ("imgn", "ned13"),
                        ("ned", "ned")):
        if key in name:
            return family
    raise ValueError(f"unknown elevation source {source_name!r}: add its datum and attribution to DEM_FAMILIES")


def _tile_pixel(lon: float, lat: float, z: int) -> tuple[float, float]:
    size = 256.0 * (2 ** z)
    px = (lon + 180.0) / 360.0 * size
    lat_r = math.radians(lat)
    py = (1.0 - math.asinh(math.tan(lat_r)) / math.pi) / 2.0 * size
    return px, py


def tile_range(z: int, bounds: list[float]) -> tuple[int, int, int, int]:
    """Tile x0..x1, y0..y1 covering the bounds (inclusive)."""
    w, s, e, n = bounds
    xw, yn = _tile_pixel(w, n, z)   # north -> smaller web-mercator y
    xe, ys = _tile_pixel(e, s, z)   # south -> larger y
    return (int(math.floor(xw / 256.0)), int(math.floor(yn / 256.0)),
            int(math.floor(xe / 256.0)), int(math.floor(ys / 256.0)))


def load_terrain_manifest(raw: Path) -> dict:
    p = raw / "context-sources" / "terrain-manifest.json"
    if not p.exists():
        raise FileNotFoundError(f"terrain source missing: {p} (run scripts/import_context.py)")
    return json.loads(p.read_text())


def _terrarium_tiles(raw: Path, manifest: dict, z: int, bounds: list[float]) -> tuple[np.ndarray, int, int]:
    from PIL import Image

    tx0, ty0, tx1, ty1 = tile_range(z, bounds)
    tiles = {(t["x"], t["y"]): t for t in manifest.get("tiles", [])}
    missing: list[str] = []
    arr = np.zeros(((ty1 - ty0 + 1) * 256, (tx1 - tx0 + 1) * 256), dtype=np.float64)
    for ty in range(ty0, ty1 + 1):
        for tx in range(tx0, tx1 + 1):
            t = tiles.get((tx, ty))
            f = raw / "context-sources" / "terrain" / str(z) / (t["file"] if t else f"{tx}_{ty}.png")
            if not t or not f.exists():
                missing.append(f"{z}/{tx}/{ty}")
                continue
            img = np.asarray(Image.open(f).convert("RGB"), dtype=np.float64)
            if img.shape != (256, 256, 3):
                raise ValueError(f"unexpected terrarium tile shape {img.shape} in {f}")
            elev = (img[:, :, 0] * 256.0 + img[:, :, 1] + img[:, :, 2] / 256.0) - 32768.0
            oy, ox = (ty - ty0) * 256, (tx - tx0) * 256
            arr[oy:oy + 256, ox:ox + 256] = elev
    if missing:
        raise ValueError("terrain coverage incomplete, refusing to interpolate across missing tile(s): "
                         + ", ".join(missing))
    return arr, tx0, ty0


def _sample_terrain(raw: Path, manifest: dict, cfg: dict, bounds: list[float]):
    z = int(manifest.get("zoom", cfg.get("zoom", 14)))
    if "zoom" in cfg and int(cfg["zoom"]) != z:
        raise ValueError(f"terrain manifest zoom {z} != track.py zoom {cfg['zoom']} (re-run import_context.py)")
    tiles, tx0, ty0 = _terrarium_tiles(raw, manifest, z, bounds)
    th, tw = tiles.shape
    w, s, e, n = bounds
    lat_mid = (s + n) / 2.0
    width_m = (e - w) * 111320.0 * math.cos(math.radians(lat_mid))
    height_m = (n - s) * 111320.0
    sample_m = float(cfg.get("sample_m", TERRAIN_DEFAULTS["sample_m"]))
    nx = max(2, int(round(width_m / sample_m)) + 1)
    ny = max(2, int(round(height_m / sample_m)) + 1)
    lons = np.linspace(w, e, nx)
    lats = np.linspace(s, n, ny)
    lon_g, lat_g = np.meshgrid(lons, lats)

    # Web-Mercator pixel coordinates of every sample point (pixel centers at +0.5).
    size = 256.0 * (2 ** z)
    px = (lon_g + 180.0) / 360.0 * size - tx0 * 256.0 - 0.5
    py = (1.0 - np.arcsinh(np.tan(np.radians(lat_g))) / math.pi) / 2.0 * size - ty0 * 256.0 - 0.5
    if px.min() < -0.5 or py.min() < -0.5 or px.max() > tw - 0.5 or py.max() > th - 0.5:
        raise ValueError("terrain sample grid falls outside the cached tiles (coverage gap; re-run import_context.py)")
    x = np.clip(px, 0.0, tw - 1.000001)
    y = np.clip(py, 0.0, th - 1.000001)
    x0 = np.floor(x).astype(int)
    y0 = np.floor(y).astype(int)
    fx = x - x0
    fy = y - y0
    z00 = tiles[y0, x0]
    z10 = tiles[y0, x0 + 1]
    z01 = tiles[y0 + 1, x0]
    z11 = tiles[y0 + 1, x0 + 1]
    z = (z00 * (1 - fx) * (1 - fy) + z10 * fx * (1 - fy) + z01 * (1 - fx) * fy + z11 * fx * fy)
    return lons, lats, z


def _contour_segments(z: np.ndarray, level: float):
    """Marching squares on a regular grid; returns list of (edge_key, edge_key).

    Node (j, i) is at row j (y increasing), column i (x increasing). Edge keys:
    ('h', j, i) is the horizontal edge (j,i)-(j,i+1); ('v', j, i) the vertical
    edge (j,i)-(j+1,i). Keys are canonical so neighbouring cells agree exactly.
    """
    hi = z > level
    c0 = hi[:-1, :-1]   # bottom-left  (j, i)
    c1 = hi[:-1, 1:]    # bottom-right (j, i+1)
    c2 = hi[1:, 1:]     # top-right    (j+1, i+1)
    c3 = hi[1:, :-1]    # top-left     (j+1, i)
    idx = (c0.astype(np.uint8) | (c1.astype(np.uint8) << 1)
           | (c2.astype(np.uint8) << 2) | (c3.astype(np.uint8) << 3))
    js, is_ = np.nonzero((idx != 0) & (idx != 15))
    segs: list[tuple[tuple, tuple]] = []
    table = {
        1: [(3, 0)], 2: [(0, 1)], 3: [(3, 1)], 4: [(1, 2)], 6: [(0, 2)], 7: [(3, 2)],
        8: [(2, 3)], 9: [(0, 2)], 11: [(1, 2)], 12: [(1, 3)], 13: [(0, 1)], 14: [(3, 0)],
    }
    for j, i in zip(js.tolist(), is_.tolist()):
        case = int(idx[j, i])
        edges = {
            0: ("h", j, i),          # bottom: (j,i)-(j,i+1)
            1: ("v", j, i + 1),      # right: (j,i+1)-(j+1,i+1)
            2: ("h", j + 1, i),      # top: (j+1,i)-(j+1,i+1)
            3: ("v", j, i),          # left: (j,i)-(j+1,i)
        }
        if case in (5, 10):
            center = (z[j, i] + z[j, i + 1] + z[j + 1, i + 1] + z[j + 1, i]) / 4.0
            center_hi = center > level
            if case == 5:   # high: BL (0) + TR (2)
                pairs = [(0, 1), (2, 3)] if center_hi else [(3, 0), (1, 2)]
            else:           # case 10: high BR (1) + TL (3)
                pairs = [(0, 3), (1, 2)] if center_hi else [(0, 1), (2, 3)]
        else:
            pairs = table[case]
        for a, b in pairs:
            segs.append((edges[a], edges[b]))
    return segs


def _edge_coord(key, xs, ys, z, level: float):
    kind, j, i = key
    if kind == "h":
        v0, v1 = z[j, i], z[j, i + 1]
        t = 0.0 if v1 == v0 else (level - v0) / (v1 - v0)
        t = min(1.0, max(0.0, float(t)))
        return float(xs[i] + t * (xs[i + 1] - xs[i])), float(ys[j])
    v0, v1 = z[j, i], z[j + 1, i]
    t = 0.0 if v1 == v0 else (level - v0) / (v1 - v0)
    t = min(1.0, max(0.0, float(t)))
    return float(xs[i]), float(ys[j] + t * (ys[j + 1] - ys[j]))


def _chain_segments(segs: list[tuple]) -> list[list[tuple]]:
    """Link marching-squares segments (by shared edge key) into polylines of keys."""
    adj: dict[tuple, list[tuple]] = {}
    for a, b in segs:
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    visited: set[tuple] = set()
    chains: list[list[tuple]] = []

    def walk(start: tuple) -> list[tuple]:
        chain = [start]
        prev = None
        cur = start
        while True:
            nxts = [n for n in adj.get(cur, []) if n != prev]
            if not nxts:
                break
            nxt = nxts[0]
            if nxt == start:
                chain.append(nxt)
                break
            if nxt in visited and len(chain) > 2:
                break
            visited.add(nxt)
            chain.append(nxt)
            prev, cur = cur, nxt
        return chain

    # open chains first (boundary ends), then closed loops
    for key, ns in adj.items():
        if len(ns) == 1 and key not in visited:
            visited.add(key)
            chains.append(walk(key))
    for key in adj:
        if key not in visited:
            visited.add(key)
            chains.append(walk(key))
    return chains


def _simplify_line(coords: list[tuple[float, float]], proj: LocalProjector, tol_m: float):
    if len(coords) < 2:
        return None
    if tol_m <= 0:
        out = _clean_coords(coords)
        return out if len(out) >= 2 else None
    ls = LineString([proj.xy(lon, lat) for lon, lat in coords]).simplify(tol_m, preserve_topology=False)
    if ls.is_empty or ls.geom_type != "LineString":
        return None
    pts = [proj.lonlat(x, y) for x, y in ls.coords]
    out = _clean_coords(pts)
    return out if len(out) >= 2 else None


def _terrain_layer(raw: Path, slug: str, cfg: dict, bounds: list[float]):
    manifest = load_terrain_manifest(raw)
    interval = int(cfg.get("interval_m", TERRAIN_DEFAULTS["interval_m"]))
    major = int(cfg.get("major_interval_m", TERRAIN_DEFAULTS["major_interval_m"]))
    if interval <= 0 or major <= 0 or major % interval != 0:
        raise ValueError("major_interval_m must be a positive multiple of interval_m")
    simplify_m = float(cfg.get("simplify_m", TERRAIN_DEFAULTS["simplify_m"]))
    lons, lats, z = _sample_terrain(raw, manifest, cfg, bounds)
    lat0 = (bounds[1] + bounds[3]) / 2.0
    proj = LocalProjector(lat0)

    zmin, zmax = float(np.min(z)), float(np.max(z))
    first = int(math.ceil(zmin / interval) * interval)
    last = int(math.floor(zmax / interval) * interval)
    levels = list(range(first, last + 1, interval)) if last >= first else []

    feats: list[dict] = []
    for level in levels:
        if cfg.get("min_elevation_m") is not None and level < cfg["min_elevation_m"]:
            continue
        cls = "major" if level % major == 0 else "minor"
        segs = _contour_segments(z, float(level))
        chains = _chain_segments(segs)
        lines: list[list[list[float]]] = []
        for chain in chains:
            coords = [_edge_coord(k, lons, lats, z, float(level)) for k in chain]
            simp = _simplify_line(coords, proj, simplify_m)
            if simp:
                lines.append(simp)
        lines.sort(key=lambda c: (-len(c), c[0][0], c[0][1]))
        for coords in lines:
            feats.append({
                "type": "Feature",
                "properties": {"class": cls, "elevation_m": int(level), "overview": cls == "major"},
                "geometry": {"type": "LineString", "coordinates": coords},
            })

    # contributing source names from the manifest tiles (deduplicated, sorted)
    paths = sorted({x.strip() for t in manifest.get("tiles", [])
                    for x in (t.get("imagery_sources") or "").split(",") if x.strip()})
    if not paths:
        raise ValueError(f"[{slug}] terrain manifest records no contributing elevation source")
    contrib = ", ".join(sorted({x.split("/")[-1] for x in paths}))
    families = [DEM_FAMILIES[k] for k in sorted({_dem_family(x) for x in paths})]

    def joined(i: int, sep: str) -> str:
        return sep.join(dict.fromkeys(f[i] for f in families))

    vertical_datum = joined(0, "; mixed with ")
    v_acc = joined(1, " ")
    native = joined(2, " + ")
    attribution = joined(3, " ") + " " + TERRAIN_ATTRIBUTION_COMMON
    sample_m = float(cfg.get("sample_m", TERRAIN_DEFAULTS["sample_m"]))
    resolution_note = (f"Terrarium PNG tiles at zoom {manifest.get('zoom')} "
                       f"(~6.8-8.5 m Web-Mercator pixel grid at these latitudes), resampled from: {native} "
                       f"[{contrib}]. Contours extracted on a ~{sample_m:g} m lon/lat sample grid, simplified to "
                       f"{simplify_m:g} m.")
    meta = {
        "id": "terrain", "kind": "terrain_contours", "track": slug,
        "bounds": bounds,
        "feature_classes": TERRAIN_CLASSES,
        "units": {"elevation_m": "m", "coordinates": "degrees [lon, lat] (EPSG:4326)"},
        "contour_interval_m": {"minor": interval, "major": major},
        "vertical_datum": vertical_datum,
        "horizontal_datum": "WGS 84 (atlas frame, EPSG:4326)",
        "resolution_note": resolution_note,
        "vertical_accuracy_note": v_acc,
        "coverage": (f"Full bounds rectangle covered by cached zoom-{manifest.get('zoom')} terrarium tiles; "
                     "no sample outside the tiles and no gap filled."),
        "overview_rule": ("overview=true on class=major contours (every "
                          f"{major} m) for whole-lap scale; class=minor (every {interval} m) are corner-scale detail."),
        "simplification_m": simplify_m,
        "source": {
            "name": "Mapzen Terrain Tiles (Tilezen/joerd) on AWS Open Data",
            "product": f"Terrarium PNG tiles zoom {manifest.get('zoom')}; contributing DEM: {contrib}",
            "url": "https://registry.opendata.aws/terrain-tiles/",
            "accessed": manifest.get("fetched_at"),
            "version": manifest.get("version_note") or f"tiles as served at access date (zoom {manifest.get('zoom')})",
            "license": "Open elevation data, attribution required; terms follow the contributing DEMs named in attribution",
            "attribution": attribution,
            "redistribution": ("Derived contour geometry may be redistributed with the required attribution. "
                               f"This layer is derived from open elevation data ({native}), not from "
                               "OpenStreetMap, and is not subject to OSM's ODbL share-alike."),
        },
    }
    return meta, feats


# ---------------------------------------------------------------------------
# surroundings: OSM ways -> stable classes
# ---------------------------------------------------------------------------
OSM_ATTRIBUTION = "© OpenStreetMap contributors"
OSM_LICENSE = "ODbL 1.0 (Open Database License)"
OSM_REDISTRIBUTION = ("Derived database is ODbL 1.0: share-alike, attribution to OpenStreetMap contributors required. "
                      "Separate from the terrain layer.")


def load_osm_source(raw: Path) -> dict:
    p = raw / "context-sources" / "osm-surroundings.json"
    if not p.exists():
        raise FileNotFoundError(f"OSM surroundings source missing: {p} (run scripts/import_context.py)")
    return json.loads(p.read_text())


def _way_near_active(coords: list[list[float]], active_lines: list, proj: LocalProjector, tol_m: float) -> bool:
    if len(coords) < 2:
        return False
    ln = LineString([proj.xy(lon, lat) for lon, lat in coords])
    near = 0
    pts = list(ln.coords)
    for x, y in pts:
        p = Point(x, y)
        if any(a.distance(p) <= tol_m for a in active_lines):
            near += 1
    return near / max(1, len(pts)) >= 0.5


def _drop_track_shared(geom, active_zone):
    """Cut the stretches of a road that run along the active lap (street circuits).

    A road that only crosses the track stays whole: its shared length is below
    ON_TRACK_ROAD_MIN_M. Returns (geometry, whether anything was removed).
    """
    if geom.intersection(active_zone).length < ON_TRACK_ROAD_MIN_M:
        return geom, False
    return geom.difference(active_zone), True


ROAD_CLASSES = ("pit_lane", "service_road", "access_road", "path", "alternate_track")


def _mostly_on_track(line: list, active_lines: list, proj: LocalProjector) -> bool:
    """The same duplicate rule check_context enforces: most vertices within 5 m of the lap."""
    near = sum(1 for lon, lat in line if any(a.distance(Point(*proj.xy(lon, lat))) <= 5.0 for a in active_lines))
    return near / len(line) > 0.5


def _surroundings_layer(raw: Path, slug: str, cfg: dict, bounds: list[float], layout_ids: list[str]):
    src_doc = load_osm_source(raw)
    simplify_m = float(cfg.get("simplify_m", SURROUNDINGS_DEFAULTS["simplify_m"]))
    w, s, e, n = bounds
    lat0 = (s + n) / 2.0
    proj = LocalProjector(lat0)
    xw, ys = proj.xy(w, s)
    xe, yn = proj.xy(e, n)
    clip_poly = box(xw, ys, xe, yn)

    active_lines = []
    for lid in layout_ids:
        coords = _outline_coords(raw, lid)
        active_lines.append(LineString([proj.xy(lon, lat) for lon, lat in coords]))

    active_zone = unary_union([a.buffer(ON_TRACK_ROAD_M) for a in active_lines])

    feats: list[tuple] = []
    skipped: dict[str, int] = {}

    for way in src_doc.get("ways", []):
        tags = way.get("tags") or {}
        coords = way.get("coords") or []
        if len(coords) < 2:
            continue
        osm_id = way.get("id")
        hw = tags.get("highway")
        closed = len(coords) >= 4 and coords[0] == coords[-1]
        cls = None
        subtype = None
        name = tags.get("name")
        geom_kind = "line"

        if hw in ("construction", "proposed", "abandoned"):
            continue
        if hw == "raceway":
            if PIT_RE.search(name or ""):
                cls = "pit_lane"
            elif _way_near_active(coords, active_lines, proj, 8.0):
                skipped["active_track"] = skipped.get("active_track", 0) + 1
                continue
            else:
                cls = "alternate_track"
        elif hw == "service":
            cls = "pit_lane" if PIT_RE.search(name or "") else "service_road"
        elif hw in ACCESS_HIGHWAYS or hw in ("living_street", "road"):
            cls = "access_road"
        elif hw in PATH_HIGHWAYS:
            cls = "path"
        elif tags.get("building") == "grandstand" or tags.get("leisure") in ("bleachers", "stadium") \
                or tags.get("amenity") == "grandstand":
            cls = "grandstand"
            geom_kind = "polygon"
        elif tags.get("building"):
            cls = "building"
            subtype = tags.get("building")
            geom_kind = "polygon"
        elif tags.get("amenity") == "parking":
            cls = "parking"
            geom_kind = "polygon"
        elif tags.get("barrier") in KERB_TYPES:
            cls = "kerb"
            subtype = tags.get("barrier")
        elif tags.get("barrier") in BARRIER_TYPES:
            cls = "barrier"
            subtype = tags.get("barrier")
        elif tags.get("natural") in ("sand", "shingle"):
            if not closed:
                skipped["unclosed_area"] = skipped.get("unclosed_area", 0) + 1
                continue
            try:
                poly_ll = Polygon(coords)
                if not poly_ll.is_valid:
                    poly_ll = poly_ll.buffer(0)
                poly_xy = proj.to_xy_geom(poly_ll)
            except Exception:
                continue
            if poly_xy.is_empty or not isinstance(poly_xy, Polygon):
                continue
            if not any(a.distance(poly_xy) <= RUNOFF_NEAR_TRACK_M for a in active_lines):
                skipped["far_area"] = skipped.get("far_area", 0) + 1
                continue
            cls = "runoff"
            subtype = tags.get("natural")
            geom_kind = "polygon"
        else:
            continue

        if geom_kind == "polygon":
            if not closed:
                skipped["unclosed_area"] = skipped.get("unclosed_area", 0) + 1
                continue
            try:
                g_ll = Polygon(coords)
                if not g_ll.is_valid:
                    g_ll = g_ll.buffer(0)
                if g_ll.is_empty:
                    continue
                g_xy = proj.to_xy_geom(g_ll)
            except Exception:
                continue
        else:
            g_xy = LineString([proj.xy(lon, lat) for lon, lat in coords])

        if not g_xy.intersects(clip_poly):
            continue
        clipped = g_xy.intersection(clip_poly)
        if cls in ("service_road", "access_road", "path"):
            clipped, removed = _drop_track_shared(clipped, active_zone)
            if removed:
                skipped["on_track_road"] = skipped.get("on_track_road", 0) + 1
        parts = _geom_parts(clipped)
        for part_idx, part in enumerate(parts):
            if part.is_empty:
                continue
            if geom_kind == "polygon" and not isinstance(part, Polygon):
                continue
            if geom_kind == "line" and not isinstance(part, LineString):
                continue
            simp = part.simplify(simplify_m, preserve_topology=True) if simplify_m > 0 else part
            if simp.is_empty:
                continue
            if geom_kind == "polygon":
                if not simp.is_valid:
                    simp = simp.buffer(0)
                if not isinstance(simp, Polygon) or simp.area <= 0:
                    continue
            ll = proj.to_lonlat_geom(simp)
            props: dict[str, Any] = {"class": cls,
                                     "osm_id": int(osm_id) if str(osm_id).isdigit() else osm_id}
            if name:
                props["name"] = name
            if subtype:
                props["subtype"] = subtype
            elif cls in ("building", "grandstand", "runoff", "parking"):
                props["subtype"] = (tags.get("natural") or tags.get("building")
                                    or tags.get("leisure") or tags.get("amenity") or cls)
            area_m2 = None
            if geom_kind == "polygon":
                area_m2 = round(float(abs(simp.area)), 1)
                props["area_m2"] = area_m2
            overview = False
            if cls in ("access_road", "pit_lane", "alternate_track", "grandstand"):
                overview = True
            elif cls == "building" and area_m2 is not None and area_m2 >= OVERVIEW_BUILDING_AREA_M2:
                overview = True
            props["overview"] = overview
            if geom_kind == "polygon":
                ring = _clean_coords(list(ll.exterior.coords))
                if len(ring) < 4 or ring[0] != ring[-1]:
                    continue
                if not Polygon(ring).is_valid:  # rounding can fold a sliver; drop it, never repair by hand
                    skipped["invalid_area"] = skipped.get("invalid_area", 0) + 1
                    continue
                geometry = {"type": "Polygon", "coordinates": [ring]}
            else:
                line = _clean_coords(list(ll.coords))
                if len(line) < 2:
                    continue
                if cls in ROAD_CLASSES and _mostly_on_track(line, active_lines, proj):
                    skipped["on_track_road"] = skipped.get("on_track_road", 0) + 1
                    continue
                geometry = {"type": "LineString", "coordinates": line}
            feat = {"type": "Feature", "properties": props, "geometry": geometry}
            key = (cls, str(osm_id), part_idx)
            feats.append((key, feat))

    feats.sort(key=lambda kv: kv[0])
    out_feats = [f for _, f in feats]
    meta = {
        "id": "surroundings", "kind": "surroundings", "track": slug,
        "bounds": bounds,
        "feature_classes": SURROUNDINGS_CLASSES,
        "units": {"area_m2": "m2", "coordinates": "degrees [lon, lat] (EPSG:4326)"},
        "coverage": ("OpenStreetMap ways intersecting the bounds, clipped to bounds; relations/multipolygons are not "
                     "assembled; features exist only where mapped in OSM; no invented geometry and no gaps filled. "
                     f"Active-lap raceway duplication suppressed ({skipped.get('active_track', 0)} active way(s) skipped)."),
        "overview_rule": ("overview=true for access_road, pit_lane, alternate_track, grandstand and buildings with "
                          f"area_m2 >= {OVERVIEW_BUILDING_AREA_M2:g}; everything else (including class kerb) is "
                          "corner-scale detail (overview=false)."),
        "simplification_m": simplify_m,
        "source": {
            "name": "OpenStreetMap",
            "product": "OSM ways from the OpenStreetMap API 0.6 map call over the bounds rectangle",
            "url": "https://www.openstreetmap.org",
            "accessed": src_doc.get("fetched_at"),
            "version": f"OSM snapshot at access date ({src_doc.get('osm_timestamp') or 'base timestamp not recorded'})",
            "license": OSM_LICENSE,
            "attribution": OSM_ATTRIBUTION,
            "redistribution": OSM_REDISTRIBUTION,
        },
    }
    return meta, out_feats


# ---------------------------------------------------------------------------
# sidecar writing / deterministic build
# ---------------------------------------------------------------------------
def _layer_doc(meta: dict, feats: list[dict], version: int = 1) -> dict:
    return {
        "type": "FeatureCollection",
        "schema": LAYER_SCHEMA,
        "version": version,
        "id": meta["id"],
        "kind": meta["kind"],
        "track": meta["track"],
        "crs": "EPSG:4326",
        "bounds": meta["bounds"],
        "metadata": {k: v for k, v in meta.items() if k not in ("id", "kind", "track", "bounds")},
        "features": feats,
    }


def _ref(meta: dict, feats: list[dict], file: str, version: int = 1) -> dict:
    out = {
        "id": meta["id"],
        "kind": meta["kind"],
        "file": file,
        "version": version,
        "bounds": meta["bounds"],
        "feature_count": len(feats),
        "feature_classes": meta["feature_classes"],
        "units": meta["units"],
        "coverage": meta["coverage"],
        "overview_rule": meta["overview_rule"],
        "source": meta["source"],
    }
    for key in ("contour_interval_m", "vertical_datum", "horizontal_datum", "resolution_note",
                "vertical_accuracy_note", "simplification_m"):
        if key in meta:
            out[key] = meta[key]
    return out


def _dump(doc: dict) -> bytes:
    return (json.dumps(doc, ensure_ascii=False, separators=(",", ":")) + "\n").encode()


def build_context(*, slug: str, raw: Path, layouts: list[str], cfg: dict | None,
                  write: bool = True, check: bool = False) -> dict | None:
    """Deterministically build context sidecars and return the track.json block.

    cfg is the `t.context(...)` dict from track.py; None means the track has no
    context. raw/context-sources/ must already hold the cached source artifacts
    (scripts/import_context.py, network); this function is offline.
    """
    if not cfg:
        return None
    margin = float(cfg.get("margin_m", MARGIN_DEFAULT_M))
    bounds = facility_bounds(raw, layouts, margin)
    ctx_dir = raw / "context"
    layers_ref: list[dict] = []
    diffs: list[str] = []

    def emit(meta: dict, feats: list[dict]) -> None:
        doc = _layer_doc(meta, feats)
        data = _dump(doc)
        rel = f"context/{meta['id']}.geojson"
        dest = raw / rel
        if check:
            if not dest.exists() or dest.read_bytes() != data:
                diffs.append(rel)
        elif write:
            ctx_dir.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
        layers_ref.append(_ref(meta, feats, rel))

    if cfg.get("terrain"):
        tcfg = {**TERRAIN_DEFAULTS, **(cfg.get("terrain") if isinstance(cfg.get("terrain"), dict) else {})}
        meta, feats = _terrain_layer(raw, slug, tcfg, bounds)
        emit(meta, feats)
    if cfg.get("surroundings"):
        scfg = {**SURROUNDINGS_DEFAULTS, **(cfg.get("surroundings") if isinstance(cfg.get("surroundings"), dict) else {})}
        meta, feats = _surroundings_layer(raw, slug, scfg, bounds, layouts)
        emit(meta, feats)

    if check and diffs:
        raise SystemExit(f"[{slug}] context sidecar(s) differ from deterministic build: {', '.join(diffs)}")
    return {"frame": "EPSG:4326", "margin_m": margin, "bounds": bounds, "layers": layers_ref}


def apply_track(raw: Path, track: dict, slug: str, cfg: dict | None) -> dict:
    """Merge the built context block into track.json (called offline by generate.py)."""
    if not cfg:
        track.pop("context", None)
        return track
    layouts = [lo["id"] for lo in track.get("layouts", [])]
    block = build_context(slug=slug, raw=raw, layouts=layouts, cfg=cfg, write=True)
    if block is not None:
        track["context"] = block
    return track


# ---------------------------------------------------------------------------
# verification (called from verify.py)
# ---------------------------------------------------------------------------
def _iter_coords(geom: dict):
    t = geom.get("type")
    c = geom.get("coordinates")
    if t == "LineString":
        yield from c
    elif t == "Polygon":
        for ring in c:
            yield from ring
    else:
        raise ValueError(f"unsupported geometry type {t}")


def check_context(raw: Path, track: dict, errs: list[str], warns: list[str], infos: list[str]) -> None:
    """Validate the context block and its sidecar files against the layouts."""
    ctx = track.get("context")
    if not ctx:
        infos.append("context: none (optional; valid)")
        return
    bounds = ctx["bounds"]
    w, s, e, n = bounds
    layout_geoms: list[list[list[float]]] = []
    for lo in track.get("layouts", []):
        rel = (lo.get("geometry") or {}).get("centerline")
        f = raw / rel if rel else None
        if not f or not f.exists():
            continue
        gj = json.loads(f.read_text())
        outline = next((x for x in gj.get("features", []) if x.get("properties", {}).get("role") == "outline"), None)
        if outline:
            coords = outline["geometry"]["coordinates"]
            layout_geoms.append(coords)
            for lon, lat in coords:
                if not (w - 1e-9 <= lon <= e + 1e-9 and s - 1e-9 <= lat <= n + 1e-9):
                    errs.append(f"context: layout {lo.get('id')} outline extends outside context bounds")
                    break
    if not ctx.get("layers"):
        infos.append("context: declared with no layers (valid: both layers independently optional)")
        return
    lat0 = (s + n) / 2.0
    proj = LocalProjector(lat0)
    active_lines = [LineString([proj.xy(lon, lat) for lon, lat in coords]) for coords in layout_geoms]
    for layer in ctx["layers"]:
        lid = layer["id"]
        if layer["bounds"] != bounds:
            errs.append(f"context[{lid}]: layer bounds differ from context bounds")
        f = raw / layer["file"]
        if not f.exists():
            errs.append(f"context[{lid}]: sidecar file missing: {layer['file']}")
            continue
        try:
            doc = json.loads(f.read_text())
        except Exception as ex:
            errs.append(f"context[{lid}]: sidecar unparseable: {ex}")
            continue
        if doc.get("type") != "FeatureCollection":
            errs.append(f"context[{lid}]: not a FeatureCollection")
            continue
        if doc.get("schema") != LAYER_SCHEMA or doc.get("version") != layer["version"]:
            errs.append(f"context[{lid}]: sidecar schema/version mismatch")
        if doc.get("id") != lid or doc.get("kind") != layer["kind"] or doc.get("track") != track.get("slug"):
            errs.append(f"context[{lid}]: sidecar id/kind/track mismatch")
        if doc.get("bounds") != bounds:
            errs.append(f"context[{lid}]: sidecar bounds mismatch")
        feats = doc.get("features")
        if not isinstance(feats, list):
            errs.append(f"context[{lid}]: features missing")
            continue
        if len(feats) != layer.get("feature_count"):
            errs.append(f"context[{lid}]: feature_count {layer.get('feature_count')} != {len(feats)} features")
        meta = doc.get("metadata") or {}
        declared_classes = set(layer.get("feature_classes") or {})
        seen_classes: set[str] = set()
        interval = layer.get("contour_interval_m") or {}
        eps = 2e-6  # coordinate round-off tolerance against the clip bounds
        for k, feat in enumerate(feats):
            if feat.get("type") != "Feature":
                errs.append(f"context[{lid}]: feature {k} is not a Feature")
                continue
            props = feat.get("properties") or {}
            geom = feat.get("geometry") or {}
            cls = props.get("class")
            if cls not in declared_classes:
                errs.append(f"context[{lid}]: feature {k} has undeclared class {cls!r}")
                continue
            seen_classes.add(cls)
            gtype = geom.get("type")
            try:
                coords = list(_iter_coords(geom))
            except Exception as ex:
                errs.append(f"context[{lid}]: feature {k}: {ex}")
                continue
            if gtype == "LineString" and len(coords) < 2:
                errs.append(f"context[{lid}]: feature {k} LineString has <2 points")
            if gtype == "Polygon":
                rings = geom.get("coordinates") or []
                if not rings or len(rings[0]) < 4 or rings[0][0] != rings[0][-1]:
                    errs.append(f"context[{lid}]: feature {k} Polygon not closed")
                    continue
                try:
                    if not Polygon(rings[0]).is_valid:
                        errs.append(f"context[{lid}]: feature {k} Polygon invalid")
                except Exception:
                    errs.append(f"context[{lid}]: feature {k} Polygon unreadable")
            for lon, lat in coords:
                if not (isinstance(lon, (int, float)) and isinstance(lat, (int, float))
                        and math.isfinite(lon) and math.isfinite(lat)):
                    errs.append(f"context[{lid}]: feature {k} non-finite coordinate")
                    break
                if not (w - eps <= lon <= e + eps and s - eps <= lat <= n + eps):
                    errs.append(f"context[{lid}]: feature {k} coordinate outside bounds: {lon},{lat}")
                    break
            if lid == "terrain":
                elev = props.get("elevation_m")
                if not isinstance(elev, (int, float)):
                    errs.append(f"context[{lid}]: feature {k} missing elevation_m")
                elif interval:
                    if int(round(elev)) % int(interval["minor"]) != 0:
                        errs.append(f"context[{lid}]: feature {k} elevation {elev} not on the minor interval")
                    want = "major" if int(round(elev)) % int(interval["major"]) == 0 else "minor"
                    if cls != want:
                        errs.append(f"context[{lid}]: feature {k} elevation {elev} class {cls} (expected {want})")
                if props.get("overview") is not (cls == "major"):
                    errs.append(f"context[{lid}]: feature {k} overview flag inconsistent with class")
            if lid == "surroundings":
                if gtype not in ("LineString", "Polygon"):
                    errs.append(f"context[{lid}]: feature {k} unsupported geometry {gtype}")
                if cls == "barrier" and props.get("subtype") == "kerb":
                    errs.append(f"context[{lid}]: feature {k} OSM barrier=kerb must use class kerb, not barrier")
                if cls == "kerb":
                    if gtype != "LineString":
                        errs.append(f"context[{lid}]: feature {k} kerb must be a LineString")
                    if props.get("overview") is not False:
                        errs.append(f"context[{lid}]: feature {k} kerb must be detail-only (overview=false)")
                if cls in ("pit_lane", "service_road", "access_road", "path", "alternate_track"):
                    ln = LineString([proj.xy(lon, lat) for lon, lat in coords])
                    pts = list(ln.coords)
                    if len(pts) >= 2 and active_lines:
                        near = sum(1 for x, y in pts if any(a.distance(Point(x, y)) <= 5.0 for a in active_lines))
                        if near / len(pts) > 0.5:
                            errs.append(f"context[{lid}]: feature {k} ({cls}, osm {props.get('osm_id')}) "
                                        "duplicates the active track")
        if lid == "terrain":
            for key in ("contour_interval_m", "vertical_datum", "resolution_note", "vertical_accuracy_note"):
                if not layer.get(key) or not meta.get(key):
                    errs.append(f"context[{lid}]: missing {key}")
            if not (layer.get("contour_interval_m") or {}).get("minor"):
                errs.append(f"context[{lid}]: contour interval missing")
            if not feats:
                warns.append(f"context[{lid}]: layer present but has no features")
        elif lid == "surroundings":
            if not seen_classes <= set(SURROUNDINGS_CLASSES):
                errs.append(f"context[{lid}]: unknown surroundings classes "
                            f"{sorted(seen_classes - set(SURROUNDINGS_CLASSES))}")
            if layout_geoms and feats:
                near = False
                for ft in feats[:200]:
                    geom = ft.get("geometry") or {}
                    try:
                        coords = list(_iter_coords(geom))
                    except Exception:
                        continue
                    if len(coords) >= 2:
                        try:
                            ln = LineString([proj.xy(lon, lat) for lon, lat in coords])
                            if ln.distance(active_lines[0]) < 250.0:
                                near = True
                                break
                        except Exception:
                            continue
                if not near and active_lines:
                    warns.append(f"context[{lid}]: no surrounding feature within 250 m of the layout")
        src = layer.get("source") or {}
        for key in ("name", "url", "license", "attribution", "redistribution"):
            if not src.get(key):
                errs.append(f"context[{lid}]: source.{key} missing")
        if meta.get("source") != src:
            errs.append(f"context[{lid}]: sidecar source metadata differs from track.json reference")
        infos.append(f"context[{lid}]: {len(feats)} features, classes {sorted(seen_classes)}, "
                     f"bounds [{w:.5f},{s:.5f},{e:.5f},{n:.5f}]")
