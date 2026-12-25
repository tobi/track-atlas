from lib.dsl import Track, osm

t = Track(
    "las-vegas",
    "Las Vegas Strip Circuit",
    aka=["Las Vegas"],
    country="US",
    series=["f1"],
    location=dict(
        lat=36.1147,
        lon=-115.1683,
        locality="Las Vegas, Nevada",
        region="Nevada",
        timezone="America/Los_Angeles",
    ),
    osm=osm([36.0847, -115.1983, 36.1447, -115.1383], relation=16696508),
    lovely=dict(gp="f12025/las-vegas.json"),
)

# -- gp --------------------------------------------------------------------
lap = t.layout(
    "gp",
    "Grand Prix Circuit",
    length_m=6201,
    direction="anticlockwise",
    lovely="gp",
    # The OSM relation centerline starts at the relation's `start` node (92 m past the finish line):
    # every Lovely marker sat ~0.015 lap (~90 m) past its apex. Pin start/finish to the relation's
    # `finish` node (OSM node 13016217985) so the Lovely lap fractions line up with the measured apexes.
    start_finish=dict(marker=0.0, location=[-115.162560, 36.108665]),
)
lap.summary(
    "T3 carried corrupt upstream data (marker 0.9007 put it on the Harmon Ave straight between T16 and "
    "T17, and its coordinate sat ~260 m off the lap); it is restored to the first right-hand apex of the "
    "T3/T4 complex (marker 0.0908, between T2 and T4 as in Lovely's range). The OSM relation origin is "
    "its `start` node, 92 m past the timing line, so all Lovely markers sat ~0.015 lap ahead of their "
    "apexes; pinning start/finish to the `finish` node puts 16 of 17 markers within ~100 m of a measured "
    "curvature apex. T13 is the flat-out left bend of the Strip straight (scale 6): the OSM geometry "
    "curves gently left (~680-830 m radius) through the Strip, below the curvature apex detector's "
    "threshold, so no apex candidate is reported there and the T13 'away from curvature peak' warning is "
    "a false positive (its marker sits inside the bend). T7/T13/T15/T16 scales and T12/T14 colloquial "
    "names were corrected earlier; the circuit has no official corner names, so numbered names are correct.",
)
lap.corner(
    3,
    official="Turn 3",
    direction="right",
    scale=3,
    marker=0.0908,
    error="Lovely marker 0.9007 was corrupt (placed T3 on the Harmon Ave straight between T16 and T17, "
    "~260 m off the lap); restored to the T3 apex at 0.0908 between T2 (0.0685) and T4 (0.1078)",
)
lap.corner(6, official="Turn 6", complex="Sphere section", direction="left", scale=4)
lap.corner(
    7,
    official="Turn 7",
    complex="Sphere section",
    direction="left",
    scale=2,
    error="scale 1 (hairpin) looks too severe — T7 is a slow-medium left in the Sphere wiggle, ~2 is more appropriate",
)
lap.corner(8, official="Turn 8", complex="Sphere section", direction="right", scale=2)
lap.corner(9, official="Turn 9", complex="Sphere section", direction="left", scale=2)
lap.corner(12, driver="Strip entry", official="Turn 12", direction="left", scale=2)
lap.corner(
    13,
    official="Turn 13",
    direction="left",
    scale=6,
    error="scale 5 is slightly strong — this is a flat-out curvature of the Strip straight rather than a real corner; 6 (barely a deflection) fits better",
)
lap.corner(14, driver="End of the Strip", official="Turn 14", direction="left", scale=2)
lap.corner(
    15,
    official="Turn 15",
    direction="right",
    scale=5,
    error="scale 3 looks too severe — outline geometry through T15 is nearly straight; it is a fast right kink on exit of T14, scale ~5",
)
lap.corner(
    16,
    official="Turn 16",
    direction="left",
    scale=5,
    error="scale 3 looks too severe — like T15 this is a flat kink onto the Harmon Avenue straight, scale ~5",
)

# Facility context sidecars (docs/CONTEXT.md): terrain contours + mapped surroundings.
t.context(
    margin_m=450,
    terrain=dict(zoom=14, interval_m=5, major_interval_m=25),
    surroundings=dict(source="osm"),
)
