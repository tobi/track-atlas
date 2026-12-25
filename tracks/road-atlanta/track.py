from lib.dsl import Track, osm

t = Track(
    "road-atlanta",
    "Michelin Raceway Road Atlanta",
    aka=["Road Atlanta"],
    country="US",
    series=["imsa"],
    location=dict(
        lat=34.1413,
        lon=-83.8173,
        locality="Braselton, Georgia",
        region="Georgia",
        timezone="America/New_York",
    ),
    external_ids=dict(imsa_data="road-atlanta"),
    osm=osm([34.1113, -83.8473, 34.1713, -83.7873]),
    lovely=dict(gp="iracing/roadatlanta-full.json"),
)
t.surface()

# -- gp --------------------------------------------------------------------
lap = t.layout("gp", "Full Course", length_m=4088, direction="clockwise", lovely="gp")
lap.corner(1, code="1", official=None, driver=None, direction="right", marker=0.0858, scale=3)
lap.corner(2, code="2", official=None, driver=None, direction="left", marker=0.1713, scale=4)
lap.corner(3, code="3", official=None, driver=None, direction="right", marker=0.1856, scale=3)
lap.corner(4, code="4", official=None, driver=None, direction="left", marker=0.2209, scale=4)
lap.corner(
    5,
    code="Esses",
    official="The Esses",
    driver="The Esses",
    direction="right",
    marker=0.2559,
    scale=4,
)
lap.corner(6, code="5", official=None, driver=None, direction="left", marker=0.3323, scale=3)
lap.corner(7, code="6", official=None, driver=None, direction="right", marker=0.4718, scale=3)
lap.corner(8, code="7", official=None, driver=None, direction="right", marker=0.5092, scale=1)
lap.corner(9, code="8", official=None, driver=None, direction="left", marker=0.5638, scale=6)
lap.corner(10, code="9", official=None, driver=None, direction="right", marker=0.7213, scale=6)
lap.corner(
    11,
    code="10A",
    official=None,
    driver=None,
    direction="left",
    marker=0.842,
    scale=2,
    complex="Turn 10",
)
lap.corner(
    12,
    code="10B",
    official=None,
    driver=None,
    direction="right",
    marker=0.8617,
    scale=3,
    complex="Turn 10",
)
lap.corner(13, code="11", official=None, driver=None, direction="right", marker=0.8985, scale=3)
lap.corner(14, code="12", official=None, driver=None, direction="right", marker=0.9574, scale=3)
lap.unnamed(
    0.3045,
    "right",
    "part_of_corner",
    "second right of The Esses: inside OSM 'The Esses' way 0.2478-0.3378, after the R76 right of T5 (0.2637) and the L84 left between them; left edge bridged 0.296-0.316",
)
lap.unnamed(
    0.7044,
    "left",
    "artefact",
    "edge wiggle on the back straight where the left edge is bridged (0.693-0.706); pairs with the R78 lobe at 0.6995; the OSM/seed centerline is straight (R>5000 m) here",
)
lap.summary(
    "Lovely (iRacing) 14 corners; measured placement puts every corner on its curvature peak except Turn 8 (item 9) and Turn 9 (item 10). "
    "Both are flat back-straight kinks (R334 and R178), so the curvature apex check finds no peak near them and warns about their markers. "
    "Turn 9's measured placement lands on an R78 edge-wobble at 0.6989 (offset -88 m from its 0.7213 marker) rather than the real R178 kink at 0.7208: "
    "the matcher prefers the tighter peak and the left edge there is bridged; the marker is right, the measured entry/apex/exit are not trustworthy. "
    "The code 'Esses' makes the numbered layer 'Turn Esses': Lovely gives that corner no number and the next left is Turn 5. "
    "Remaining warnings are the low edge visibility (75% left, 78% right) and the lidar reference accuracy, intrinsic to the NAIP/GA lidar sources."
)

# Facility context sidecars (docs/CONTEXT.md): terrain contours + mapped surroundings.
t.context(
    margin_m=450,
    terrain=dict(zoom=14, interval_m=5, major_interval_m=25),
    surroundings=dict(source="osm"),
)
