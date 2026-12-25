from lib.dsl import Track, osm

t = Track(
    "paul-ricard",
    "Circuit Paul Ricard",
    aka=["Le Castellet"],
    country="FR",
    series=["elms"],
    location=dict(
        lat=43.2503,
        lon=5.7883,
        locality="Le Castellet",
        region="Provence-Alpes-Cote d'Azur",
        timezone="Europe/Paris",
    ),
    external_ids=dict(imsa_data="paul-ricard"),
    osm=osm([43.2203, 5.7583, 43.2803, 5.8183], relation=10316343),
    lovely=dict(gp="assettocorsacompetizione/paul-ricard.json"),
)

# -- gp --------------------------------------------------------------------
# The AC Lovely file carries names and lap fractions only (no direction/scale),
# and its markers drift up to ~70 m early/late in the 0.21-0.33 section. The
# corner numbering is the AC turn list; apex markers below are the centerline
# curvature peaks (scripts/check_apexes.py), directions the sign of the
# measured curvature, scales its radius buckets, and the names/groupings come
# from the geometry-tagged OSM raceway ways ("S" de la Verrerie 0.0915-0.1485,
# Virage de l'hotel 0.2066-0.2377, Virage du camp 0.2377-0.2601, Virage de la
# Sainte-Baume 0.2601-0.2933, Courbe de Signes 0.6419-0.6764, Double droite du
# Beausset 0.7110-0.7756, Virage de Bendor 0.8041-0.8260, Courbe du Garlaban
# 0.8260-0.8844, Virage du Lac 0.8844-0.9172, Virage du Pont 0.9242-0.9397).
# Pinning start/finish keeps the lap frame independent of which OSM way
# centroids the name join happens to use.
lap = t.layout(
    "gp",
    "Grand Prix Circuit",
    length_m=5770,
    direction="clockwise",
    lovely="gp",
    start_finish=dict(
        marker=0.0,
        location=[5.792326, 43.251591],
        note="On the pit straight (OSM 'Ligne droite des stands', which runs 0.94-0.09); pinned so the marker frame does not depend on the OSM way-centroid alignment.",
    ),
)
lap.summary(
    "Upstream AC Lovely has names and lap fractions only (no directions/scales) and its markers drift by up to ~70 m in the 0.21-0.33 section; the previous curation had four corners turning the wrong way (T1/T2 the S de la Verrerie left-right inverted, T3 the first right of the Virage de l'Hotel, T5 the Virage du Camp) and two lost names (T11 mis-spelled 'Garbalan' for Garlaban, T13 labelled Juncao and T4 named 'Virage de Saint Baume' out of nothing). All apex markers are now the centerline curvature peaks, directions the measured curvature sign and scales its radius buckets (T5 Virage du Camp R~13-20 m and T13 Virage du Pont R~13 m are the two slowest: scale 1). Names/groupings follow the geometry-tagged OSM raceway ways: S de la Verrerie = T1-T2 (left-right), Virage de l'Hotel = T3-T4 (right-left), Virage du Camp = T5, Virage de la Sainte-Baume = T6-T7 (the long right sweep and its left kink onto the Mistral), Courbe de Signes = T8, Double Droite de Beausset = T9, Virage de Bendor = T10, Courbe du Garlaban = T11, Virage de la Tour = T12 (AC and the existing entry; OSM's 'Virage du Lac' way covers the same corner, left as the check_corner_curation signal), Virage du Pont = T13. pit_entry/pit_exit stay missing: neither the AC Lovely file nor OSM (no pit-lane way in the bbox) carries pit-lane geometry, so there is nothing to project.",
)
lap.corner(
    1,
    marker=0.0970,
    driver="S de la Verrerie",
    official="S de la Verrerie",
    complex="S de la Verrerie",
    direction="left",
    scale=2,
)
lap.corner(
    2,
    marker=0.1157,
    driver="S de la Verrerie",
    official="S de la Verrerie",
    complex="S de la Verrerie",
    direction="right",
    scale=2,
)
lap.corner(
    3,
    marker=0.2134,
    driver="Virage de l'Hotel",
    official="Virage de l'Hotel",
    complex="Virage de l'Hotel",
    direction="right",
    scale=2,
)
lap.corner(
    4,
    marker=0.2294,
    driver="Virage de l'Hotel",
    official="Virage de l'Hotel",
    complex="Virage de l'Hotel",
    direction="left",
    scale=1,
)
lap.corner(
    5,
    marker=0.2495,
    driver="Virage du Camp",
    official="Virage du Camp",
    direction="right",
    scale=1,
)
lap.corner(
    6,
    marker=0.2723,
    driver="Sainte-Baume",
    official="Virage de la Sainte-Baume",
    complex="Virage de la Sainte-Baume",
    direction="right",
    scale=1,
)
lap.corner(
    7,
    marker=0.3146,
    driver="Sainte-Baume",
    official="Virage de la Sainte-Baume",
    complex="Virage de la Sainte-Baume",
    direction="left",
    scale=3,
)
lap.corner(
    8,
    marker=0.6694,
    driver="Signes",
    official="Courbe de Signes",
    direction="right",
    scale=4,
)
lap.corner(
    9,
    marker=0.7581,
    driver="Beausset",
    official="Double Droite de Beausset",
    direction="right",
    scale=3,
)
lap.corner(
    10,
    marker=0.8164,
    driver="Bendor",
    official="Virage de Bendor",
    direction="left",
    scale=2,
)
lap.corner(
    11,
    marker=0.8697,
    driver="Garlaban",
    official="Courbe du Garlaban",
    direction="right",
    scale=4,
)
lap.corner(
    12,
    marker=0.9092,
    driver="La Tour",
    official="Virage de la Tour",
    direction="left",
    scale=2,
)
lap.corner(
    13,
    marker=0.9314,
    driver="Pont",
    official="Virage du Pont",
    direction="right",
    scale=1,
)

# Facility context sidecars (docs/CONTEXT.md): terrain contours + mapped surroundings.
t.context(
    margin_m=450,
    terrain=dict(zoom=14, interval_m=5, major_interval_m=25),
    surroundings=dict(source="osm"),
)
