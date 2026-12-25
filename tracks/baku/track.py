from lib.dsl import Track, osm

t = Track(
    "baku",
    "Baku City Circuit",
    aka=["Baku"],
    country="AZ",
    series=["f1"],
    location=dict(lat=40.3725, lon=49.8533, locality="Baku", region="Baku", timezone="Asia/Baku"),
    osm=osm([40.3425, 49.8233, 40.4025, 49.8833], relation=11266687),
    lovely=dict(gp="f12025/baku-azerbaijan.json"),
)

# -- gp --------------------------------------------------------------------
lap = t.layout(
    "gp",
    "Grand Prix Circuit",
    length_m=6003,
    direction="anticlockwise",
    lovely="gp",
    start_finish=dict(marker=0.0, location=[49.8518716, 40.372245]),
)
lap.summary(
    "OSM relation centerline is now oriented to the declared anticlockwise race direction (generate.py), "
    "and start/finish is pinned to the real timing line [49.8518716, 40.372245] beside the Pit Lane, so "
    "all 20 corners sit on their curvature apexes (<=70 m, most <20 m). Directions/scales are the true "
    "racing data from Lovely + curvature; earlier direction overrides derived from the reversed outline "
    "are reverted. Turns 8-11 (Castle Section) are the only named corners drivers use; everything else "
    "is officially numbered, and Lovely's T-number labels were placeholders and are cleared.",
)
lap.corner(1, driver=None, official=None, direction="left", scale=2)
lap.corner(2, driver=None, official=None, direction="left", scale=2)
lap.corner(3, driver=None, official=None, direction="left", scale=2)
lap.corner(4, driver=None, official=None, direction="right", scale=2)
lap.corner(5, driver=None, official=None, direction="left", scale=2)
lap.corner(6, driver=None, official=None, direction="right", scale=2)
lap.corner(7, driver=None, official=None, direction="right", scale=2)
lap.corner(8, driver="Castle", official=None, complex="Castle Section", direction="left", scale=1)
lap.corner(9, driver="Castle", official=None, complex="Castle Section", direction="right", scale=2)
lap.corner(10, driver="Castle", official=None, complex="Castle Section", direction="left", scale=3)
lap.corner(11, driver="Castle", official=None, complex="Castle Section", direction="right", scale=3)
lap.corner(12, driver=None, official=None, direction="left", scale=2)
lap.corner(13, driver=None, official=None, direction="left", scale=3)
lap.corner(14, driver=None, official=None, direction="left", scale=5)
lap.corner(15, driver=None, official=None, direction="left", scale=3)
lap.corner(16, driver=None, official=None, direction="left", scale=2)
lap.corner(17, driver=None, official=None, direction="right", scale=6)
lap.corner(18, driver=None, official=None, direction="left", scale=5)
lap.corner(19, driver=None, official=None, direction="right", scale=4)
lap.corner(20, driver=None, official=None, direction="right", scale=5)

# Facility context sidecars (docs/CONTEXT.md): terrain contours + mapped surroundings.
t.context(
    margin_m=450,
    # floor: below the Caspian surface is sea floor
    terrain=dict(zoom=14, interval_m=5, major_interval_m=25, min_elevation_m=-25),
    surroundings=dict(source="osm"),
)
