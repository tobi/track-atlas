#!/usr/bin/env python3
"""Fetch the network sources for facility context sidecars (docs/CONTEXT.md).

Network step, kept separate from the deterministic offline generation
(scripts/build_context.py, scripts/generate.py). Writes cached source
artifacts under tracks/<slug>/raw/context-sources/:

  terrain/<zoom>/<x>_<y>.png   Terrarium elevation tiles (Mapzen Terrain Tiles
                               on AWS Open Data; contributing DEM per tile)
  terrain-manifest.json        tile list, contributing sources, dates, URL
  osm-surroundings.json        compact extract of OpenStreetMap ways (ODbL)

Usage:
    uv run python scripts/import_context.py spa-francorchamps road-atlanta
    uv run python scripts/import_context.py --all
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import context as ctxlib  # noqa: E402
from lib.config import load_source, raw_dir, slugs as all_slugs  # noqa: E402

UA = "track-atlas-context/0.1 (https://github.com/tobi/track-atlas; context layers)"
OSM_API = "https://api.openstreetmap.org/api/0.6/map"
TERRARIUM_URL = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"

OSM_WAY_HIGHWAYS = {
    "raceway", "service", "motorway", "trunk", "primary", "secondary", "tertiary",
    "unclassified", "residential", "living_street", "road", "track", "path",
    "footway", "steps", "cycleway", "pedestrian", "bridleway",
    "construction", "proposed", "abandoned",
}
OSM_TAG_KEYS = (
    "highway", "service", "name", "building", "leisure", "amenity", "barrier",
    "natural", "surface", "area", "sport", "access", "oneway", "layer", "tunnel", "bridge",
)
OSM_ATTR = "© OpenStreetMap contributors"
OSM_LICENSE = "ODbL 1.0 (Open Database License)"


def _fetch(url: str, timeout: int = 90, attempts: int = 4):
    """GET with User-Agent and retries. Returns (body, headers)."""
    last = None
    for attempt in range(attempts):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read(), {k.lower(): v for k, v in r.headers.items()}
        except urllib.error.HTTPError as e:
            if e.code in (400, 404):
                raise
            last = f"HTTP {e.code}"
        except Exception as e:  # noqa: BLE001
            last = repr(e)
        time.sleep(3 * (attempt + 1))
    raise RuntimeError(f"fetch failed: {url}: {last}")


def _today() -> str:
    return dt.date.today().isoformat()


def import_terrain(raw: Path, slug: str, bounds: list[float], cfg: dict | None) -> None:
    tcfg = {**ctxlib.TERRAIN_DEFAULTS, **(cfg or {})}
    z = int(tcfg["zoom"])
    out_dir = raw / "context-sources"
    tdir = out_dir / "terrain" / str(z)
    tdir.mkdir(parents=True, exist_ok=True)
    tx0, ty0, tx1, ty1 = ctxlib.tile_range(z, bounds)
    tiles: list[dict] = []
    missing: list[str] = []
    for ty in range(ty0, ty1 + 1):
        for tx in range(tx0, tx1 + 1):
            url = TERRARIUM_URL.format(z=z, x=tx, y=ty)
            local = tdir / f"{tx}_{ty}.png"
            try:
                body, headers = _fetch(url, timeout=60)
            except urllib.error.HTTPError as e:
                missing.append(f"{z}/{tx}/{ty}")
                print(f"  terrain tile missing {z}/{tx}/{ty}: HTTP {e.code}")
                continue
            local.write_bytes(body)
            tiles.append({
                "x": tx, "y": ty, "file": local.name, "bytes": len(body),
                "sha256": hashlib.sha256(body).hexdigest(),
                "imagery_sources": headers.get("x-amz-meta-x-imagery-sources", ""),
                "last_modified": headers.get("last-modified", ""),
            })
    manifest = {
        "schema": ctxlib.SOURCE_SCHEMA_TERRAIN,
        "source": "Mapzen Terrain Tiles (Tilezen/joerd) on AWS Open Data",
        "tile_url": TERRARIUM_URL.format(z=z, x="{x}", y="{y}"),
        "format": "terrarium",
        "zoom": z,
        "bounds": bounds,
        "fetched_at": _today(),
        "license": ("Open data with attribution: Mapzen Terrain Tiles (Tilezen/joerd); contributing DEMs "
                    "include EU-DEM (Copernicus, © European Union) and USGS 3DEP (public domain)"),
        "attribution_doc": "https://github.com/tilezen/joerd/blob/master/docs/attribution.md",
        "version_note": f"Terrarium PNG tiles served by elevation-tiles-prod; accessed {_today()}",
        "tiles": tiles,
        "missing": missing,
    }
    (out_dir / "terrain-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    srcs = sorted({s.split("/")[-1] for t in tiles for s in (t["imagery_sources"] or "").split(",") if s.strip()})
    print(f"[{slug}] terrain z{z}: {len(tiles)} tiles ({', '.join(srcs) or 'no source header'}), "
          f"{len(missing)} missing, {sum(t['bytes'] for t in tiles) / 1024:.0f} KB")


def _selected_osm_tags(tags: dict) -> dict:
    return {k: v for k, v in tags.items() if k in OSM_TAG_KEYS}


def _way_interesting(tags: dict) -> bool:
    hw = tags.get("highway")
    if hw in OSM_WAY_HIGHWAYS:
        return True
    if tags.get("building"):
        return True
    if tags.get("leisure") in ("bleachers", "stadium"):
        return True
    if tags.get("amenity") in ("grandstand", "parking"):
        return True
    if tags.get("barrier") in ctxlib.BARRIER_TYPES:
        return True
    if tags.get("natural") in ("sand", "shingle"):
        return True
    return False


def _osm_map(bounds: list[float], depth: int = 0):
    """Yield OSM map responses covering bounds, splitting when the API refuses the size.

    The map call rejects more than 50,000 nodes (dense city circuits) with HTTP 400.
    """
    w, s, e, n = bounds
    q = urllib.parse.urlencode({"bbox": f"{w:.7f},{s:.7f},{e:.7f},{n:.7f}"})
    try:
        body, _headers = _fetch(f"{OSM_API}?{q}", timeout=180)
    except urllib.error.HTTPError as err:
        if err.code != 400 or depth >= 4:
            raise
        mx, my = (w + e) / 2, (s + n) / 2
        for quad in ([w, s, mx, my], [mx, s, e, my], [w, my, mx, n], [mx, my, e, n]):
            yield from _osm_map(quad, depth + 1)
        return
    yield ET.fromstring(body)


def import_surroundings(raw: Path, slug: str, bounds: list[float]) -> None:
    w, s, e, n = bounds
    if (e - w) * (n - s) > 0.25:
        raise ValueError(f"OSM API bbox too large ({e - w:.3f} x {n - s:.3f} deg); narrow margin_m")
    url = f"{OSM_API}?" + urllib.parse.urlencode({"bbox": f"{w},{s},{e},{n}"})
    nodes: dict[str, tuple[float, float]] = {}
    elements: dict[str, ET.Element] = {}
    max_ts = ""
    for root in _osm_map(bounds):
        for el in root.findall("node"):
            lat, lon = el.get("lat"), el.get("lon")
            if lat is None or lon is None:
                continue
            nodes[el.get("id")] = (float(lon), float(lat))
            max_ts = max(max_ts, el.get("timestamp") or "")
        for el in root.findall("way"):
            elements[el.get("id")] = el
    ways: list[dict] = []
    for el in elements.values():
        tags = {t.get("k"): t.get("v") for t in el.findall("tag") if t.get("k") is not None}
        if not _way_interesting(tags):
            continue
        coords = []
        ok = True
        for nd in el.findall("nd"):
            p = nodes.get(nd.get("ref"))
            if p is None:
                ok = False
                break
            coords.append([round(p[0], 7), round(p[1], 7)])
        if not ok or len(coords) < 2:
            continue
        ways.append({"id": el.get("id"), "tags": _selected_osm_tags(tags), "coords": coords})
    ways.sort(key=lambda x: int(x["id"]) if str(x["id"]).isdigit() else 0)
    doc = {
        "schema": ctxlib.SOURCE_SCHEMA_OSM,
        "source": "OpenStreetMap",
        "api": url,
        "url": "https://www.openstreetmap.org",
        "license": OSM_LICENSE,
        "attribution": OSM_ATTR,
        "bbox": bounds,
        "fetched_at": _today(),
        "osm_timestamp": max_ts,
        "way_count": len(ways),
        "ways": ways,
    }
    out = raw / "context-sources" / "osm-surroundings.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(f"[{slug}] surroundings: {len(ways)} OSM ways, {out.stat().st_size / 1024:.0f} KB "
          f"(OSM base timestamp {max_ts or 'unknown'})")


def import_track(slug: str) -> None:
    src = load_source(slug)
    cfg = src.get("context")
    if not cfg:
        print(f"[{slug}] no context configured in track.py (t.context(...)); skipped")
        return
    raw = raw_dir(slug)
    layouts = [lo["id"] for lo in src["layouts"]]
    margin = float(cfg.get("margin_m", ctxlib.MARGIN_DEFAULT_M))
    bounds = ctxlib.facility_bounds(raw, layouts, margin)
    print(f"[{slug}] context bounds {bounds} (margin {margin:g} m)")
    if cfg.get("terrain"):
        import_terrain(raw, slug, bounds, cfg.get("terrain") if isinstance(cfg.get("terrain"), dict) else {})
    if cfg.get("surroundings"):
        import_surroundings(raw, slug, bounds)
    print(f"[{slug}] context sources cached under {raw / 'context-sources'}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("slug", nargs="*")
    ap.add_argument("--all", action="store_true")
    args = ap.parse_args()
    if args.all:
        slugs = [s for s in all_slugs() if load_source(s).get("context")]
    elif args.slug:
        slugs = args.slug
    else:
        ap.error("give one or more slugs or --all")
    for slug in slugs:
        import_track(slug)


if __name__ == "__main__":
    main()
