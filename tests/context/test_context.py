"""Offline unit tests for the facility context schema and builder.

Run with: uv run python -m unittest discover -s tests/context -v
"""
from __future__ import annotations

import json
import math
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

from lib import context as ctxlib  # noqa: E402
from lib.models import Context, ContextLayer  # noqa: E402


def _encode_terrarium(elev: np.ndarray) -> Image.Image:
    v = elev + 32768.0
    r = np.floor(v / 256.0)
    g = np.floor(v % 256.0)
    b = np.floor((v - np.floor(v)) * 256.0)
    arr = np.stack([np.clip(r, 0, 255), np.clip(g, 0, 255), np.clip(b, 0, 255)], axis=-1).astype(np.uint8)
    return Image.fromarray(arr, mode="RGB")


def _write_synthetic_terrain(raw: Path, bounds: list[float], z: int = 14) -> None:
    """Write terrarium tiles covering bounds with a smooth synthetic hill."""
    out = raw / "context-sources"
    (out / "terrain" / str(z)).mkdir(parents=True, exist_ok=True)
    tx0, ty0, tx1, ty1 = ctxlib.tile_range(z, bounds)

    def elev_at(lon, lat):
        return 100.0 + 40.0 * math.sin((lon - bounds[0]) / (bounds[2] - bounds[0]) * math.pi) \
            * math.sin((lat - bounds[1]) / (bounds[3] - bounds[1]) * math.pi)

    tiles = []
    for ty in range(ty0, ty1 + 1):
        for tx in range(tx0, tx1 + 1):
            # pixel center lon/lat for a 256x256 tile
            lons = np.empty((256, 256))
            lats = np.empty((256, 256))
            for r in range(256):
                for c in range(256):
                    gx = tx * 256 + c + 0.5
                    gy = ty * 256 + r + 0.5
                    size = 256.0 * 2 ** z
                    lon = gx / size * 360.0 - 180.0
                    lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * gy / size))))
                    lons[r, c], lats[r, c] = lon, lat
            elev = np.vectorize(elev_at)(lons, lats)
            img = _encode_terrarium(elev)
            fname = f"{tx}_{ty}.png"
            img.save(out / "terrain" / str(z) / fname)
            tiles.append({"x": tx, "y": ty, "file": fname, "bytes": (out / "terrain" / str(z) / fname).stat().st_size,
                          "sha256": "0", "imagery_sources": "eudem_dem_5deg_n50e005.tif",
                          "last_modified": "Mon, 01 Jan 2024 00:00:00 GMT"})
    manifest = {
        "schema": ctxlib.SOURCE_SCHEMA_TERRAIN,
        "source": "Mapzen Terrain Tiles (Tilezen/joerd) on AWS Open Data",
        "tile_url": ctxlib.TERRARIUM_URL,
        "format": "terrarium", "zoom": z, "bounds": bounds, "fetched_at": "2024-01-01",
        "license": "open with attribution",
        "tiles": tiles, "missing": [],
    }
    (out / "terrain-manifest.json").write_text(json.dumps(manifest))


def _write_layout(raw: Path, layout_id: str, bounds: list[float]) -> None:
    """Write a small square outline inside bounds at layers/<id>.geojson."""
    w, s, e, n = bounds
    cx, cy = (w + e) / 2, (s + n) / 2
    dx, dy = (e - w) * 0.15, (n - s) * 0.15
    ring = [[cx - dx, cy - dy], [cx + dx, cy - dy], [cx + dx, cy + dy], [cx - dx, cy + dy], [cx - dx, cy - dy]]
    gj = {"type": "FeatureCollection", "features": [
        {"type": "Feature", "properties": {"role": "outline"},
         "geometry": {"type": "LineString", "coordinates": ring}}]}
    (raw / "layers").mkdir(parents=True, exist_ok=True)
    (raw / "layers" / f"{layout_id}.geojson").write_text(json.dumps(gj))


