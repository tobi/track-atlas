from lib.dsl import Track, osm

t = Track(
    "shanghai",
    "Shanghai International Circuit",
    aka=["Shanghai"],
    country="CN",
    series=["f1"],
    location=dict(
        lat=31.3389,
        lon=121.2197,
        locality="Jiading, Shanghai",
        region="Shanghai",
        timezone="Asia/Shanghai",
    ),
    osm=osm([31.3089, 121.1897, 31.3689, 121.2497], relation=2094941),
    lovely=dict(gp="f12025/shanghai.json"),
)

# -- gp --------------------------------------------------------------------
lap = t.layout("gp", "Grand Prix Circuit", length_m=5451, direction="clockwise", lovely="gp")
lap.summary(
    "Centerline curvature confirms every upstream f12025 corner direction: "
    "T1-T2 right (the tightening double-right), T3-T4 left, T5-T6 right, T7 left, "
    "T8 right, T9-T11 left, T12-T13 right, T14-T15 right, T16 left. The earlier "
    "curatorial note claiming direction errors on T5, T6, T10, T13 and T15 was "
    "mistaken and has been reverted; those five directions are restored to the "
    "geometrically correct right/right/left/right/right. T1 stays at scale 2 "
    "(slow tightening right, curvature radius ~90 m). Shanghai does not name its "
    "corners, so all 16 stay on the numbered layer. The T5 apex marker is correct "
    "(6 m from the curvature peak at 0.2447) but that fast ~140 m radius bend sits "
    "below the curvature-apex detector's p65 threshold, so verify/check_apexes "
    "warn 'T5 242 m from apex' - a false positive of the detector, not a marker error.",
)
lap.corner(1, driver=None, official=None, direction="right", scale=2)
lap.corner(2, driver=None, official=None, direction="right", scale=3)
lap.corner(3, driver=None, official=None, direction="left", scale=2)
lap.corner(4, driver=None, official=None, direction="left", scale=3)
lap.corner(5, driver=None, official=None, direction="right", scale=5)
lap.corner(6, driver=None, official=None, direction="right", scale=1)
lap.corner(7, driver=None, official=None, direction="left", scale=6)
lap.corner(8, driver=None, official=None, direction="right", scale=5)
lap.corner(9, driver=None, official=None, direction="left", scale=2)
lap.corner(10, driver=None, official=None, direction="left", scale=3)
lap.corner(11, driver=None, official=None, direction="left", scale=2)
lap.corner(12, driver=None, official=None, direction="right", scale=3)
lap.corner(13, driver=None, official=None, direction="right", scale=4)
lap.corner(14, driver=None, official=None, direction="right", scale=1)
lap.corner(15, driver=None, official=None, direction="right", scale=6)
lap.corner(16, driver=None, official=None, direction="left", scale=3)

# Facility context sidecars (docs/CONTEXT.md): terrain contours + mapped surroundings.
t.context(
    margin_m=450,
    # floor: sea, lake and flat-ground noise
    terrain=dict(zoom=14, interval_m=5, major_interval_m=25, min_elevation_m=1),
    surroundings=dict(source="osm"),
)
