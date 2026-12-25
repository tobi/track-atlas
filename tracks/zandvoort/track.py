from lib.dsl import Track, osm

t = Track(
    "zandvoort",
    "Circuit Zandvoort",
    aka=["Zandvoort"],
    country="NL",
    series=["f1"],
    location=dict(
        lat=52.3888,
        lon=4.5409,
        locality="Zandvoort",
        region="North Holland",
        timezone="Europe/Amsterdam",
    ),
    osm=osm([52.3588, 4.5109, 52.4188, 4.5709], relation=13545573),
    lovely=dict(gp="f12025/zandvoort.json"),
)

# -- gp --------------------------------------------------------------------
# The Lovely f12025 markers are relative to the true start/finish line, but the
# OSM relation starts 0.0764 lap earlier on the main straight.  Pin the start/
# finish on the centreline point aligned with the Lovely lap origin (raw
# fraction 0.9236 of the unrotated relation outline) so every Lovely marker
# lands on its real corner and the OSM Pitstraat endpoints match pit_entry/exit.
lap = t.layout(
    "gp",
    "Grand Prix Circuit",
    length_m=4259,
    direction="clockwise",
    lovely="gp",
    start_finish=dict(marker=0.0, location=[4.540826, 52.388921]),
)
lap.summary(
    "Start/finish pinned to the true timing line (OSM relation start node sits ~0.076 lap "
    "later on the main straight, which had shifted every Lovely corner by ~320 m and caused "
    "the T10/T14 apex warnings). Names corrected against OSM named raceway ways: T1 "
    "Tarzanbocht, T2 Gerlachbocht, T3 Hugenholtzbocht, T4 Hunserug, T5-T6 Rob Slotemakerbocht "
    "(complex), T10 CM.com bocht (old Vodafonebocht), T11-T12 Hans Ernst Bocht (complex; T11 "
    "was a duplicate Hugenholtzbocht), T14 Arie Luyendykbocht. T9 and T13 are officially "
    "unnamed (OSM: 'no name anymore'; T13 old names Gran Doradobocht/Kumhobocht, T9 formerly "
    "listed as Renault/Vodafone sponsor names) and are left numbered."
)
lap.corner(1, driver="Tarzan", official="Tarzanbocht", direction="right", scale=1)
lap.corner(2, driver="Gerlachbocht", official="Gerlachbocht", direction="right", scale=3)
lap.corner(3, driver="Hugenholtz", official="Hugenholtzbocht", direction="left", scale=1)
lap.corner(4, driver="Hunserug", official="Hunserug", complex=None, direction="right", scale=5)
lap.corner(5, driver="Rob Slotemakerbocht", official="Rob Slotemakerbocht", complex="Rob Slotemakerbocht", direction="left", scale=4)
lap.corner(6, driver="Rob Slotemakerbocht", official="Rob Slotemakerbocht", complex="Rob Slotemakerbocht", direction="right", scale=5)
lap.corner(7, driver="Scheivlak", official="Scheivlak", direction="right", scale=3)
lap.corner(8, driver="Mastersbocht", official="Mastersbocht", direction="right", scale=3)
lap.corner(9, driver=None, official=None, complex=None, direction="right", scale=2)
lap.corner(10, driver="CM.com bocht", official="CM.com bocht", direction="left", scale=1)
lap.corner(11, driver="Hans Ernst", official="Hans Ernst Bocht", complex="Hans Ernst", direction="right", scale=2)
lap.corner(12, driver="Hans Ernst", official="Hans Ernst Bocht", complex="Hans Ernst", direction="left", scale=1)
lap.corner(13, driver=None, official=None, complex=None, direction="right", scale=3)
lap.corner(14, driver="Arie Luyendyk", official="Arie Luyendykbocht", direction="right", scale=4)

# Facility context sidecars (docs/CONTEXT.md): terrain contours + mapped surroundings.
t.context(
    margin_m=450,
    # floor: sea, lake and flat-ground noise
    terrain=dict(zoom=14, interval_m=5, major_interval_m=25, min_elevation_m=1),
    surroundings=dict(source="osm"),
)