def _write_synthetic_osm(raw: Path, bounds: list[float]) -> None:
    """OSM extract: active-lap raceway, pit lane, service road, building and a kerb."""
    w, s, e, n = bounds
    cx, cy = (w + e) / 2, (s + n) / 2
    dx, dy = (e - w) * 0.15, (n - s) * 0.15
    ring = [[cx - dx, cy - dy], [cx + dx, cy - dy], [cx + dx, cy + dy], [cx - dx, cy + dy], [cx - dx, cy - dy]]
    bld = [[cx + dx * 0.2, cy + dy * 0.2], [cx + dx * 0.4, cy + dy * 0.2],
           [cx + dx * 0.4, cy + dy * 0.4], [cx + dx * 0.2, cy + dy * 0.4], [cx + dx * 0.2, cy + dy * 0.2]]
    doc = {
        "schema": ctxlib.SOURCE_SCHEMA_OSM,
        "source": "OpenStreetMap", "url": "https://www.openstreetmap.org",
        "license": "ODbL 1.0", "attribution": "© OpenStreetMap contributors",
        "bbox": bounds, "fetched_at": "2024-01-01", "osm_timestamp": "2024-01-01T00:00:00Z",
        "ways": [
            {"id": "1", "tags": {"highway": "raceway", "sport": "motor"}, "coords": ring},
            {"id": "2", "tags": {"highway": "raceway", "name": "Pit Lane"}, "coords": [[cx, cy - dy * 0.2], [cx, cy - dy * 0.1]]},
            {"id": "3", "tags": {"highway": "service"}, "coords": [[cx + dx * 0.5, cy], [cx + dx * 0.8, cy]]},
            {"id": "4", "tags": {"building": "yes"}, "coords": bld},
            {"id": "5", "tags": {"barrier": "kerb"}, "coords": [[cx + dx * 0.2, cy], [cx + dx * 0.4, cy]]},
        ],
    }
    out = raw / "context-sources"
    out.mkdir(parents=True, exist_ok=True)
    (out / "osm-surroundings.json").write_text(json.dumps(doc))


class ContextModelTests(unittest.TestCase):
    def test_missing_layers_valid(self):
        ctx = Context(frame="EPSG:4326", margin_m=400, bounds=[0.0, 0.0, 1.0, 1.0], layers=[])
        self.assertEqual(ctx.layers, [])

    def test_invalid_bounds_rejected(self):
        with self.assertRaises(Exception):
            Context(margin_m=400, bounds=[1.0, 0.0, 0.0, 1.0])

    def test_layer_requires_source_metadata(self):
        base = dict(
            id="terrain", kind="terrain_contours", file="context/terrain.geojson", version=1,
            bounds=[0.0, 0.0, 1.0, 1.0], feature_count=0, feature_classes={"major": "m", "minor": "m"},
            coverage="all", overview_rule="major only",
            source={"name": "s", "url": "u", "license": "l", "attribution": "a", "redistribution": "r"},
        )
        ContextLayer(**base)  # valid
        with self.assertRaises(Exception):
            ContextLayer(**{**base, "source": {"name": "s"}})


