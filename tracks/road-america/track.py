from lib.dsl import Track, osm

t = Track(
    "road-america",
    "Road America",
    aka=["Elkhart Lake"],
    country="US",
    series=["imsa"],
    location=dict(
        lat=43.7918,
        lon=-87.9897,
        locality="Elkhart Lake, Wisconsin",
        region="Wisconsin",
        timezone="America/Chicago",
    ),
    external_ids=dict(imsa_data="road-america"),
    osm=osm([43.7618, -88.0197, 43.8218, -87.9597]),
    lovely=dict(gp="iracing/roadamerica-full.json"),
)

# -- gp --------------------------------------------------------------------
lap = t.layout(
    "gp",
    "Full Course",
    length_m=6514,
    direction="clockwise",
    lovely="gp",
    start_finish=dict(
        location=[-87.989626, 43.797797],
        note="Pinned 96 m north of the OSM-alignment origin, where the Lovely corner markers line up with the OSM ref=1..14 turn ways and the centerline curvature peaks (10 corners, mean shift 0.0148 lap, sd ~13 m). Not a surveyed timing line.",
    ),
)
lap.corners([
    dict(number=1, marker=0.1008, direction="right", scale=2),
    dict(number=2, marker=0.1445, direction="right", scale=6),
    dict(number=3, marker=0.1702, direction="right", scale=3),
    dict(number=4, marker=0.2459, direction="right", scale=6),
    dict(number=5, marker=0.3553, direction="left", scale=2),
    dict(number=6, marker=0.4007, direction="left", scale=3),
    dict(number=7, marker=0.4392, direction="right", scale=4),
    dict(number=8, marker=0.5027, direction="left", scale=2),
    dict(
        number=9,
        official="The Carousel",
        driver="Carousel",
        marker=0.5333,
        direction="right",
        scale=3,
        complex="Carousel",
    ),
    dict(
        number=10,
        official="The Carousel",
        driver="Carousel",
        marker=0.5847,
        direction="right",
        scale=3,
        complex="Carousel",
    ),
    dict(
        number=11,
        official="The Kink",
        driver="The Kink",
        marker=0.6601,
        direction="right",
        scale=5,
    ),
    dict(
        number=12,
        official="Canada Corner",
        driver="Canada Corner",
        marker=0.7901,
        direction="right",
        scale=2,
    ),
    dict(
        number=13,
        official="Bill Mitchell Bend",
        driver="Bill Mitchell Bend",
        marker=0.8367,
        direction="left",
        scale=4,
    ),
    dict(number=14, marker=0.8903, direction="right", scale=3),
])
lap.summary(
    "Lovely/iRacing has 13 corners (misses OSM ref turns 2, 4 and 9, shifts names); replaced by the 14 OSM ref=1..14 turns. "
    "The curvature apex check still flags T4: it is a flat ~9 deg right bend (R~625 at the marker, ~-9 deg over 0.22-0.27), "
    "not a curvature apex, so its 0.2459 marker sits 479 m from the nearest detected peak (T3). Expected, not a misplaced marker. "
    "Moraine Sweep (0.252-0.349), Hurry Downs (0.443-0.497), Kettle Bottoms (0.659-0.783) and Thunder Valley (0.794-0.827) "
    "are OSM-named straights/sections, not corners. Outline 6,438 m vs declared 6,514 m (-1.2 %), within tolerance. "
    "No measured surface (NAIP not run for this track)."
)

# Facility context sidecars (docs/CONTEXT.md): terrain contours + mapped surroundings.
t.context(
    margin_m=450,
    terrain=dict(zoom=14, interval_m=5, major_interval_m=25),
    surroundings=dict(source="osm"),
)
