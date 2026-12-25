from lib.dsl import Track, osm

t = Track(
    "sebring",
    "Sebring International Raceway",
    aka=["Sebring"],
    country="US",
    series=["imsa", "wec"],
    location=dict(
        lat=27.4547,
        lon=-81.3483,
        locality="Sebring, Florida",
        region="Florida",
        timezone="America/New_York",
    ),
    external_ids=dict(imsa_data="sebring"),
    osm=osm([27.4247, -81.3783, 27.4847, -81.3183], relation=7003292),
    lovely=dict(gp="lmu/sebring-international-raceway.json"),
)
t.surface()

# -- every layout ------------------------------------------------------------
every = t.every_layout
every.summary(
    "Corrected Sebring names by lap-position against OSM named ways: Tower Turn is T13, Fangio is T8, Cunningham is T10, Bishop Bend is T14, Gendebien is T15, and Sunset Bend is T17. Removed unsupported Tower/Workbench/Coca-Cola-style labels from the wrong turns. On the measured midline T6 Gurney Bend is a broad R274 kink; the OSM-outline apex check does not select a peak that wide and flags T6 away from its candidates (false positive).",
)
every.corner(
    1,
    driver=None,
    official="Turn 1",
    direction="left",
    scale=3,
    error="Do not label T1 as Tower Turn; OSM and lap position put Tower Turn at T13.",
)
every.corner(2, driver=None, official="Turn 2", direction="right", scale=6)
every.corner(3, driver=None, official="Turn 3", direction="left", scale=4)
every.corner(4, driver=None, official="Turn 4", direction="right", scale=5)
every.corner(
    5,
    driver=None,
    official="Turn 5",
    direction="left",
    scale=2,
    error="Do not label as Warehouse without a source; no corresponding named OSM way is present.",
)
every.corner(
    6,
    driver="Big Bend",
    official="Gurney Bend",
    direction="right",
    scale=5,
    error="OSM names the way at this lap position Gurney Bend; keep Big Bend as driver/common label.",
)
every.corner(7, driver="Hairpin", official="Hairpin", direction="right", scale=1)
every.corner(
    8,
    driver="Fangio",
    official="Fangio",
    direction="right",
    scale=6,
    error="Bishop Bend is near T14, not T8.",
)
every.corner(
    9,
    driver=None,
    official="Turn 9",
    direction="left",
    scale=6,
    error="Cunningham is near T10, not T9.",
)
every.corner(10, driver="Cunningham", official="Cunningham Corner", direction="right", scale=3)
every.corner(11, driver="Collier", official="Collier Curve", direction="left", scale=4)
every.corner(12, driver=None, official="Turn 12", direction="right", scale=5)
every.corner(13, driver="Tower Turn", official="Tower Turn", direction="right", scale=4)
every.corner(14, driver="Bishop Bend", official="Bishop Bend", direction="left", scale=4)
every.corner(
    15,
    driver="Gendebien",
    official="Gendebien Bend",
    direction="right",
    scale=4,
    error="Do not label as Coca-Cola; OSM names this section Gendebien Bend.",
)
every.corner(16, driver="Le Mans", official="Le Mans Curve", direction="right", scale=4)
every.corner(17, driver="Sunset Bend", official="Sunset Bend", direction="right", scale=4)
every.unnamed(
    0.0998,
    "right",
    "artefact",
    "R68, -14 deg over 24 m where the OSM centerline bends left (R205); right edge unseen at the peak",
)
every.unnamed(
    0.1042,
    "left",
    "unnumbered_bend",
    "L57, +18.5 deg over 29 m between T1 and T2; both edges seen and both bend left (OSM centerline also bends left, R256), but it is not one of the 17 numbered turns",
)
every.unnamed(
    0.3473,
    "left",
    "part_of_corner",
    "Hairpin (T7) exit wiggle, L44 +32 deg, inside the OSM Hairpin way 0.3288-0.3626; the centerline stays right here",
)
every.unnamed(
    0.3581,
    "right",
    "part_of_corner",
    "Hairpin (T7) exit, R66 -37 deg, at the end of the OSM Hairpin way 0.3288-0.3626",
)
every.unnamed(
    0.4889,
    "left",
    "part_of_corner",
    "first lobe of Collier (T11, a left), L53 between the Cunningham and Collier ways; the centerline bends left through the complex",
)
every.unnamed(
    0.5172,
    "left",
    "part_of_corner",
    "Collier (T11) second lobe, L78 +15 deg, inside the OSM Collier Curve way 0.5001-0.5160",
)
every.unnamed(
    0.6408,
    "right",
    "artefact",
    "R73, -11 deg over 21 m at the start of an abrupt measured width jump (12 -> 20 m) after Bishop Bend (T14); right edge unseen, OSM centerline straight here",
)
every.unnamed(
    0.644,
    "left",
    "artefact",
    "L55, +16 deg over 22 m paired opposite the R73 at 0.6408 across the same width jump; right edge unseen, OSM centerline straight here",
)
every.unnamed(
    0.6563,
    "left",
    "unnumbered_bend",
    "L67, +25 deg over 46 m between Bishop Bend (T14) and Gendebien (T15); real (OSM centerline L81 bends the same way) but unnumbered on the 17-turn circuit",
)
every.unnamed(
    0.7036,
    "left",
    "part_of_corner",
    "Gendebien (T15) exit, L70 +33 deg, at the end of the OSM Gendebien Bend way 0.6830-0.7048",
)
every.unnamed(
    0.8957,
    "right",
    "part_of_corner",
    "Sunset Bend (T17) first apex, R47 -38 deg; OSM Sunset Bend way 0.8889-0.9574",
)
every.unnamed(
    0.9147,
    "right",
    "part_of_corner",
    "Sunset Bend (T17) second apex, R43; the marked apex is R43 at 0.9243; OSM Sunset Bend way",
)
every.unnamed(
    0.9367,
    "right",
    "part_of_corner",
    "Sunset Bend (T17) exit apex, R54 -58 deg over the long lobe; OSM Sunset Bend way",
)

# -- wec -------------------------------------------------------------------
wec = t.layout(
    "wec",
    "International Circuit",
    length_m=5954,
    direction="clockwise",
    lovely="gp",
    centerline="relation",
    series=["wec"],
    pit=dict(entry=0.9675, exit=0.0608),
)

# -- imsa ------------------------------------------------------------------
imsa = t.layout(
    "imsa",
    "International Circuit",
    length_m=5954,
    direction="clockwise",
    lovely="gp",
    centerline="relation",
    series=["imsa"],
    pit=dict(entry=0.9675, exit=0.0608),
)

# Facility context sidecars (docs/CONTEXT.md): terrain contours + mapped surroundings.
t.context(
    margin_m=450,
    terrain=dict(zoom=14, interval_m=5, major_interval_m=25),
    surroundings=dict(source="osm"),
)
