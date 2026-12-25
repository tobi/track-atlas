from lib.dsl import Track, osm

t = Track(
    "suzuka",
    "Suzuka International Racing Course",
    aka=["Suzuka"],
    country="JP",
    series=["f1"],
    location=dict(lat=34.8431, lon=136.541, locality="Suzuka, Mie", region="Mie", timezone="Asia/Tokyo"),
    osm=osm([34.8131, 136.511, 34.8731, 136.571], relation=284570),
    lovely=dict(gp="f12025/suzuka.json"),
)

# -- gp --------------------------------------------------------------------
# Upstream f12025 lap fractions were ~67 m late: the only OSM-named anchor was
# the '130R' way centroid (not its apex), so the fitted offset dragged the whole
# frame off. Re-aligning against the centerline curvature apexes (all 18 corners
# match in direction at delta = -0.0115 lap) gives the true timing line below.
lap = t.layout(
    "gp",
    "Grand Prix Circuit",
    length_m=5807,
    direction="clockwise",
    lovely="gp",
    start_finish=dict(marker=0.0, location=[136.538617, 34.845009]),
)
lap.summary(
    "Centerline curvature confirms the upstream f12025 corner directions: Degner 1/2 (T8, T9) and T10 are all right-handers, so the earlier curatorial note that they should be left was wrong and has been reverted. Corner 15 (130R) kept at scale 5. Upstream lap origin was ~67 m late (aligned to the OSM '130R' way centroid); start/finish pinned to the real timing line so every corner marker sits on its curvature apex (all within ~27 m). Added T12 '200R' and renamed T18 from 'Chicane' to 'Last Curve' (the chicane is T16-T17); T10 has no established name and stays numbered.",
)
lap.corner(1, driver="Turn 1", official="First Corner", direction="right", scale=3)
lap.corner(2, driver="Turn 2", official="Second Corner", direction="right", scale=4)
lap.corner(
    3,
    driver="S Curves",
    official="S Curves",
    complex="S Curves",
    direction="left",
    scale=3,
)
lap.corner(
    4,
    driver="S Curves",
    official="S Curves",
    complex="S Curves",
    direction="right",
    scale=3,
)
lap.corner(
    5,
    driver="S Curves",
    official="S Curves",
    complex="S Curves",
    direction="left",
    scale=3,
)
lap.corner(
    6,
    driver="S Curves",
    official="S Curves",
    complex="S Curves",
    direction="right",
    scale=4,
)
lap.corner(7, driver="Dunlop", official="Dunlop Curve", direction="left", scale=4)
lap.corner(
    8,
    driver="Degner 1",
    official="Degner Curve 1",
    complex="Degner",
    direction="right",
    scale=3,
)
lap.corner(
    9,
    driver="Degner 2",
    official="Degner Curve 2",
    complex="Degner",
    direction="right",
    scale=2,
)
# T10 is the right-hand kink before the hairpin; no established name, so the
# 'T10' placeholder from f12025 is cleared back to the numbered layer.
lap.corner(
    10,
    driver="Turn 10",
    official="Turn 10",
    direction="right",
    scale=4,
)
lap.corner(11, driver="Hairpin", official="Hairpin", direction="left", scale=1)
lap.corner(12, driver="200R", official="200R", direction="right", scale=5)
lap.corner(
    13,
    driver="Spoon",
    official="Spoon Curve",
    complex="Spoon",
    direction="left",
    scale=3,
)
lap.corner(
    14,
    driver="Spoon",
    official="Spoon Curve",
    complex="Spoon",
    direction="left",
    scale=3,
)
lap.corner(
    15,
    driver="130R",
    official="130R",
    direction="left",
    scale=5,
    error="corner 15 scale should be 5 not 4 - this is one of F1's fastest corners",
)
lap.corner(
    16,
    driver="Casio Triangle",
    official="Casio Triangle",
    complex="Casio Triangle",
    direction="right",
    scale=2,
)
lap.corner(
    17,
    driver="Casio Triangle",
    official="Casio Triangle",
    complex="Casio Triangle",
    direction="left",
    scale=2,
)
lap.corner(18, driver="Last Curve", official="Last Curve", direction="right", scale=3)

# Facility context sidecars (docs/CONTEXT.md): terrain contours + mapped surroundings.
t.context(
    margin_m=450,
    terrain=dict(zoom=14, interval_m=5, major_interval_m=25),
    surroundings=dict(source="osm"),
)
