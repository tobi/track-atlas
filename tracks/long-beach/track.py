from lib.dsl import Track, osm

t = Track(
    "long-beach",
    "Long Beach Street Circuit",
    aka=["Long Beach"],
    country="US",
    series=["imsa"],
    location=dict(
        lat=33.7598,
        lon=-118.189,
        locality="Long Beach, California",
        region="California",
        timezone="America/Los_Angeles",
    ),
    external_ids=dict(imsa_data="long-beach"),
    osm=osm([33.7298, -118.219, 33.7898, -118.159], relation=18052024),
    lovely=dict(gp="iracing/longbeach.json"),
)
t.surface()

# -- gp --------------------------------------------------------------------
lap = t.layout(
    "gp",
    "Street Circuit",
    length_m=3167,
    direction="clockwise",
    lovely="gp",
    start_finish=dict(
        location=[-118.187341, 33.762201],
        note="On Shoreline Drive, 390 m after the hairpin. Placed so the Lovely iracing markers land on the measured peaks: the OSM relation starts 0.212 lap early (Lovely T1 0.223 vs peak 0.4366, T11 hairpin 0.882 vs peak/OSM Hairpin way 0.0928, both +0.212). Not a surveyed timing line.",
    ),
)
lap.summary(
    "Street circuit directions and scales follow the measured midline peaks; T11 is named Hairpin/The Hairpin from the OSM 'Grand Prix of Long Beach Hairpin' way. All other turns are number-only in the sources (no official names beyond turn numbers). OSM has no pit-lane way and Lovely gives no pitentry/pitexit, so pit entry/exit cannot be placed. Unnamed measured peaks are reviewed in lap.unnamed(): the real bends at 0.245 and 0.268 are unnumbered; the 0.858 left is the second lobe of T10 before the hairpin; the rest are edge-width/interpolation artefacts on straights.",
)
lap.corner(1, official="Turn 1", driver=None, direction="left", scale=2)
lap.corner(2, official="Turn 2", driver=None, direction="right", scale=2)
lap.corner(3, official="Turn 3", driver=None, direction="left", scale=3)
lap.corner(4, official="Turn 4", driver=None, direction="right", scale=3)
lap.corner(5, official="Turn 5", driver=None, direction="right", scale=2)
lap.corner(6, official="Turn 6", driver=None, direction="left", scale=2)
lap.corner(7, official="Turn 7", driver=None, direction="left", scale=5)
lap.corner(8, official="Turn 8", driver=None, direction="right", scale=2)
lap.corner(9, official="Turn 9", driver=None, direction="right", scale=3)
lap.corner(10, official="Turn 10", driver=None, direction="left", scale=3)
lap.corner(11, official="Hairpin", driver="The Hairpin", direction="right", scale=1)
lap.unnamed(
    0.1664,
    "right",
    "artefact",
    "R74, -24 deg over 41 m on the straight before T1 where the measured width grows from 16 to 21 m; right edge unseen at the peak, OSM centerline straight (R>600 m)",
)
lap.unnamed(
    0.245,
    "right",
    "unnumbered_bend",
    "R58, -42 deg over 76 m, 58 m after T1; real (OSM centerline R76 bends the same way) but between Lovely T1 0.223 and T2 0.283, and the circuit has 11 numbered turns",
)
lap.unnamed(
    0.2676,
    "left",
    "unnumbered_bend",
    "R29, +37 deg over 29 m, 41 m before T2; real (OSM centerline R22) but unnumbered in Lovely's 11-turn list",
)
lap.unnamed(
    0.7111,
    "left",
    "artefact",
    "R74, +9 deg over 17 m at the start of the measured width narrowing (21 -> 13 m); both edges unseen at the peak, OSM centerline straight",
)
lap.unnamed(
    0.717,
    "right",
    "artefact",
    "R78, -10 deg over 20 m, other half of the R/L pair across the same width narrowing; OSM centerline straight",
)
lap.unnamed(
    0.7595,
    "left",
    "artefact",
    "R68, +17 deg over 33 m; left edge unseen and right edge seen, OSM centerline straight (R>600 m)",
)
lap.unnamed(
    0.8583,
    "left",
    "part_of_corner",
    "second lobe of the T10 left (R43, +57 deg) before the hairpin: both edges and the OSM centerline bend left continuously from T10 (0.8406) through 0.858; the OSM Hairpin way starts at 0.8784",
)
lap.unnamed(
    0.9318,
    "right",
    "artefact",
    "R75, -15 deg over 28 m on the Shoreline Drive straight after the hairpin; right edge unseen at the peak, OSM centerline straight",
)

# Facility context sidecars (docs/CONTEXT.md): terrain contours + mapped surroundings.
t.context(
    margin_m=450,
    # floor: sea, lake and flat-ground noise
    terrain=dict(zoom=14, interval_m=5, major_interval_m=25, min_elevation_m=1),
    surroundings=dict(source="osm"),
)
