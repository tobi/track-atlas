from lib.dsl import Track, osm

t = Track(
    "mexico-city",
    "Autodromo Hermanos Rodriguez",
    aka=["Mexico City"],
    country="MX",
    series=["f1"],
    location=dict(
        lat=19.4042,
        lon=-99.0907,
        locality="Mexico City",
        region="CDMX",
        timezone="America/Mexico_City",
    ),
    osm=osm([19.3742, -99.1207, 19.4342, -99.0607], relation=16251935),
    lovely=dict(gp="f12025/mexico.json"),
)

# -- gp --------------------------------------------------------------------
lap = t.layout(
    "gp",
    "Grand Prix Circuit",
    length_m=4304,
    direction="clockwise",
    lovely="gp",
    # The OSM relation centerline starts at an arbitrary member node ~260 m before the
    # timing line: every Lovely marker (measured from the timing line) sat ~0.060 lap
    # before its real apex. Pin start/finish to the relation's `finish` node (OSM node
    # 5070396402) so the Lovely lap fractions line up with the measured apexes.
    start_finish=dict(marker=0.0, location=[-99.094920, 19.406287]),
)
lap.summary(
    "OSM relation 16251935's member order starts ~266 m before the timing line, so with no OSM "
    "corner-name matches every Lovely marker sat ~0.060 lap before its real apex (T1/T4/T5 landed on "
    "the approach straights). Pinned start/finish to the relation's `finish` node (old outline fraction "
    "0.0616): all 17 markers now fall within ~45 m of their measured curvature apexes, directions all "
    "agree with the geometry, and pit in/out line up with the OSM Pit Lane ways. T10-12/T14-16 are "
    "officially numbered only, so they stay numbered.",
)
lap.corner(
    1,
    driver="Esses",
    official="Esses Moisés Solana",
    complex="Esses",
    direction="right",
    scale=2,
)
lap.corner(
    2,
    driver="Esses",
    official="Esses Moisés Solana",
    complex="Esses",
    direction="left",
    scale=3,
)
lap.corner(
    3,
    driver="Esses",
    official="Esses Moisés Solana",
    complex="Esses",
    direction="right",
    scale=3,
)
lap.corner(4, driver="Ese del Lago", official="Ese del Lago", direction="left", scale=2)
lap.corner(5, driver="Ese del Lago", official="Ese del Lago", direction="right", scale=2)
lap.corner(6, driver="Horquilla", official="Horquilla", direction="right", scale=1)
lap.corner(
    7,
    driver="Esses del Bosque",
    official="Esses del Bosque",
    complex="Esses del Bosque",
    direction="left",
    scale=3,
)
lap.corner(
    8,
    driver="Esses del Bosque",
    official="Esses del Bosque",
    complex="Esses del Bosque",
    direction="right",
    scale=5,
)
lap.corner(
    9,
    driver="Esses del Bosque",
    official="Esses del Bosque",
    complex="Esses del Bosque",
    direction="left",
    scale=4,
)
lap.corner(10, driver="Turn 10", direction="right", scale=5)
lap.corner(11, driver="Turn 11", direction="left", scale=5)
lap.corner(12, driver="Turn 12", direction="right", scale=3)
lap.corner(13, driver="Foro Sol", official="Foro Sol", direction="left", scale=1)
lap.corner(14, driver="Turn 14", direction="right", scale=2)
lap.corner(15, driver="Turn 15", direction="left", scale=6)
lap.corner(16, driver="Turn 16", direction="right", scale=2)
lap.corner(17, driver="Peraltada", official="Peraltada", direction="right", scale=5)

# Facility context sidecars (docs/CONTEXT.md): terrain contours + mapped surroundings.
t.context(
    margin_m=450,
    terrain=dict(zoom=14, interval_m=5, major_interval_m=25),
    surroundings=dict(source="osm"),
)
