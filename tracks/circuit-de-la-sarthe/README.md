# Circuit de la Sarthe — Le Mans 24h

![circuit-de-la-sarthe poster](raw/render/circuit-de-la-sarthe.png)

**Status: measured.** Track edges, midline and all 21 corners (entry / apex /
exit) measured from IGN open data at **1.44 m CE95** absolute, 0.15 m
relative.

- **Layout:** `24h` — Circuit des 24 Heures, 13.626 km, clockwise.
- **Country:** FR · **Centroid:** 47.95, 0.2247 · **Wikidata:** Q270760

## Data state

| field | state |
|-------|-------|
| corners (names) | ✅ 21/21 — all named across the 3 layers + complexes |
| corner coordinates | ✅ 21/21 placed on the measured curvature (apex, entry, exit) |
| pit entry/exit | ✅ from Lovely |
| sectors | ✅ 3 |
| slow zones | ✅ 9 zones (zones lentes, 80 km/h, since 2014), each starting at a marshal post of the 2026 regulations, read from the orthophoto to about 5 m; `warning_start` is the post before (see below) |
| straights | ✅ incl. Hunaudières |
| outline geometry | ✅ measured midline + edges (BD ORTHO 2022 on LiDAR HD); the OSM relation (full lap incl. D338) is only the seed |

## Measured surface

- **Imagery** IGN BD ORTHO 2022 (20 cm, RGB + IRC; accuracy not stated by
  IGN). **Reference** IGN LiDAR HD (spec 0.50 m RMSE = 0.87 m CE95).
  **Datum** RGF93 -> ITRF2014 @ 2026.0 (0.92 m NE). The imagery sits 0.67 m from
  the lidar and the local shift varies 0.4-0.5 m around the lap (a mosaic of
  flights), so registration (1.15 m) dominates the 1.44 m budget; per-section
  registration is the way under 1 m. See docs/SOURCES.md.
- **Markers.** Lovely's LMU markers are rounded to 0.01 lap (136 m); T3-T5,
  T7, T8, T14, T15 and T18-T21 are pinned in `track.py` to the measured peaks
  (the chicanes each carry one number, on their entry apex; the other lobes are
  reviewed `part_of_corner`).
- **Bridges** (`t.bridge` in `track.py`): Tertre Rouge exit (a lane line), a
  lay-by on the Hunaudières, the Karting run-off, and two junctions before the
  Ford chicanes, where the imagery edge followed the wrong line.
- Model GT3 lap 229.97 s, 290 km/h top speed (no elevation).

## Slow zones

- **Definition.** 2026 supplementary regulations, Art. 14.9 and Appendix 11: a
  zone starts at a main marshal post (MP) and ends where the next one starts.
  Overtaking is banned from the post before it (`warning_start`).
- **Positions.** White marks painted across the track edges at the posts, read on
  the midline in BD ORTHO 2022; about 5 m along the lap. Exceptions: MP4 (end of
  SZ1) is under the Dunlop footbridge and rests on the 2016 imagery, 6 m; MP35
  (warning of SZ1) has no mark and is read off the official maps, 60 m.
  Coordinates, posts and accuracy are in `track.py` and the layer's provenance.
- **Checks.** Measured from the finish line, the three zone boundaries with a
  distance on the Al Kamel map V3-2026 (INT1, Porsche In, Porsche Out) agree
  within 3 m, and the official sector times of LMP2 laps give 192-251 km/h
  through every zone.
- **Lap origin.** The atlas lap starts on the grid, 115 m after the official
  finish line and 30 m before the start line, clockwise. SZ1 starts at the finish
  line, so it is two items: `sz1_before_origin` (0.9915-1) and `sz1` (0-0.0679).
  To convert an official distance d: `(d / 13625.7 + 0.99154) mod 1`.

## Known gaps / TODO

- The timing sectors still come from Lovely's rounded LMU fractions, counted from
  the finish line: S1 ends 123 m and S2 211 m after the official loops.
- The D338 / D140 public-road sections are measured as the full road width.
- Elevation (LiDAR HD has 0.10 m spec altimetry) is not yet used by the
  racing model.

## Complexes

- **Dunlop** (T1–2) · **Mulsanne Straight Chicanes** (T7–8) ·
  **Indianapolis / Arnage** (T11–12) · **Porsche Curves** (T14–17) ·
  **Ford Chicanes** (T18–20)

## Regenerate

```bash
python scripts/import.py circuit-de-la-sarthe   # refresh raw/
uv run python scripts/measure_surface.py circuit-de-la-sarthe  # network: IGN WMS + LiDAR HD
uv run python scripts/generate.py circuit-de-la-sarthe        # rebuild track.json + layers/
```
