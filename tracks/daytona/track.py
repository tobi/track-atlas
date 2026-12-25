from lib.dsl import Track, osm

t = Track(
    "daytona",
    "Daytona International Speedway",
    aka=["Daytona"],
    country="US",
    series=["imsa"],
    location=dict(
        lat=29.1851,
        lon=-81.0707,
        locality="Daytona Beach, Florida",
        region="Florida",
        timezone="America/New_York",
    ),
    external_ids=dict(imsa_data="daytona"),
    osm=osm([29.1551, -81.1007, 29.2151, -81.0407], relation=5254136),
    lovely=dict(gp="iracing/daytona-2011-road.json"),
)
t.surface()

# -- gp --------------------------------------------------------------------
lap = t.layout(
    "gp",
    "Road Course",
    length_m=5729,
    direction="anticlockwise",
    lovely="gp",
    centerline="relation",
    start_finish=dict(
        location=[-81.072622, 29.1879],
        note="Pinned where the Lovely corner markers line up with the measured curvature peaks (T1, T2, International Horseshoe, the Kink, West Horseshoe, Bus Stop, NASCAR 3-4 within ~40 m); the OSM-derived origin was on the back straight. Not a surveyed timing line.",
    ),
    pit=dict(
        entry=0.94685,
        exit=0.1543,
        note="Pit entry/exit projected from the endpoints of the OSM pit-lane ways (352067003 'Pit Lane' along the frontstretch and 198465570 'Road Course Pit Lane', which rejoins before the International Horseshoe).",
    ),
)
lap.summary(
    "Daytona road course runs anticlockwise on the measured midline; all 12 corners are placed on measured curvature peaks (T5 West Horseshoe right, T6/T7/T12 left). T6 is a slow R24 left, so its scale was lowered from 5 to 1 to match the geometry. T8-T11 carry the official Le Mans Chicane name from the OSM 'Le Mans Chicane' way (the Bus Stop complex). Pit entry/exit are projected from the OSM Road Course Pit Lane / Pit Lane way endpoints (entry 0.947, exit 0.155). T12 represents the NASCAR 3-4 banking as one long kink (range 0.80-0.87). Unnamed measured peaks are reviewed in lap.unnamed().",
)
lap.corner(1, driver="Turn 1", official="Turn 1", direction="left", scale=2)
lap.corner(2, driver="Turn 2", official="Turn 2", direction="left", scale=3)
lap.corner(
    3,
    driver="International Horseshoe",
    official="International Horseshoe",
    direction="right",
    scale=1,
)
lap.corner(4, driver="The Kink", official="Turn 4 (Kink)", direction="left", scale=5)
lap.corner(5, driver="West Horseshoe", official="West Horseshoe", direction="right", scale=2)
lap.corner(6, driver="NASCAR 1", official="Turn 6 (NASCAR Turn 1)", direction="left", scale=1)
lap.corner(7, driver="NASCAR 2", official="Turn 7 (NASCAR Turn 2)", direction="left", scale=5)
lap.corner(
    8,
    driver="Bus Stop entry",
    official="Le Mans Chicane",
    complex="Bus Stop (Le Mans Chicane)",
    direction="left",
    scale=4,
)
lap.corner(
    9,
    driver="Bus Stop",
    official="Le Mans Chicane",
    complex="Bus Stop (Le Mans Chicane)",
    direction="right",
    scale=3,
)
lap.corner(
    10,
    driver="Bus Stop",
    official="Le Mans Chicane",
    complex="Bus Stop (Le Mans Chicane)",
    direction="right",
    scale=3,
)
lap.corner(
    11,
    driver="Bus Stop exit",
    official="Le Mans Chicane",
    complex="Bus Stop (Le Mans Chicane)",
    direction="left",
    scale=4,
)
lap.corner(
    12,
    driver="NASCAR 3",
    official="Turn 12 (NASCAR Turns 3-4)",
    direction="left",
    scale=5,
)
lap.unnamed(
    0.0521,
    "left",
    "artefact",
    "30 deg left lobe at the pit-lane split, where the left edge follows the pit apron; OSM Road Course Pit Lane diverges here at 0.055",
)
lap.unnamed(0.0563, "right", "artefact", "other half of the pit-split pair at the Road Course Pit Lane divergence")
lap.unnamed(
    0.1133,
    "right",
    "unnumbered_bend",
    "flat -27 deg right bend (R57) before T2; real (the OSM centerline bends right here too) but not numbered",
)
lap.unnamed(
    0.291,
    "left",
    "artefact",
    "14 deg left lobe over 23 m in the West Horseshoe turn-in braking zone where the measured edge width widens from 9 to 15 m; OSM centerline is straight/turning right here",
)
lap.unnamed(
    0.4089,
    "left",
    "part_of_corner",
    "second apex of T6 NASCAR 1: the left (R45) that merges the infield section onto the NASCAR 1 banking",
)
lap.unnamed(
    0.5633,
    "left",
    "artefact",
    "isolated 13 deg left lobe over 25 m on the backstretch where the measured width narrows from 19.5 to 12 m; OSM centerline straight here (R>500 m)",
)

# Facility context sidecars (docs/CONTEXT.md): terrain contours + mapped surroundings.
t.context(
    margin_m=450,
    terrain=dict(zoom=14, interval_m=5, major_interval_m=25),
    surroundings=dict(source="osm"),
)
