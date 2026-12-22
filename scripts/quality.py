#!/usr/bin/env python3
"""Quality ledger: one scorecard per track/layout, and the gap list that
ranks what to fix next.

Reads `tracks.jsonl` (the published dataset) and writes `quality.json` at the
repo root. `build_site.py` calls `compute()` and merges the same numbers into
`site/atlas.json`, so the site and the viewer can sort/filter by quality.

The score is a transparent 0-100 "depth" figure with four dimensions:

  geometry   40  measured edges & position (survey ≤0.5 m 40, measured ≤1.5 m
                 34, coarse measured 26) or an OSM lap (relation 14, stitched 8)
  naming     30  60 % official-name coverage + 40 % driver-name coverage
  placement  15  corners placed on a measured curvature peak (measured only)
  layers     15  timing sectors, corner ranges, corner complexes (4 each)
                 + 3 for any extra generated layer (microsectors, slow zones…)

It is a progress gauge, not a grade: a number-only street circuit is not
"worse" than a named one, it just has more left to fill in.

Usage:
    uv run python scripts/quality.py            # report + write quality.json
    uv run python scripts/quality.py --json     # dump the ledger to stdout
    uv run python scripts/quality.py monza      # one track
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

STANDARD_RANGES = ("timing_sectors", "corner_ranges", "corner_complexes")
EXTRA_LAYERS = ("imsa_microsectors", "slow_zones", "corner_apexes", "timing_loops", "speed_traps")

RUBRIC = {
    "geometry": {"max": 40, "measured_survey": 40, "measured": 34, "measured_coarse": 26,
                 "osm_relation": 14, "osm_stitched": 8},
    "naming": {"max": 30, "official_share": 0.6, "driver_share": 0.4},
    "placement": {"max": 15, "rule": "share of corners on a measured curvature peak"},
    "layers": {"max": 15, "standard": 4, "extra": 3},
}


def _corners(lo: dict) -> list[dict]:
    layer = next((p for p in lo.get("point_layers", []) if p.get("kind") == "corners")
                 or (), None)
    if layer is None:
        layer = next((p for p in lo.get("point_layers", []) if p.get("id") == "corners"), {"items": []})
    return layer.get("items", [])


def _layout_basis(track: dict, lo: dict) -> str:
    """measured | relation | stitched | centerline"""
    if lo.get("surface"):
        return "measured"
    for g in (track.get("provenance") or {}).get("geometry") or []:
        if g.get("layout") == lo.get("id") and g.get("selected"):
            return g["selected"]
    return (lo.get("geometry") or {}).get("basis") or "centerline"


def _reviewed_peaks(slug: str, layout_id: str | None) -> list[dict]:
    """Curator verdicts for unnamed curvature peaks (`lap.unnamed(...)`)."""
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from lib.config import load_overrides
        ov = load_overrides(slug)
    except Exception:
        return []
    out: list[dict] = []
    for key in ("*", layout_id):
        out += ((ov.get(key) or {}).get("surface_review") or {}).get("unnamed", [])
    return out


def _unreviewed_unnamed(slug: str, layout_id: str | None, s: dict) -> list[dict]:
    lap_m = s.get("lap_length_m") or 1.0
    reviews = _reviewed_peaks(slug, layout_id)
    out = []
    for u in s.get("unnamed_corners") or []:
        hit = any(
            v.get("direction") == u.get("direction")
            and abs(((float(v.get("marker", 0)) - u.get("marker", 0) + 0.5) % 1.0) - 0.5) * lap_m <= 25.0
            for v in reviews
        )
        if not hit:
            out.append(u)
    return out


def _layout_points(lo: dict) -> dict:
    layer = next((p for p in lo.get("point_layers", []) if p.get("id") == "layout_points"), {"items": []})
    return {it.get("id"): it for it in layer.get("items", [])}


def score_layout(track: dict, lo: dict) -> dict:
    cs = _corners(lo)
    total = len(cs)
    official = sum(1 for c in cs if (c.get("labels") or {}).get("official"))
    driver = sum(1 for c in cs if (c.get("labels") or {}).get("driver"))
    placed = sum(1 for c in cs if (c.get("placement") or {}).get("basis") == "curvature")

    s = lo.get("surface") or None
    measured = bool(s)
    ce95 = (s or {}).get("absolute_accuracy_ce95_m")
    basis = _layout_basis(track, lo)
    seen = ((s or {}).get("seen_fraction") or {}).get("both")

    # geometry 40
    if measured:
        geo = 40.0 if (ce95 is not None and ce95 <= 0.5) else 34.0 if (ce95 is not None and ce95 <= 1.5) else 26.0
    else:
        geo = 14.0 if basis == "relation" else 8.0

    # naming 30
    naming = 30.0 * (0.6 * official / total + 0.4 * driver / total) if total else 0.0

    # placement 15
    placement = 15.0 * placed / total if (measured and total) else 0.0

    # layers 15
    ranges = {r.get("id") for r in lo.get("range_layers", [])}
    points = {p.get("id") for p in lo.get("point_layers", [])}
    has_extra = bool((ranges | points) & set(EXTRA_LAYERS)) or any(
        r.get("id") not in STANDARD_RANGES for r in lo.get("range_layers", []))
    layers = sum(4.0 for r in STANDARD_RANGES if r in ranges) + (3.0 if has_extra else 0.0)

    dims = {"geometry": round(geo, 1), "naming": round(naming, 1),
            "placement": round(placement, 1), "layers": round(layers, 1)}
    score = round(sum(dims.values()), 1)

    lp = _layout_points(lo)
    pit_ok = all((lp.get(k) or {}).get("marker") is not None for k in ("pit_entry", "pit_exit"))

    gaps: list[str] = []
    if not measured:
        gaps.append("no measured surface (OSM trace)")
    else:
        if ce95 is not None and ce95 > 1.5:
            gaps.append(f"position: {ce95:.1f} m CE95 (above 1.5 m)")
        if seen is not None and seen < 0.8:
            gaps.append(f"edge visibility: {round(seen * 100)} % seen (below 80 %)")
        unnamed = len(_unreviewed_unnamed(track.get("slug", ""), lo.get("id"), s))
        if unnamed:
            gaps.append(f"unreviewed curvature peaks: {unnamed}")
    if total and official < total:
        gaps.append(f"official names: {total - official} of {total} missing")
    if total and driver < total:
        gaps.append(f"driver names: {total - driver} of {total} missing")
    if measured and placed < total:
        gaps.append(f"placement: {total - placed} corners off curvature peaks")
    if not pit_ok:
        gaps.append("pit entry/exit markers missing")
    if not has_extra:
        gaps.append("series layers: none (microsectors / slow zones)")

    return {
        "id": lo.get("id"),
        "name": lo.get("name"),
        "score": score,
        "dims": dims,
        "measured": measured,
        "ce95_m": round(ce95, 2) if ce95 is not None else None,
        "seen": round(seen, 3) if seen is not None else None,
        "geometry_basis": basis,
        "corners": total,
        "official": official,
        "driver": driver,
        "placed": placed,
        "layers": sorted(ranges | points),
        "gaps": gaps,
    }


def score_track(track: dict) -> dict:
    layouts = [score_layout(track, lo) for lo in track.get("layouts", [])]
    best = max(layouts, key=lambda l: l["score"]) if layouts else None
    loc = track.get("location") or {}
    return {
        "slug": track["slug"],
        "name": track.get("name"),
        "country": track.get("country"),
        "series": track.get("series", []),
        "locality": loc.get("locality"),
        "score": best["score"] if best else 0,
        "dims": best["dims"] if best else {},
        "measured": any(l["measured"] for l in layouts),
        "ce95_m": min((l["ce95_m"] for l in layouts if l["ce95_m"] is not None), default=None),
        "corners": sum(l["corners"] for l in layouts) // max(1, len(layouts)) if layouts else 0,
        "official": sum(l["official"] for l in layouts) // max(1, len(layouts)) if layouts else 0,
        "driver": sum(l["driver"] for l in layouts) // max(1, len(layouts)) if layouts else 0,
        "gaps": best["gaps"] if best else [],
        "layouts": layouts,
    }


def compute(root: Path = ROOT) -> dict:
    tracks = [json.loads(line) for line in (root / "tracks.jsonl").read_text().splitlines() if line.strip()]
    scored = [score_track(t) for t in tracks]
    scored.sort(key=lambda t: (t["score"], t["slug"]))

    corners = sum(t["corners"] for t in scored)
    official = sum(t["official"] for t in scored)
    driver = sum(t["driver"] for t in scored)
    measured = sum(1 for t in scored if t["measured"])

    gap_counts: dict[str, int] = {}
    for t in scored:
        for g in t["gaps"]:
            key = g.split(":")[0]
            gap_counts[key] = gap_counts.get(key, 0) + 1

    return {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "rubric": RUBRIC,
        "totals": {
            "tracks": len(scored),
            "measured": measured,
            "corners": corners,
            "official_names": official,
            "driver_names": driver,
            "mean_score": round(sum(t["score"] for t in scored) / max(1, len(scored)), 1),
            "gap_counts": dict(sorted(gap_counts.items(), key=lambda kv: (-kv[1], kv[0]))),
        },
        "tracks": scored,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("slug", nargs="?")
    ap.add_argument("--json", action="store_true", help="print the ledger JSON")
    ap.add_argument("--no-write", action="store_true")
    args = ap.parse_args()

    ledger = compute()
    if args.slug:
        t = next((x for x in ledger["tracks"] if x["slug"] == args.slug), None)
        if not t:
            sys.exit(f"unknown track: {args.slug}")
        if args.json:
            print(json.dumps(t, indent=2, ensure_ascii=False))
            return
        print(f"\n{t['name']} ({t['slug']})  score {t['score']:.1f}")
        for l in t["layouts"]:
            print(f"  [{l['id']}] score {l['score']:.1f}  dims {l['dims']}  "
                  f"names {l['driver']}/{l['corners']} driver, {l['official']}/{l['corners']} official"
                  + (f", {l['ce95_m']} m CE95" if l["measured"] else ""))
            for g in l["gaps"]:
                print(f"      - {g}")
        return

    if args.json:
        print(json.dumps(ledger, indent=2, ensure_ascii=False))
        return

    if not args.no_write:
        (ROOT / "quality.json").write_text(json.dumps(ledger, ensure_ascii=False, separators=(",", ":")) + "\n")

    tot = ledger["totals"]
    print(f"\ntracks: {tot['tracks']}  measured: {tot['measured']}  mean score: {tot['mean_score']:.1f}")
    print(f"corners: {tot['corners']}  official names: {tot['official_names']} "
          f"({100 * tot['official_names'] / max(1, tot['corners']):.0f}%)  "
          f"driver names: {tot['driver_names']} ({100 * tot['driver_names'] / max(1, tot['corners']):.0f}%)")
    print("\n== worst first ==")
    print(f"{'track':32} {'score':>5}  {'geo':>4} {'name':>5} {'place':>5} {'layer':>5}  top gap")
    for t in ledger["tracks"]:
        d = t["dims"]
        top = t["gaps"][0] if t["gaps"] else ""
        print(f"{t['slug']:32} {t['score']:5.1f}  {d.get('geometry', 0):4.0f} {d.get('naming', 0):5.0f} "
              f"{d.get('placement', 0):5.0f} {d.get('layers', 0):5.0f}  {top}")
    print("\n== gaps across tracks ==")
    for g, n in tot["gap_counts"].items():
        print(f"  {n:3}  {g}")
    if not args.no_write:
        print("\nwrote quality.json")


if __name__ == "__main__":
    main()
