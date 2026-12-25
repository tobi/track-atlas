#!/usr/bin/env python3
"""Render SVG/PNG previews of the context sidecars with the active track overlaid.

Two views per facility:
  overview  whole facility bounds — major contours + overview surroundings
  detail    corner-scale window around one corner — all contours + all surroundings

Usage:
    uv run python scripts/preview_context.py spa-francorchamps road-atlanta --out /tmp/oma-context-previews
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

COLORS = {
    "bg": "#0b1016",
    "contour_major": "#8b9bb0", "contour_minor": "#566373",
    "access_road": "#8fa0b3", "service_road": "#7b8797", "path": "#5c6877",
    "pit_lane": "#c084fc", "alternate_track": "#6b7280",
    "barrier": "#64748b", "kerb": "#3f4a5a", "building": "#4b5a6b", "grandstand": "#7c8ea3",
    "runoff": "#6b614f", "parking": "#4e5d6e",
    "track": "#f1f5f9", "track_shadow": "#0b1016", "corner": "#ffd84d",
    "text": "#94a3b8", "dim": "#556171",
}


def _escape(s: str) -> str:
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;"))


def _to_path(coords, tx, ty) -> str:
    pts = [f"{tx(lon):.1f},{ty(lat):.1f}" for lon, lat in coords]
    return "M" + "L".join(pts)


def render_view(track: dict, lo: dict, terrain: dict | None, surroundings: dict | None,
                box_bounds: list[float], *, title: str, subtitle: str, overview: bool,
                width: int = 1400) -> str:
    w, s, e, n = box_bounds
    lat_mid = (s + n) / 2.0
    k = math.cos(math.radians(lat_mid))
    aspect = ((n - s) / ((e - w) * k)) if (e - w) > 0 else 1.0
    width = int(width)
    height = int(max(240, min(1400, round(width * aspect))))
    pad = 26
    W, H = width - 2 * pad, height - 2 * pad

    def tx(lon: float) -> float:
        return pad + (lon - w) / (e - w) * W

    def ty(lat: float) -> float:
        return pad + (n - lat) / (n - s) * H

    def in_box(lo_, la_):
        return w - 1e-4 <= lo_ <= e + 1e-4 and s - 1e-4 <= la_ <= n + 1e-4

    parts: list[str] = []
    parts.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
                 f'viewBox="0 0 {width} {height}" font-family="Inter,Helvetica,Arial,sans-serif">')
    parts.append(f'<rect width="{width}" height="{height}" fill="{COLORS["bg"]}"/>')
    # contour lines (minor first, then major)
    if terrain:
        for want, key, sw, op in (("minor", "contour_minor", 0.8, 0.34), ("major", "contour_major", 1.15, 0.62)):
            if overview and want == "minor":
                continue
            for f in terrain.get("features", []):
                p = f.get("properties") or {}
                if p.get("class") != want:
                    continue
                coords = f["geometry"]["coordinates"]
                if not any(in_box(lon, lat) for lon, lat in coords):
                    continue
                parts.append(f'<path d="{_to_path(coords, tx, ty)}" fill="none" stroke="{COLORS[key]}" '
                             f'stroke-width="{sw}" stroke-opacity="{op}" stroke-linecap="round"/>')
    # surroundings: fills first, then lines
    if surroundings:
        feats = surroundings.get("features", [])
        if overview:
            feats = [f for f in feats if (f.get("properties") or {}).get("overview")]
        for geom_type in ("Polygon", "LineString"):
            for f in feats:
                g = f.get("geometry") or {}
                if g.get("type") != geom_type:
                    continue
                p = f.get("properties") or {}
                cls = p.get("class", "building")
                color = COLORS.get(cls, "#64748b")
                if geom_type == "Polygon":
                    ring = g["coordinates"][0]
                    if not any(in_box(lon, lat) for lon, lat in ring):
                        continue
                    parts.append(f'<path d="{_to_path(ring, tx, ty)}Z" fill="{color}" '
                                 f'fill-opacity="{0.55 if overview else 0.42}" stroke="{color}" '
                                 f'stroke-width="0.7" stroke-opacity="0.8"/>')
                else:
                    coords = g["coordinates"]
                    if not any(in_box(lon, lat) for lon, lat in coords):
                        continue
                    sw = {"access_road": 1.7, "pit_lane": 1.8, "alternate_track": 1.3,
                          "service_road": 1.1, "path": 0.9, "barrier": 0.8,
                          "kerb": 0.6}.get(cls, 1.0)
                    dash = ' stroke-dasharray="4 3"' if cls in ("alternate_track", "barrier") else ""
                    op = 0.45 if cls == "kerb" else 0.85
                    parts.append(f'<path d="{_to_path(coords, tx, ty)}" fill="none" stroke="{color}" '
                                 f'stroke-width="{sw}" stroke-opacity="{op}"{dash} stroke-linecap="round"/>')
    # active track overlay
    gj = json.loads((ROOT / "tracks" / track["slug"] / "raw" / lo["geometry"]["centerline"]).read_text())
    outline = next(f for f in gj["features"] if f.get("properties", {}).get("role") == "outline")
    ocoords = outline["geometry"]["coordinates"]
    parts.append(f'<path d="{_to_path(ocoords, tx, ty)}" fill="none" stroke="{COLORS["track_shadow"]}" '
                 f'stroke-width="5.5" stroke-opacity="0.9" stroke-linejoin="round"/>')
    parts.append(f'<path d="{_to_path(ocoords, tx, ty)}" fill="none" stroke="{COLORS["track"]}" '
                 f'stroke-width="2.6" stroke-linejoin="round"/>')
    # corners
    corners = next((p for p in lo.get("point_layers", []) if p.get("id") == "corners"), {"items": []})["items"]
    for c in corners:
        loc = (c.get("apex") or {}).get("location") or c.get("location")
        if not loc or not in_box(loc[0], loc[1]):
            continue
        cx, cy = tx(loc[0]), ty(loc[1])
        label = str(c.get("number") or c.get("code") or "")
        parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{3.2 if overview else 4}" '
                     f'fill="{COLORS["corner"]}" stroke="{COLORS["bg"]}" stroke-width="1"/>')
        if not overview:
            parts.append(f'<text x="{cx + 7:.1f}" y="{cy - 6:.1f}" font-size="11" '
                         f'fill="{COLORS["text"]}">{_escape("T" + str(label))}</text>')
    # start/finish
    sf = next((it for p in lo.get("point_layers", []) if p.get("id") == "layout_points"
               for it in p.get("items", []) if it.get("id") == "start_finish"), None)
    if sf and sf.get("location") and in_box(*sf["location"]):
        cx, cy = tx(sf["location"][0]), ty(sf["location"][1])
        parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="4.5" fill="none" stroke="{COLORS["track"]}" stroke-width="1.6"/>')
    # title + footer
    parts.append(f'<text x="{pad}" y="{height - 30}" font-size="15" font-weight="600" '
                 f'fill="{COLORS["text"]}">{_escape(title)}</text>')
    parts.append(f'<text x="{pad}" y="{height - 13}" font-size="10.5" '
                 f'fill="{COLORS["dim"]}">{_escape(subtitle)}</text>')
    parts.append("</svg>")
    return "\n".join(parts)


def preview_track(slug: str, out_dir: Path, width: int = 1400) -> list[Path]:
    raw = ROOT / "tracks" / slug / "raw"
    track = json.loads((raw / "track.json").read_text())
    ctx = track.get("context")
    if not ctx:
        raise SystemExit(f"[{slug}] no context block in track.json (configure t.context and generate)")
    lo = track["layouts"][0]
    layers = {l["id"]: l for l in ctx["layers"]}
    terrain = json.loads((raw / layers["terrain"]["file"]).read_text()) if "terrain" in layers else None
    surroundings = (json.loads((raw / layers["surroundings"]["file"]).read_text())
                    if "surroundings" in layers else None)
    bounds = ctx["bounds"]
    out_dir.mkdir(parents=True, exist_ok=True)

    # detail corner: the named corner nearest 25% of the lap (a corner-scale mid-lap view)
    corners = next((p for p in lo.get("point_layers", []) if p.get("id") == "corners"), {"items": []})["items"]
    named = []
    for c in corners:
        labels = c.get("labels") or {}
        nm = labels.get("driver") or labels.get("official")
        if nm and not str(nm).startswith("Turn ") and c.get("marker") is not None:
            named.append((abs(c["marker"] - 0.25), c, nm))
    target = None
    if named:
        _, c, nm = min(named, key=lambda x: x[0])
        target = (c, nm)
    elif corners:
        target = (corners[len(corners) // 2], None)
    w, s, e, n = bounds
    lat_mid = (s + n) / 2.0
    k = math.cos(math.radians(lat_mid))
    tmeta = (terrain or {}).get("metadata") or {}
    ints = tmeta.get("contour_interval_m") or {}
    minor_i, major_i = ints.get("minor"), ints.get("major")
    overview_svg = render_view(
        track, lo, terrain, surroundings, bounds, overview=True, width=width,
        title=f"{track['name']} · overview context preview",
        subtitle=(f"major contour lines every {major_i} m + overview surroundings (roads, pit lane, grandstands, large buildings) "
                  "· track outline overlaid · display context only, not survey geometry"))
    out_svg = out_dir / f"{slug}-overview.svg"
    out_svg.write_text(overview_svg)

    paths = [out_svg]
    detail_dir = None
    if target:
        c, cname = target
        loc = (c.get("apex") or {}).get("location") or c.get("location")
        if loc:
            radius_m = 260.0
            dlon = radius_m / (111320.0 * k)
            dlat = radius_m / 111320.0
            dw, ds, de, dn = loc[0] - dlon, loc[1] - dlat, loc[0] + dlon, loc[1] + dlat
            detail_dir = [dw, ds, de, dn]
            num = str(c.get("number") or c.get("code") or "")
            label = f"T{num}" + (f" {cname}" if cname else "")
            detail_svg = render_view(
                track, lo, terrain, surroundings, [dw, ds, de, dn], overview=False, width=width,
                title=f"{track['name']} · {label} · corner-scale context preview",
                subtitle=(f"all contours (minor {minor_i} m / major {major_i} m) + all mapped surroundings (service roads, "
                          "paths, barriers, kerbs, runoff, small buildings) · track outline overlaid · display context only"))
            out_detail = out_dir / f"{slug}-detail.svg"
            out_detail.write_text(detail_svg)
            paths.append(out_detail)

    # PNGs for convenient viewing
    try:
        import cairosvg
        for svg_path in list(paths):
            png_path = svg_path.with_suffix(".png")
            cairosvg.svg2png(url=str(svg_path), write_to=str(png_path))
            paths.append(png_path)
    except Exception as e:  # pragma: no cover - PNG is a convenience
        print(f"[{slug}] PNG export unavailable: {e}")
    return paths


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("slug", nargs="+")
    ap.add_argument("--out", type=Path, default=Path("/tmp/oma-context-previews"))
    ap.add_argument("--width", type=int, default=1400)
    args = ap.parse_args()
    for slug in args.slug:
        files = preview_track(slug, args.out, args.width)
        print(f"[{slug}] previews: " + ", ".join(str(p) for p in files))


if __name__ == "__main__":
    main()