class ContextBuilderTests(unittest.TestCase):
    def test_build_validate_and_check(self):
        with tempfile.TemporaryDirectory() as td:
            raw = Path(td) / "raw"
            bounds = [5.0, 50.0, 5.02, 50.02]
            _write_layout(raw, "gp", bounds)
            _write_synthetic_terrain(raw, bounds)
            _write_synthetic_osm(raw, bounds)
            cfg = {"margin_m": 100, "terrain": dict(zoom=14, interval_m=5, major_interval_m=25),
                   "surroundings": dict(source="osm", simplify_m=0.5)}
            block = ctxlib.build_context(slug="test", raw=raw, layouts=["gp"], cfg=cfg, write=True)
            self.assertIsNotNone(block)
            self.assertEqual([l["id"] for l in block["layers"]], ["terrain", "surroundings"])
            # terrain invariants
            terrain = json.loads((raw / "context" / "terrain.geojson").read_text())
            self.assertEqual(terrain["schema"], ctxlib.LAYER_SCHEMA)
            self.assertGreater(len(terrain["features"]), 0)
            for f in terrain["features"]:
                p = f["properties"]
                self.assertEqual(p["class"], "major" if p["elevation_m"] % 25 == 0 else "minor")
                self.assertEqual(p["overview"], p["class"] == "major")
                for lon, lat in f["geometry"]["coordinates"]:
                    self.assertTrue(bounds[0] <= lon <= bounds[2] and bounds[1] <= lat <= bounds[3])
            # surroundings classes and no duplicate active track
            sur = json.loads((raw / "context" / "surroundings.geojson").read_text())
            classes = {f["properties"]["class"] for f in sur["features"]}
            self.assertIn("pit_lane", classes)
            self.assertIn("building", classes)
            self.assertIn("kerb", classes)
            self.assertNotIn("barrier", classes)  # barrier=kerb must not be exported as a barrier
            self.assertNotIn("alternate_track", classes)  # the active-lap raceway way is suppressed
            kerbs = [f for f in sur["features"] if f["properties"]["class"] == "kerb"]
            self.assertEqual(len(kerbs), 1)
            self.assertEqual(kerbs[0]["properties"]["subtype"], "kerb")
            self.assertIs(kerbs[0]["properties"]["overview"], False)  # detail-only
            # check_context passes
            track = {"slug": "test",
                     "layouts": [{"id": "gp", "geometry": {"centerline": "layers/gp.geojson"}}],
                     "context": block}
            errs, warns, infos = [], [], []
            ctxlib.check_context(raw, track, errs, warns, infos)
            self.assertEqual(errs, [])
            self.assertTrue(any("context[terrain]" in i for i in infos))
            # deterministic: rebuild check passes on the untouched output
            ctxlib.build_context(slug="test", raw=raw, layouts=["gp"], cfg=cfg, write=False, check=True)
            # a corrupted sidecar is caught by both check_context and build_context --check
            bad = raw / "context" / "terrain.geojson"
            doc = json.loads(bad.read_text())
            doc["features"][0]["geometry"]["coordinates"][0][0] = 999.0
            bad.write_text(json.dumps(doc))
            errs2, warns2, infos2 = [], [], []
            ctxlib.check_context(raw, track, errs2, warns2, infos2)
            self.assertTrue(any("outside bounds" in e for e in errs2))
            with self.assertRaises(SystemExit):
                ctxlib.build_context(slug="test", raw=raw, layouts=["gp"], cfg=cfg, write=False, check=True)

    def test_street_circuit_road_not_duplicated(self):
        with tempfile.TemporaryDirectory() as td:
            raw = Path(td) / "raw"
            bounds = [5.0, 50.0, 5.02, 50.02]
            _write_layout(raw, "gp", bounds)
            _write_synthetic_osm(raw, bounds)
            src = raw / "context-sources" / "osm-surroundings.json"
            doc = json.loads(src.read_text())
            cx, cy, dx, dy = 5.01, 50.01, 0.003, 0.003
            doc["ways"] += [
                # a public street the lap runs along, continuing past the corner
                {"id": "6", "tags": {"highway": "primary"}, "coords": [[cx - dx, cy - dy], [cx + dx * 1.8, cy - dy]]},
                # a road that only crosses the lap stays whole
                {"id": "7", "tags": {"highway": "residential"}, "coords": [[cx, cy + dy * 0.8], [cx, cy + dy * 1.2]]},
            ]
            src.write_text(json.dumps(doc))
            cfg = {"margin_m": 100, "surroundings": dict(source="osm", simplify_m=0)}
            ctxlib.build_context(slug="test", raw=raw, layouts=["gp"], cfg=cfg, write=True)
            sur = json.loads((raw / "context" / "surroundings.geojson").read_text())
            roads = {f["properties"]["osm_id"]: f["geometry"]["coordinates"]
                     for f in sur["features"] if f["properties"]["class"] == "access_road"}
            self.assertGreater(min(lon for lon, _ in roads[6]), cx + dx)  # only the part off the lap
            self.assertEqual(len(roads[7]), 2)

    def test_missing_tile_refused(self):
        with tempfile.TemporaryDirectory() as td:
            raw = Path(td) / "raw"
            bounds = [5.0, 50.0, 5.02, 50.02]
            _write_layout(raw, "gp", bounds)
            _write_synthetic_terrain(raw, bounds)
            tile = next((raw / "context-sources" / "terrain" / "14").glob("*.png"))
            tile.unlink()
            with self.assertRaises(ValueError) as cm:
                ctxlib.build_context(slug="test", raw=raw, layouts=["gp"],
                                     cfg={"margin_m": 100, "terrain": dict(zoom=14)},
                                     write=False)
            self.assertIn("coverage incomplete", str(cm.exception))

    def test_no_context_is_valid(self):
        with tempfile.TemporaryDirectory() as td:
            raw = Path(td) / "raw"
            _write_layout(raw, "gp", [0, 0, 1, 1])
            errs, warns, infos = [], [], []
            ctxlib.check_context(raw, {"slug": "x", "layouts": [{"id": "gp", "geometry": {"centerline": "layers/gp.geojson"}}]},
                                 errs, warns, infos)
            self.assertEqual(errs, [])
            self.assertTrue(any("none" in i for i in infos))


if __name__ == "__main__":
    unittest.main()
