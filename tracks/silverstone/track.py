from lib.dsl import Track, osm

t = Track(
    "silverstone",
    "Silverstone Circuit",
    aka=["Silverstone", "The Home of British Motor Racing"],
    country="GB",
    series=["f1", "wec", "elms"],
    location=dict(
        lat=52.0733,
        lon=-1.0147,
        locality="Silverstone, Northamptonshire",
        region="England",
        timezone="Europe/London",
    ),
    wikidata="Q180969",
    external_ids=dict(imsa_data="silverstone"),
    osm=osm([52.064, -1.034, 52.082, -0.997], relation=51160),
    lovely=dict(gp="f12025/silverstone.json"),
)
t.note(
    "Silverstone GP. Lovely gives colloquial names but no numbers and repeats names across multi-apex complexes. We layer in numbered grouping via complex. official names largely match colloquial here (British circuits mostly use the colloquial name officially).",
)

# -- gp --------------------------------------------------------------------
lap = t.layout(
    "gp",
    "Grand Prix Circuit",
    aka=["Arena GP"],
    length_m=5891,
    direction="clockwise",
    active_years="2011-",
    lovely="gp",
)
lap.summary(
    "All 18 directions confirmed against the OSM relation 51160 centerline curvature (every "
    "corner matches its curvature apex 1:1, including T14 Chapel as the left at 0.726 and "
    "T11-13 as right/left/right Becketts). Apex markers moved from the raw Lovely lap "
    "fractions onto the measured curvature apexes: Lovely's fractions lagged the geometry "
    "by 0.005-0.017 lap (~30-90 m) all the way round, leaving every corner marker sitting "
    "on the corner entry rather than the apex (the OSM named-way centroids agree with the "
    "apexes, not with the Lovely markers). Official names completed: T11 was mis-named "
    "'Maggots' upstream (spelling fixed, T11-13 are Becketts), T14 official name is 'Chapel "
    "Curve', T17-18 are 'Club' not 'Vale'. Complexes: Arena (T3-5), "
    "Maggotts-Becketts-Chapel (T10-14), Club (T17-18); Abbey/Farm are not grouped as a "
    "complex (drivers don't treat them as one unit) and Vale stands alone. Remaining OSM "
    "positional label hints are way-centroid artefacts: the OSM 'Maggotts' way covers the "
    "entry of the left and lands nearer T11, one 'Chapel Curve' way spans the "
    "Becketts/Chapel transition (near T13), an older 'Vale' way sits at the T17 right-hander, "
    "and 'Priory' is a separate 63 m-off-track loop.",
)
lap.corner(
    1,
    official="Abbey",
    driver="Abbey",
    direction="right",
    scale=5,
    marker=0.0844,
)
lap.corner(
    2,
    official="Farm Curve",
    driver="Farm",
    complex=None,
    direction="left",
    scale=5,
    marker=0.1218,
)
lap.corner(
    3,
    official="Village",
    complex="Arena",
    driver="Village",
    direction="right",
    scale=2,
    marker=0.1660,
)
lap.corner(
    4,
    official="The Loop",
    complex="Arena",
    driver="The Loop",
    direction="left",
    scale=1,
    marker=0.1918,
)
lap.corner(
    5,
    official="Aintree",
    complex="Arena",
    driver="Aintree",
    direction="left",
    scale=4,
    marker=0.2259,
)
lap.corner(6, official="Brooklands", direction="left", scale=3, marker=0.3537)
lap.corner(
    7,
    official="Luffield",
    driver="Luffield",
    direction="right",
    scale=2,
    marker=0.3837,
)
lap.corner(8, official="Woodcote", direction="right", scale=4, marker=0.4510)
lap.corner(
    9,
    official="Copse",
    driver="Copse",
    direction="right",
    scale=5,
    marker=0.5367,
)
lap.corner(
    10,
    official="Maggotts",
    complex="Maggotts-Becketts-Chapel",
    driver="Maggotts",
    direction="left",
    scale=6,
    marker=0.6293,
)
lap.corner(
    11,
    official="Becketts",
    complex="Maggotts-Becketts-Chapel",
    driver="Becketts",
    direction="right",
    scale=4,
    marker=0.6456,
)
lap.corner(
    12,
    official="Becketts",
    complex="Maggotts-Becketts-Chapel",
    driver="Becketts",
    direction="left",
    scale=4,
    marker=0.6748,
)
lap.corner(
    13,
    official="Becketts",
    complex="Maggotts-Becketts-Chapel",
    driver="Becketts",
    direction="right",
    scale=3,
    marker=0.6952,
)
lap.corner(
    14,
    official="Chapel Curve",
    complex="Maggotts-Becketts-Chapel",
    driver="Chapel Curve",
    direction="left",
    scale=5,
    marker=0.7259,
)
lap.corner(
    15,
    official="Stowe",
    driver="Stowe",
    direction="right",
    scale=4,
    marker=0.8694,
)
lap.corner(
    16,
    official="Vale",
    complex=None,
    driver="Vale",
    direction="left",
    scale=2,
    marker=0.9517,
)
lap.corner(
    17,
    official="Club",
    complex="Club",
    driver="Club",
    direction="right",
    scale=2,
    marker=0.9639,
)
lap.corner(
    18,
    official="Club",
    complex="Club",
    driver="Club",
    direction="right",
    scale=3,
    marker=0.9816,
)

# Facility context sidecars (docs/CONTEXT.md): terrain contours + mapped surroundings.
t.context(
    margin_m=450,
    terrain=dict(zoom=14, interval_m=5, major_interval_m=25),
    surroundings=dict(source="osm"),
)
