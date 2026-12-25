from lib.dsl import Track, osm

t = Track(
    "virginia-international-raceway",
    "Virginia International Raceway",
    aka=["VIR"],
    country="US",
    series=["imsa"],
    location=dict(
        lat=36.5618,
        lon=-79.2046,
        locality="Alton, Virginia",
        region="Virginia",
        timezone="America/New_York",
    ),
    external_ids=dict(imsa_data="virginia-international-raceway"),
    osm=osm([36.5318, -79.2346, 36.5918, -79.1746], relation=15765486),
    lovely=dict(gp="iracing/virginia-2022-full.json"),
)
t.surface()

# -- gp --------------------------------------------------------------------
lap = t.layout(
    "gp",
    "Full Course",
    length_m=5262,
    direction="clockwise",
    lovely="gp",
    start_finish=dict(
        location=[-79.206308, 36.56884],
        note="Pinned at the OSM-alignment origin so the curated replace_corners markers (geometry fractions on this frame) cannot move it; the Lovely Horseshoe/Left Hook/South Bend/Oak Tree/Roller Coaster ranges center on the measured peaks with no systematic shift. Not a surveyed timing line.",
    ),
)
lap.corners([
    dict(
        number=1,
        driver="Horseshoe",
        official="Horseshoe",
        marker=0.0735,
        direction="right",
        scale=2,
    ),
    dict(number=2, marker=0.1311, direction="left", scale=4),
    dict(
        number=3,
        driver="NASCAR",
        official="NASCAR Bend",
        marker=0.1556,
        direction="left",
        scale=3,
    ),
    dict(
        number=4,
        driver="Left Hook",
        official="Left Hook",
        marker=0.1946,
        direction="left",
        scale=2,
    ),
    dict(number=5, marker=0.2075, direction="right", scale=3),
    dict(number=6, marker=0.2332, direction="right", scale=3),
    dict(number=7, driver="Snake", official="Snake", marker=0.2681, direction="left", scale=4),
    dict(
        number=8,
        driver="Climbing Esses",
        official="Climbing Esses",
        marker=0.3535,
        direction="left",
        scale=5,
        complex="Climbing Esses",
    ),
    dict(
        number=9,
        driver="Climbing Esses",
        official="Climbing Esses",
        marker=0.3786,
        direction="right",
        scale=5,
        complex="Climbing Esses",
    ),
    dict(
        number=10,
        driver="Climbing Esses",
        official="Climbing Esses",
        marker=0.3961,
        direction="left",
        scale=5,
        complex="Climbing Esses",
    ),
    dict(
        number=11,
        driver="Climbing Esses",
        official="Climbing Esses",
        marker=0.41,
        direction="right",
        scale=4,
        complex="Climbing Esses",
    ),
    dict(
        number=12,
        driver="South Bend",
        official="South Bend",
        marker=0.4551,
        direction="left",
        scale=4,
    ),
    dict(
        number=13,
        driver="Oak Tree",
        official="Oak Tree Curve",
        marker=0.5309,
        direction="right",
        scale=2,
    ),
    dict(
        number=14,
        driver="Roller Coaster",
        official="Roller Coaster",
        marker=0.7803,
        direction="right",
        scale=3,
        complex="Roller Coaster",
    ),
    dict(
        number=15,
        driver="Roller Coaster",
        official="Roller Coaster",
        marker=0.7964,
        direction="left",
        scale=4,
        complex="Roller Coaster",
    ),
    dict(
        number=16,
        driver="Hog Pen",
        official="Hog Pen",
        marker=0.8392,
        direction="left",
        scale=4,
        complex="Hog Pen",
    ),
    dict(
        number=17,
        driver="Hog Pen",
        official="Hog Pen",
        marker=0.8547,
        direction="right",
        scale=4,
        complex="Hog Pen",
    ),
])
lap.unnamed(
    0.0838,
    "right",
    "part_of_corner",
    "second apex of T1 Horseshoe (R50, -76 deg; OSM Horseshoe way 0.0614-0.1088)",
)
lap.unnamed(
    0.2449,
    "left",
    "part_of_corner",
    "first lobe of T7 Snake (R75, +29 deg; OSM Snake way 0.2255-0.2703)",
)
lap.unnamed(
    0.5139,
    "right",
    "part_of_corner",
    "first apex of T13 Oak Tree (R47, -63 deg) before its R24 apex at 0.5309",
)
lap.unnamed(
    0.8797,
    "right",
    "part_of_corner",
    "exit right of T17 Hog Pen curving onto the front straight (R75, -30 deg; OSM Hog Pen way 0.837-0.892); the third right of the complex, no separate bend",
)
lap.summary(
    "Lovely's iracing list had eight declared directions against the geometry, markers on wiggles or "
    "nowhere near a peak, and names in the wrong places ('Climbing Esses' on two rights, an invented "
    "'Spiral'). Replaced with the 17 measured bends, each marker on its measured peak (NAIP midline, "
    "raw/surface-gp.json) and named from the OSM raceway ways where they name a corner (Horseshoe, "
    "NASCAR Bend, Left Hook, Snake, South Bend, Oak Tree Curve, Roller Coaster, Hog Pen). T8-T11 carry "
    "the official 'Climbing Esses' name of the OSM climb; the OSM ways 'Up Hill' (0.3357-0.3431) and "
    "'Fish Hook' (0.3879-0.3970) are single lobes of that sequence and were not adopted as corner names. "
    "T2, T5 and T6 are named in no source and stay numbered; 'Madison Avenue' and 'Spiral' are straights "
    "/ the Patriot Course, not Full Course corners. The 4 unnamed curvature peaks (0.084, 0.2449, 0.5139, "
    "0.8797) are second lobes of T1, T7, T13 and T17 (lap.unnamed in track.py). Remaining verify warning "
    "'adjacent repeated named corners not merged in corner_complexes' (Climbing Esses T8-T11, Roller "
    "Coaster T14-T15, Hog Pen T16-T17) is a false positive on a measured layout: the model-derived Corner "
    "Complexes layer drops kink/high_speed corners by design, so these fast multi-apex complexes cannot be "
    "members; complex= is curated on every member and the naming is right."
)

# Facility context sidecars (docs/CONTEXT.md): terrain contours + mapped surroundings.
t.context(
    margin_m=450,
    terrain=dict(zoom=14, interval_m=5, major_interval_m=25),
    surroundings=dict(source="osm"),
)
