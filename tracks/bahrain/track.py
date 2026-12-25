from lib.dsl import Track, osm

t = Track(
    "bahrain",
    "Bahrain International Circuit",
    aka=["Sakhir"],
    country="BH",
    series=["wec", "f1"],
    location=dict(
        lat=26.0326,
        lon=50.5106,
        locality="Sakhir",
        region="Southern Governorate",
        timezone="Asia/Bahrain",
    ),
    external_ids=dict(imsa_data="bahrain"),
    osm=osm([26.0026, 50.4806, 26.0626, 50.5406], relation=11987743),
    lovely=dict(gp="lmu/bahrain-international-circuit.json"),
)

# -- gp --------------------------------------------------------------------
lap = t.layout(
    "gp",
    "Grand Prix Circuit",
    length_m=5412,
    direction="clockwise",
    lovely="gp",
    # The OSM relation in the bbox is the Endurance layout (6.3 km), so the lap
    # is stitched from the "Grand Prix Circuit" ways; that stitch starts at the
    # east end of the back straight, ~0.23 lap away from the timing line, not on
    # it. Lovely's lap fractions are measured from the real timing line, so pin
    # start/finish to the point on the main straight the separately mapped OSM
    # Pit Lane flanks (way 187123422, old output fraction 0.2345). Every Lovely
    # corner marker then lands within ~55 m of its curvature apex.
    start_finish=dict(marker=0.0, location=[50.5104, 26.030349]),
)
lap.summary(
    "Lap origin was the stitched OSM way start (east end of the back straight), ~0.235 lap ahead of the "
    "timing line, so every Lovely marker sat far from its real corner (T4/T5 landed on straights, T14 on the "
    "sweeping left); pinned start/finish onto the main straight where the OSM Pit Lane flanks it (old fraction "
    "0.2345) and all 15 markers now sit within 55 m of their curvature apexes, directions matching curvature. "
    "Curated from Lovely: T7 direction left (Lovely had right), scales T1=2, T2=3, T8=2, T11=3, T14=2. "
    "Only Turn 1 has a published official name (Michael Schumacher Corner); the other turns carry no circuit "
    "names, so they stay numbered.",
)
lap.corner(
    1,
    number=1,
    official="Michael Schumacher Corner",
    direction="right",
    scale=2,
    error="Lovely scale 1 treats it as a hairpin; it is a ~90 deg heavy-braking right (curvature ~130 deg over 125 m), scale 2 fits",
)
lap.corner(
    2,
    number=2,
    direction="left",
    scale=3,
    error="Lovely scale 4 too fast - T2 is a medium-speed left taken in sequence with T1/T3; 3 fits better",
)
lap.corner(3, number=3, direction="right", scale=6)
lap.corner(4, number=4, direction="right", scale=2)
lap.corner(5, number=5, direction="left", scale=6)
lap.corner(6, number=6, direction="right", scale=5)
lap.corner(
    7,
    number=7,
    direction="left",
    scale=5,
    error="Lovely direction was right; the centerline turns left (~57 deg) here",
)
lap.corner(
    8,
    number=8,
    direction="right",
    scale=2,
    error="Lovely scale 1 says hairpin; it is a tight right (~150 deg over 220 m) but not a full hairpin, scale 2",
)
lap.corner(9, number=9, direction="left", scale=4)
lap.corner(10, number=10, direction="left", scale=1)
lap.corner(
    11,
    number=11,
    direction="left",
    scale=3,
    error="Lovely scale 4 a touch fast - long loaded medium-speed left, 3 fits better",
)
lap.corner(12, number=12, direction="right", scale=5)
lap.corner(13, number=13, direction="right", scale=3)
lap.corner(
    14,
    number=14,
    direction="right",
    scale=2,
    error="Lovely scale 3 too fast - T14 is a slow ~90 deg right before the final kink, scale 2",
)
lap.corner(15, number=15, direction="right", scale=6)

# Facility context sidecars (docs/CONTEXT.md): terrain contours + mapped surroundings.
t.context(
    margin_m=450,
    # floor: sea, lake and flat-ground noise
    terrain=dict(zoom=14, interval_m=5, major_interval_m=25, min_elevation_m=1),
    surroundings=dict(source="osm"),
)
