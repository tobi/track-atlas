from lib.dsl import Track, osm

t = Track(
    "indianapolis",
    "Indianapolis Motor Speedway",
    aka=["IMS", "The Brickyard"],
    country="US",
    series=["imsa"],
    location=dict(
        lat=39.795,
        lon=-86.2346,
        locality="Speedway, Indiana",
        region="Indiana",
        timezone="America/Indiana/Indianapolis",
    ),
    external_ids=dict(imsa_data="indianapolis"),
    osm=osm([39.765, -86.2646, 39.825, -86.2046], relation=20573734),
    lovely=dict(gp="iracing/indianapolis-2022-road.json"),
)
t.surface()
t.bridge(
    "right",
    0.1,
    0.167,
    "pit exit lane merges beside the front straight without a painted line; the imagery edge follows the pit lane's outer side",
)
t.bridge(
    "left",
    0.125,
    0.167,
    "the oval continues past road-course T1; no painted line, the imagery edge wanders onto the oval",
)

# -- gp --------------------------------------------------------------------
lap = t.layout("gp", "Road Course", length_m=3925, direction="clockwise", lovely="gp")

# Directions and severities from the measured geometry (raw/surface-gp.json). The
# Lovely iracing source carries neither. Direction is the sign of each measured
# curvature peak; scale follows the modelled GT3 lap: 1-2 slow, 3 medium,
# 4 high-speed, 5 flat-out kink.
lap.corner(1, direction="right", scale=1)    # R19, 91 km/h (slow)
lap.corner(2, direction="left", scale=2)     # R43, 94 km/h (slow)
lap.corner(3, direction="right", scale=4)    # R100 kink, 131 km/h
lap.corner(4, direction="right", scale=3)    # R37, 106 km/h
lap.corner(5, direction="left", scale=4)     # R38, 172 km/h, flat
lap.corner(6, direction="right", scale=5)    # R38 kink, 177 km/h
lap.corner(7, direction="left", scale=1)     # R18, 88 km/h (slowest on the lap)
lap.corner(8, direction="right", scale=3)    # R53, 109 km/h
lap.corner(9, direction="left", scale=3)     # R48, 107 km/h
lap.corner(10, direction="right", scale=3)   # R27, 108 km/h
lap.corner(11, direction="right", scale=5)   # R87 kink, 192 km/h
lap.corner(12, direction="right", scale=3)   # R25, 105 km/h
lap.corner(13, direction="left", scale=1)    # R22, 88 km/h (slow)
lap.corner(14, direction="right", scale=5)   # R71 kink, 178 km/h, back onto the oval
lap.summary(
    "Measured on indiana-2025 orthoimagery (0.37 m CE95). Directions and severities are filled from the "
    "measured curvature and the modelled GT3 lap (Lovely's iracing source has neither); the OSM ways "
    "confirm the numbering (IMS Road Course - Corner 5 / Corner 6). Corner names stay numbered: neither "
    "OSM nor Lovely names any corner of the road course, and IMS publishes none. Front straight / T1 "
    "entry (0.10-0.167) is bridged on both edges (pit-exit merge on the right, the oval continuing past "
    "T1 on the left), which is the whole of the 75 % edge visibility; no unnamed curvature peaks remain."
)

# Facility context sidecars (docs/CONTEXT.md): terrain contours + mapped surroundings.
t.context(
    margin_m=450,
    terrain=dict(zoom=14, interval_m=5, major_interval_m=25),
    surroundings=dict(source="osm"),
)
