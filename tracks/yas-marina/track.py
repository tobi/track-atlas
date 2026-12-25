from lib.dsl import Track, osm

t = Track(
    "yas-marina",
    "Yas Marina Circuit",
    aka=["Abu Dhabi"],
    country="AE",
    series=["f1"],
    location=dict(
        lat=24.4672,
        lon=54.6031,
        locality="Abu Dhabi",
        region="Abu Dhabi",
        timezone="Asia/Dubai",
    ),
    external_ids=dict(imsa_data="yas-marina"),
    osm=osm([24.4372, 54.5731, 24.4972, 54.6331], relation=11378665),
    lovely=dict(gp="f12025/abu-dhabi.json"),
)

# -- gp --------------------------------------------------------------------
lap = t.layout(
    "gp",
    "Grand Prix Circuit",
    length_m=5281,
    direction="anticlockwise",
    lovely="gp",
    start_finish=dict(marker=0.0, location=[54.60415, 24.469797]),
)
lap.summary(
    "OSM relation lap starts mid-sequence, so the lap origin is pinned to the start/finish line alongside the OSM pit lane (Lovely lap-fraction alignment puts every corner on its curvature apex). Numeric 'T1/T2/...' driver labels from Lovely are cleared so corners display as numbered; T5 keeps its 'Hotel' driver nickname.",
)
lap.corner(5, driver="Hotel", official="Turn 5", direction="left", scale=1)
lap.corner(6, driver="Turn 6", official="Turn 6", direction="left", scale=1)
lap.corner(7, driver="Turn 7", official="Turn 7", direction="right", scale=2)
lap.corner(8, driver="Turn 8", official="Turn 8", direction="left", scale=4)
lap.corner(9, driver="Turn 9", official="Turn 9", direction="left", scale=2)
lap.corner(11, driver="Turn 11", official="Turn 11", direction="right", scale=3)
lap.corner(12, driver="Turn 12", official="Turn 12", direction="right", scale=2)
lap.corner(13, driver="Turn 13", official="Turn 13", direction="left", scale=2)
lap.corner(14, driver="Turn 14", official="Turn 14", direction="left", scale=2)
lap.corner(15, driver="Turn 15", official="Turn 15", direction="right", scale=3)
lap.corner(16, driver="Turn 16", official="Turn 16", direction="right", scale=3)

# Clear Lovely's numeric-only driver labels (T1, T2, ...): drivers just say the turn number.
lap.corner(1, driver=None)
lap.corner(2, driver=None)
lap.corner(3, driver=None)
lap.corner(4, driver=None)
lap.corner(10, driver=None)

# Facility context sidecars (docs/CONTEXT.md): terrain contours + mapped surroundings.
t.context(
    margin_m=450,
    # floor: sea, lake and flat-ground noise
    terrain=dict(zoom=14, interval_m=5, major_interval_m=25, min_elevation_m=1),
    surroundings=dict(source="osm"),
)
