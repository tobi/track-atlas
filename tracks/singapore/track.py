from lib.dsl import Track, osm

t = Track(
    "singapore",
    "Marina Bay Street Circuit",
    aka=["Singapore", "Marina Bay"],
    country="SG",
    series=["f1"],
    location=dict(
        lat=1.2914,
        lon=103.864,
        locality="Singapore",
        region="Singapore",
        timezone="Asia/Singapore",
    ),
    osm=osm([1.2614, 103.834, 1.3214, 103.894], relation=421263),
    lovely=dict(gp="f12025/singapore.json"),
)

# -- gp --------------------------------------------------------------------
# The OSM relation loop starts on the Republic Boulevard straight (near the
# Singapore Flyer), ~337 m before the real start/finish line on the pit straight,
# and with no OSM-named corner there was no anchor to correct it: every Lovely
# lap-fraction marker sat 337 m off its corner. Fitting the 19 markers against
# the centerline curvature apexes (18/19 match in direction at delta = +0.0678
# lap) gives the timing line below. With it, the Lovely pit entry/exit land
# exactly on the OSM 'Pit Lane' way's split and merge.
lap = t.layout(
    "gp",
    "Grand Prix Circuit",
    length_m=4940,
    direction="anticlockwise",
    lovely="gp",
    start_finish=dict(marker=0.0, location=[103.864359, 1.290421]),
)
lap.summary(
    "Upstream f12025 lap fractions were ~337 m early relative to the OSM relation "
    "centerline (which was digitised from the Republic Boulevard straight, not the "
    "timing line): start/finish pinned to the curvature-aligned timing line so all "
    "19 corner markers, both pit markers (now on the OSM pit-lane entry/merge) and "
    "the sector boundaries line up. T19 direction fixed to left: the centerline "
    "turns left off the Republic Boulevard straight onto the pit straight (upstream "
    "had right). Cleared the 'T2'..'T19' placeholder driver labels from f12025 for "
    "the corners that have no real name.",
)
lap.corner(1, driver="Sheares", official="Sheares Turn", direction="left", scale=1)
lap.corner(2, driver=None, official=None, direction="right", scale=4)
lap.corner(3, driver=None, official=None, direction="left", scale=3)
lap.corner(4, driver=None, official=None, direction="left", scale=6)
lap.corner(5, driver=None, official=None, direction="right", scale=3)
lap.corner(6, driver=None, official=None, direction="right", scale=6)
lap.corner(7, driver="Memorial", official="Memorial Corner", direction="left", scale=2)
lap.corner(8, driver="Stamford", official="Stamford Corner", direction="right", scale=2)
lap.corner(9, driver="Padang", official="Padang Corner", direction="left", scale=2)
lap.corner(10, driver="Singapore Sling", official="Singapore Sling", direction="left", scale=2)
lap.corner(11, driver=None, official=None, direction="right", scale=3)
lap.corner(12, driver=None, official=None, direction="left", scale=3)
lap.corner(13, driver=None, official=None, direction="left", scale=1)
lap.corner(14, driver="Connaught", official="Connaught Drive", direction="right", scale=2)
lap.corner(15, driver=None, official=None, direction="left", scale=4)
lap.corner(16, driver="Anderson Bridge", official="Anderson Bridge", direction="right", scale=2)
lap.corner(17, driver="Esplanade", official="Esplanade Drive", direction="left", scale=3)
lap.corner(
    18,
    driver="Raffles Boulevard",
    official="Raffles Boulevard",
    direction="left",
    scale=2,
)
lap.corner(19, driver=None, official=None, direction="left", scale=2)

# Facility context sidecars (docs/CONTEXT.md): terrain contours + mapped surroundings.
t.context(
    margin_m=450,
    # floor: sea, lake and flat-ground noise
    terrain=dict(zoom=14, interval_m=5, major_interval_m=25, min_elevation_m=1),
    surroundings=dict(source="osm"),
)
