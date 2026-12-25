from lib.dsl import Track, osm

t = Track(
    "montreal",
    "Circuit Gilles Villeneuve",
    aka=["Montreal"],
    country="CA",
    series=["f1"],
    location=dict(
        lat=45.5035,
        lon=-73.5227,
        locality="Montreal, Quebec",
        region="Quebec",
        timezone="America/Toronto",
    ),
    external_ids=dict(imsa_data="montreal"),
    osm=osm([45.4735, -73.5527, 45.5335, -73.4927], relation=284595),
    lovely=dict(gp="f12025/montreal.json"),
)

# -- gp --------------------------------------------------------------------
# The OSM relation 284595 carries a single main_track way whose node order
# starts at the relation's role=start node 265680811 — 0.1174 lap (512 m) before
# the real start/finish line on the pit straight. With that origin every
# f12025 corner marker sat 140-490 m off its corner (T1/T2 "Senna S", T8/T9,
# T10 hairpin, T13/T14 all landed on straights) and the OSM pit-lane way
# (0.0121 -> 0.2096) missed the Lovely pitentry/pitexit (0.8937/0.0849).
# Pinning start/finish at the true timing line (old lap fraction 0.1174) makes
# all 14 Lovely markers land within ~7 m of the centerline curvature peaks in
# the direction Lovely declares, and the OSM pit-lane endpoints then coincide
# with Lovely's pitentry/pitexit. Not a surveyed timing line.
lap = t.layout(
    "gp",
    "Grand Prix Circuit",
    length_m=4361,
    direction="clockwise",
    lovely="gp",
    start_finish=dict(
        marker=0.0,
        location=[-73.522739, 45.500183],
        note="True timing line on the pit straight; the OSM relation's role=start node 265680811 is 0.1174 lap (512 m) early. Placed so the Lovely f12025 markers land on the centerline curvature peaks and the OSM pit-lane way endpoints match Lovely's pitentry (0.8937) / pitexit (0.0849).",
    ),
)
lap.summary(
    "Upstream f12025 lap fractions were measured from the real timing line while the OSM relation started at its role=start node 512 m earlier, which put T1/T2, T8/T9, T10 and T13/T14 on straights; the lap origin is now pinned to the timing line, so all 14 markers sit within ~7 m of the centerline curvature peaks. The earlier curatorial note that 'all directions are inverted' was wrong and has been reverted: the centerline curvature confirms Lovely's own directions (T1 left into the Senna S, T2 the 172-degree right; T5 right; T10 the 190-degree right hairpin L'Epingle; T13 right / T14 left final chicane). T1-T2 grouped as the Senna S complex, T8-T9 as the Pont de la Concorde complex (Lovely names only T8; both apexes are one right-left chicane), T13-T14 as the Wall of Champions complex; T10 official 'L'Epingle' / driver 'The Hairpin'. T3-T7, T11 and T12 have no established names in the available sources and stay numbered; scales follow the curvature apex candidates. Remaining verify warning is a false positive: T12 is the flat-out right kink on the run to the final chicane (R~275 m, 7.5 degrees), whose curvature peak sits below the 70 m smoothing / 65th-percentile apex-candidate threshold, so no candidate exists near 0.735 and the marker is already on the kink.",
)
lap.corner(
    1,
    driver="Senna S",
    official="Senna S",
    complex="Senna S",
    direction="left",
    scale=2,
)
lap.corner(
    2,
    driver="Senna S",
    official="Senna S",
    complex="Senna S",
    direction="right",
    scale=1,
)
lap.corner(3, driver=None, direction="right", scale=2)
lap.corner(4, driver=None, direction="left", scale=2)
lap.corner(5, driver=None, direction="right", scale=3)
lap.corner(6, driver=None, direction="left", scale=1)
lap.corner(7, driver=None, direction="right", scale=2)
lap.corner(
    8,
    driver="Pont de la Concorde",
    official="Pont de la Concorde",
    complex="Pont de la Concorde",
    direction="right",
    scale=2,
)
lap.corner(
    9,
    driver="Pont de la Concorde",
    official="Pont de la Concorde",
    complex="Pont de la Concorde",
    direction="left",
    scale=2,
)
lap.corner(
    10,
    driver="The Hairpin",
    official="L'Épingle",
    direction="right",
    scale=1,
)
lap.corner(11, driver=None, direction="left", scale=4)
lap.corner(12, driver=None, direction="right", scale=6)
lap.corner(
    13,
    driver="Wall of Champions",
    official="Wall of Champions",
    complex="Wall of Champions",
    direction="right",
    scale=2,
)
lap.corner(
    14,
    driver="Wall of Champions",
    official="Wall of Champions",
    complex="Wall of Champions",
    direction="left",
    scale=2,
)

# Facility context sidecars (docs/CONTEXT.md): terrain contours + mapped surroundings.
t.context(
    margin_m=450,
    terrain=dict(zoom=14, interval_m=5, major_interval_m=25),
    surroundings=dict(source="osm"),
)
