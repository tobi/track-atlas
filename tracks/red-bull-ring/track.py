from lib.dsl import Track, osm

t = Track(
    "red-bull-ring",
    "Red Bull Ring",
    aka=["Spielberg", "A1-Ring"],
    country="AT",
    series=["elms", "f1"],
    location=dict(
        lat=47.2185,
        lon=14.7588,
        locality="Spielberg",
        region="Styria",
        timezone="Europe/Vienna",
    ),
    external_ids=dict(imsa_data="red-bull-ring"),
    osm=osm([47.1885, 14.7288, 47.2485, 14.7888], relation=5309181),
    lovely=dict(gp="f12025/austria.json"),
)

# -- gp --------------------------------------------------------------------
lap = t.layout("gp", "Grand Prix Circuit", length_m=4318, direction="clockwise", lovely="gp")
lap.summary(
    "Directions re-checked against the OSM centerline curvature: the earlier 'fixes' were "
    "backwards. T2 is the fast crest LEFT-hander before Remus and T10 (Red Bull Mobile) is "
    "the final RIGHT-hander onto the start/finish straight, so both now follow geometry and "
    "the Lovely F1-25 source (T1 right, T3 Remus right, T4 Schlossgold right, T5 right, "
    "T6 Rauch left, T7 Würth left, T8 right, T9 Rindt right, T10 right all confirmed). "
    "T2 carried a duplicate 'Remus Kurve' name; Remus is T3 (OSM way 'Remus' and Lovely both "
    "place it there), so T2 is left as an unnamed numbered turn — the circuit has no "
    "official name for T2, T5 or T8 (the Lovely placeholders 'T5'/'T8' were cleared too; "
    "numbered-only, nothing invented). The OSM relation 5309181 centerline is unusable "
    "(7.6 km with a 170° backtrack), so geometry comes from the stitched raceway ways.",
)
lap.corner(
    1,
    driver="Niki Lauda",
    official="Niki Lauda Kurve",
    direction="right",
    scale=2,
)
lap.corner(2, official=None, driver=None, direction="left", scale=6)
lap.corner(3, driver="Remus", official="Remus", direction="right", scale=1)
lap.corner(4, driver="Schlossgold", official="Schlossgold", direction="right", scale=2)
lap.corner(5, official=None, driver=None, direction="right", scale=4)
lap.corner(6, driver="Rauch Kurve", official="Rauch Kurve", direction="left", scale=3)
lap.corner(7, driver="Würth Kurve", official="Würth Kurve", direction="left", scale=3)
lap.corner(8, official=None, driver=None, direction="right", scale=4)
lap.corner(9, driver="Rindt", official="Jochen-Rindt-Kurve", direction="right", scale=3)
lap.corner(
    10,
    driver="Mobilkurve",
    official="Red Bull Mobile Kurve",
    direction="right",
    scale=2,
)

# Facility context sidecars (docs/CONTEXT.md): terrain contours + mapped surroundings.
t.context(
    margin_m=450,
    terrain=dict(zoom=14, interval_m=5, major_interval_m=25),
    surroundings=dict(source="osm"),
)
