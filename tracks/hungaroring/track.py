from lib.dsl import Track, osm

t = Track(
    "hungaroring",
    "Hungaroring",
    aka=["Budapest"],
    country="HU",
    series=["f1"],
    location=dict(
        lat=47.5789,
        lon=19.2486,
        locality="Mogyorod",
        region="Pest",
        timezone="Europe/Budapest",
    ),
    osm=osm([47.5489, 19.2186, 47.6089, 19.2786], relation=284557),
    lovely=dict(gp="f12025/hungaroring.json"),
)

# -- gp --------------------------------------------------------------------
lap = t.layout(
    "gp",
    "Grand Prix Circuit",
    length_m=4381,
    direction="clockwise",
    lovely="gp",
    # The OSM relation centerline starts at the pit-lane end of the main straight,
    # not on the timing line: Lovely's markers (measured from the timing line)
    # consequently sat ~0.044 lap (~190 m) before their real corners. Pin
    # start/finish to the main-straight point at old output fraction 0.0472 so the
    # Lovely lap fractions line up with the actual apexes.
    start_finish=dict(marker=0.0, location=[19.248435, 47.578859]),
)
lap.summary(
    "Hungaroring's corners are officially numbered and drivers use the numbers; only T6-T7 carries a "
    "colloquial name (the Chicane). T8's Lovely label 'T8' was a placeholder and is cleared. The OSM relation "
    "origin was not the timing line, so every Lovely marker sat ~0.044 lap (~190 m) before its apex, landing "
    "on the previous corner or the approach straight; pinning start/finish to the main-straight point (old "
    "fraction 0.0472) puts all 14 markers within 35 m of their curvature apexes and pit in/out in place. "
    "All directions agree with the curvature; curated scales T1=2, T2=3, T3=4, T4=4, T5=3, T9=3, T10=3, "
    "T11=4, T12=3, T13=2, T14=2.",
)
lap.corner(
    1,
    driver="Turn 1",
    official="Turn 1",
    direction="right",
    scale=2,
    error="Lovely scale 1 says hairpin; T1 is a ~140 deg slow right over 210 m, not a true hairpin - scale 2",
)
lap.corner(
    2,
    driver="Turn 2",
    official="Turn 2",
    direction="left",
    scale=3,
    error="Lovely scale 1 is wrong - T2 is a long ~120 deg medium-speed downhill left, not a hairpin",
)
lap.corner(
    3,
    driver="Turn 3",
    official="Turn 3",
    direction="right",
    scale=4,
    error="Lovely scale 3 slightly tight - T3 is a fast uphill right (~55 deg), scale 4",
)
lap.corner(
    4,
    driver="Turn 4",
    official="Turn 4",
    direction="left",
    scale=4,
    error="Lovely scale 3 slightly tight - T4 is a very fast left kink, one of the quickest corners here",
)
lap.corner(
    5,
    driver="Turn 5",
    official="Turn 5",
    direction="right",
    scale=3,
    error="Lovely scale 3 kept - long medium ~100 deg right at the top of the circuit",
)
lap.corner(
    6,
    driver="Chicane",
    official="Turn 6",
    complex="Chicane",
    direction="right",
    scale=2,
    error="First half of the T6/T7 chicane",
)
lap.corner(
    7,
    driver="Chicane",
    official="Turn 7",
    complex="Chicane",
    direction="left",
    scale=2,
    error="Second half of the T6/T7 chicane",
)
lap.corner(
    8,
    driver=None,
    official="Turn 8",
    direction="left",
    scale=3,
    error="Lovely label 'T8' is a placeholder, not a name - cleared",
)
lap.corner(
    9,
    driver="Turn 9",
    official="Turn 9",
    direction="right",
    scale=3,
    error="Lovely scale 2 slightly tight - flowing medium ~90 deg right, scale 3",
)
lap.corner(
    10,
    driver="Turn 10",
    official="Turn 10",
    direction="left",
    scale=3,
    error="Lovely scale 3 kept - medium left at the bottom of the hill",
)
lap.corner(
    11,
    driver="Turn 11",
    official="Turn 11",
    direction="right",
    scale=4,
    error="Lovely scale 2 too tight - very fast right (~75 deg over 225 m), scale 4",
)
lap.corner(
    12,
    driver="Turn 12",
    official="Turn 12",
    direction="right",
    scale=3,
    error="Lovely scale 2 slightly tight - medium ~95 deg right, scale 3",
)
lap.corner(
    13,
    driver="Turn 13",
    official="Turn 13",
    direction="left",
    scale=2,
    error="Lovely scale 1 too severe - long slow ~145 deg left over 220 m, not a hairpin; scale 2",
)
lap.corner(
    14,
    driver="Turn 14",
    official="Turn 14",
    direction="right",
    scale=2,
    error="Lovely scale 1 too severe - long ~100 deg right onto the main straight, scale 2",
)

# Facility context sidecars (docs/CONTEXT.md): terrain contours + mapped surroundings.
t.context(
    margin_m=450,
    terrain=dict(zoom=14, interval_m=5, major_interval_m=25),
    surroundings=dict(source="osm"),
)
