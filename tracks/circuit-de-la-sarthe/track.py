from lib.dsl import Track, osm

t = Track(
    "circuit-de-la-sarthe",
    "Circuit de la Sarthe",
    aka=["La Sarthe", "Circuit des 24 Heures du Mans", "Le Mans"],
    country="FR",
    series=["wec"],
    location=dict(
        lat=47.95,
        lon=0.2247,
        locality="Le Mans",
        region="Pays de la Loire",
        timezone="Europe/Paris",
    ),
    wikidata="Q270760",
    external_ids=dict(imsa_data="le-mans"),
    osm=osm([47.9, 0.15, 47.98, 0.28], relation=2126739),
    lovely={"24h": "lmu/circuit-de-la-sarthe.json"},
)
t.note(
    "Curated naming layers Lovely/OSM lack. official = circuit/ACO naming, colloquial = what drivers say. complex groups multi-corner sections. Keyed by layout id -> corners -> corner number.",
)
t.surface()
# Where the imagery edge follows the wrong line while "seen" (crops over BD ORTHO
# 2022); each one made a false curvature pair in the midline.
t.bridge("right", 0.187, 0.195,
         "Tertre Rouge exit onto the D338: the right edge jumps from the road edge to a lane line")
t.bridge("right", 0.355, 0.360,
         "Hunaudières: the right edge jogs into a lay-by (a false L77)")
t.bridge("left", 0.876, 0.884,
         "Karting entry: the left edge cuts in where the painted blue run-off begins (a false R72 notch)")
t.bridge("left", 0.928, 0.937,
         "after Corvette: the left edge swerves into the service-road junction by the footbridge (a false L37/R47 pair)")
t.bridge("left", 0.955, 0.961,
         "before the Ford chicanes: the left edge traces the skid-pad kerb (a false R68/L70 pair)")

# -- 24h -------------------------------------------------------------------
lap = t.layout(
    "24h",
    "Circuit des 24 Heures",
    aka=["Grand Prix Endurance Circuit"],
    length_m=13626,
    direction="clockwise",
    active_years="2018-",
    lovely="24h",
)
lap.summary(
    "Directions all verified correct against geometry; main issues: T1 coordinate duplicated from T2, T20 coordinate/marker duplicated from T19, chicane partner corners (T3, T5, T19, T21) were previously left unnamed and outside their complexes, the two Mulsanne chicanes must remain separate despite both being on the Hunaudières/Mulsanne straight, and Mulsanne Corner severity was overrated at 2 instead of 1. All 21 corners are now placed on the measured midline curvature (IGN BD ORTHO 2022 on LiDAR HD, 1.44 m CE95) with names across official/driver/complex layers; Lovely's 0.01-lap rounding is pinned by marker= on T3-T5, T7, T8, T14, T15 and T18-T21, the other markers are the model's racing-line apexes. T13 is the flat-out left kink (R174, 267 km/h) between Arnage and the Porsche Curves: LMU numbers it but Lovely, OSM and the ACO name nothing there, so it stays numbered; its marker 0.8157 is the racing-line apex of that kink, whose curvature peak (~0.820) is too gentle for the check_apexes 70 m smoothed detector, hence the verify warning 'T13 273m from Apex 30' (a false positive - the nearest detector apex is the right of the Porsche Curves). The other verify warning 'adjacent repeated named corners not merged in corner_complexes' (Esses de la Forêt T4-T5, Indianapolis T10-T11, Porsche Curves T14-T15) is also a false positive on a measured layout: the model-derived Corner Complexes layer drops kink/high_speed corners by design, and T5, T10, T14 and T15 are flat-out in the modelled GT3 lap; complex= is curated on every member. T20/T21 are 28 m apart on the measured peaks (the second Ford chicane is a left-right flick), not a duplicate.",
)
# Corners in lap order. Lovely's LMU markers are rounded to 0.01 lap (about
# 136 m), so the apex of every corner that shares a hundredth with a
# neighbour is pinned with marker= on the OSM centerline, from the measured
# curvature peaks (scripts/check_apexes.py) and the BD ORTHO imagery.
lap.corner(
    1,
    driver="Dunlop Curve",
    official="Courbe Dunlop",
    direction="right",
    scale=5,
    error="location is identical to corner 2 (0.210987, 47.956831) — Dunlop Curve apex should be earlier, near ~0.2095, 47.9558; marker 0.05 looks right but the coordinate was copied from the chicane",
)
lap.corner(
    2,
    driver="Dunlop Chicane",
    official="Chicane Dunlop",
    complex="Dunlop Chicane",
    direction="left",
    scale=4,
)
# Lovely's 0.07 is 190 m past the chicane; its right-hand apex (R28) is at 0.0579
lap.corner(
    3,
    marker=0.0579,
    driver="Dunlop Chicane",
    official="Chicane Dunlop",
    complex="Dunlop Chicane",
    direction="right",
    scale=4,
    error="T3 is the second element of the Dunlop Chicane but was left unnamed and unassigned to the complex",
)
# the Esses open with the left (R62) at 0.0975; Lovely's 0.11 sat on the following right
lap.corner(
    4,
    marker=0.0975,
    driver="Esses de la Forêt",
    official="Esses de la Forêt",
    complex="Esses de la Forêt",
    direction="left",
    scale=4,
    error="T4 carries the Esses name but complex was null — T4 and T5 together are the Esses de la Forêt",
)
# the right of the Esses (R62)
lap.corner(
    5,
    marker=0.1088,
    driver="Esses de la Forêt",
    official="Esses de la Forêt",
    complex="Esses de la Forêt",
    direction="right",
    scale=4,
    error="second element of the Esses left unnamed",
)
lap.corner(6, driver="Tertre Rouge", official="Virage du Tertre Rouge")
# right-left chicane: its tight right entry (R38) at 0.2886; the left (R45, 0.2934) and the exit kink are part of it
lap.corner(
    7,
    marker=0.2886,
    driver="First Chicane",
    official="Chicane Daytona",
    direction="right",
    scale=2,
    error="Do not group with the second chicane as 'Mulsanne Straight Chicanes' — the two chicanes are ~2 km apart and drivers call them first chicane / second chicane. This right-left chicane is currently represented by a single apex.",
)
# left-right chicane: its tight left entry (R35) at 0.4324; the right (R45, 0.4390) is part of it
lap.corner(
    8,
    marker=0.4324,
    driver="Second Chicane",
    official="Chicane Michelin",
    direction="left",
    scale=2,
    error="Do not group with the first chicane as 'Mulsanne Straight Chicanes' — this left-right chicane is currently represented by a single apex.",
)
lap.corner(
    9,
    driver="Mulsanne",
    official="Virage de Mulsanne",
    direction="right",
    scale=1,
    error="scale 2 is too generous — Mulsanne Corner is the slowest point on the lap (~1st/2nd gear, ~100° tightening right), should be scale 1",
)
lap.corner(
    10,
    driver="Indianapolis",
    official="Virage d'Indianapolis",
    complex="Indianapolis",
    direction="right",
    scale=5,
    error="T10 is the fast right entry kink of Indianapolis — it should be named and grouped with T11, not left as an anonymous corner",
)
lap.corner(
    11,
    driver="Indianapolis",
    official="Virage d'Indianapolis",
    complex="Indianapolis",
    direction="left",
    scale=3,
    error="scale 4 slightly high — the left at Indianapolis is a 2nd/3rd-gear banked left, scale 3 fits better; complex should pair with T10",
)
lap.corner(
    12,
    driver="Arnage",
    official="Virage d'Arnage",
    direction="right",
    scale=2,
    error="scale 3 too high — Arnage is a slow 1st/2nd-gear right-hander, scale 2",
)
# Virage Porsche: the right (R77) at 0.8332, 230 m before Lovely's 0.85
lap.corner(
    14,
    marker=0.8332,
    driver="Porsche Curves",
    official="Virage Porsche",
    complex="Porsche Curves",
    direction="right",
    scale=5,
)
# the Porsche left: its first and tightest lobe (R79) at 0.8545; Lovely's 0.87 sat on the last one
lap.corner(
    15,
    marker=0.8545,
    driver="Porsche Curves",
    official="Virage du Pont",
    complex="Porsche Curves",
    direction="left",
    scale=5,
)
lap.corner(
    16,
    driver="Karting",
    official="Virage du Karting",
    complex="Porsche Curves",
    direction="right",
    scale=4,
    error="scale 5 slightly high — Karting is the tightening right where the Porsche Curves slow down, scale 4 fits better",
)
lap.corner(
    17,
    driver="Corvette",
    official="Virage Corvette",
    complex="Porsche Curves",
    direction="left",
    scale=4,
    error="official name should be 'Virage Corvette', not 'Virage du Corvette'; scale 4 rather than 5 — it's the slowest part of the Porsche Curves sequence",
)
# first Ford chicane, left (R41); Lovely rounds all four Ford markers to 0.97-0.99
lap.corner(
    18,
    marker=0.9648,
    driver="Ford Chicane",
    official="Chicane Ford",
    complex="Ford Chicanes",
    direction="left",
    scale=3,
    error="scale 4 slightly high — first Ford chicane is a 2nd/3rd-gear flick, scale 3",
)
# first Ford chicane, right (R42)
lap.corner(
    19,
    marker=0.9675,
    driver="Ford Chicane",
    official="Chicane Ford",
    complex="Ford Chicanes",
    direction="right",
    scale=3,
    error="T19 is the exit of the first Ford chicane — should be named and assigned to the Ford Chicanes complex, not left anonymous",
)
# second Ford chicane, left (R24)
lap.corner(
    20,
    marker=0.9759,
    driver="Ford Chicane",
    official="Chicane du Raccordement",
    complex="Ford Chicanes",
    direction="left",
    scale=3,
    error="marker 0.98 duplicates T19's marker and the coordinate (0.20753, 47.948222) is essentially identical to T19's (0.207512, 47.948214) — second Ford chicane apex should be further north, near ~0.2078, 47.9489",
)
# second Ford chicane, right (R20), onto the pit straight
lap.corner(
    21,
    marker=0.9782,
    driver="Ford Chicane",
    official="Virage du Raccordement",
    complex="Ford Chicanes",
    direction="right",
    scale=3,
    error="T21 is the final right of the second Ford chicane (the Raccordement) — should be named and assigned to the Ford Chicanes complex",
)

# Measured curvature peaks that belong to a numbered corner (one LMU number
# per chicane / multi-lobe corner).
lap.unnamed(0.2933, "left", "part_of_corner", "T7 First Chicane (Daytona): the left, R44, 60 m after the right entry")
lap.unnamed(0.3029, "right", "part_of_corner", "T7 First Chicane (Daytona): the exit right back onto the D338, R61")
lap.unnamed(0.4391, "right", "part_of_corner", "T8 Second Chicane (Michelin): the right, R46, 90 m after the left entry")
lap.unnamed(0.5624, "left", "part_of_corner", "T9 Mulsanne: the exit swing past the roundabout, R78")
lap.unnamed(0.7135, "left", "part_of_corner", "T11 Indianapolis: first lobe of the banked left (R35), 40 m before the second")
lap.unnamed(0.9873, "left", "part_of_corner", "T21: the kink out of the second Ford chicane onto the pit straight, R78")
# T13: the flat-out left kink (R174) between Arnage and the Porsche Curves. No
# source names it (Lovely gives only the number); keep left / scale 6 explicit.
lap.corner(13, direction="left", scale=6)
# WEC slow zones. Every zone starts at a main marshal post (2026 supplementary
# regulations, Art. 14.9.1) and ends where the next one starts (14.9.3); cars may
# not overtake from the post before the zone (14.9.2). Which posts, and which
# timing loop sits at each, is on the official circuit maps. The coordinates are
# this project's own readings on the measured midline: the white marks painted
# across both track edges at the posts, in IGN BD ORTHO 2022, the post matched to
# the nearest mark. accuracy_m is along the lap, ~95 %.
SLOW_ZONE_POSTS = {
    "FL": dict(marshal_post="MP1", location=[0.2075208, 47.949873], accuracy_m=2,
        basis="the painted finish line"),
    "Z4": dict(marshal_post="MP4", location=[0.212438, 47.9577772], accuracy_m=6,
        basis="painted mark at the Dunlop footbridge, visible beside it in the 2016 imagery only"),
    "IP1": dict(marshal_post="MP6", location=[0.2212249, 47.9618485], accuracy_m=5,
        basis="painted marks"),
    "Z12": dict(marshal_post="MP12", location=[0.2341822, 47.94319], accuracy_m=5,
        basis="painted marks"),
    "A7-1": dict(marshal_post="MP17", location=[0.2425935, 47.9256759], accuracy_m=5,
        basis="painted marks"),
    "A8-1": dict(marshal_post="MP21", location=[0.2412021, 47.9137838], accuracy_m=5,
        basis="painted marks"),
    "SCLB": dict(marshal_post="MP27", location=[0.2152331, 47.9222602], accuracy_m=5,
        basis="painted safety car line B"),
    "PORIN": dict(marshal_post="MP30", location=[0.2090713, 47.9323011], accuracy_m=5,
        basis="painted marks"),
    "POROUT": dict(marshal_post="MP33", location=[0.2105388, 47.9403743], accuracy_m=5,
        basis="painted marks"),
    # the post before each zone
    "MP35": dict(marshal_post="MP35", location=[0.2090224, 47.9463551], accuracy_m=60,
        basis="read off the 2024 and 2026 maps, which differ by 43 m; no painted mark here"),
    "MP3": dict(marshal_post="MP3", location=[0.2102521, 47.95617], accuracy_m=5,
        basis="painted marks; a second pair is 50 m earlier, 40 m from both maps"),
    "MP5": dict(marshal_post="MP5", location=[0.2164175, 47.9593143], accuracy_m=5,
        basis="painted marks"),
    "MP11": dict(marshal_post="MP11", location=[0.233091, 47.9453809], accuracy_m=5,
        basis="painted marks"),
    "MP16": dict(marshal_post="MP16", location=[0.2412331, 47.9284815], accuracy_m=5,
        basis="painted marks, 30 m after the maps' tick"),
    "MP20": dict(marshal_post="MP20", location=[0.2438942, 47.9150463], accuracy_m=5,
        basis="painted marks"),
    "MP26": dict(marshal_post="MP26", location=[0.2171944, 47.9218342], accuracy_m=5,
        basis="painted marks, 26 m after the maps' tick"),
    "MP29": dict(marshal_post="MP29", location=[0.2120534, 47.9287908], accuracy_m=5,
        basis="painted marks"),
    "MP32": dict(marshal_post="MP32", location=[0.2099012, 47.9369454], accuracy_m=5,
        basis="painted mark"),
}
lap.layer(
    "wec_lm24_slow_zones_2026",
    "located_ranges",
    dict(centerline=dict(path="raw/layers/24h.geojson")),
    dict(
        layer_id="slow_zones",
        kind="slow_zones",
        label="WEC Slow Zones",
        series=["wec"],
        coverage="partition",
        provenance=dict(
            source="2026 24 Hours of Le Mans supplementary regulations (Art. 14.9, Appendix 11) and "
            "Al Kamel circuit map V3-2026 for the zones and posts; positions read from IGN BD ORTHO",
            url="https://files.alkamelcloud.com/wec/results/15_2026/03_LE%20MANS/00_Event%20Info/Circuit%20Map%20v3.pdf",
            regulations_url="https://www.endurance-info.com/sites/default/files/2026-01/R%C3%A8glement%20sportif%20Le%20Mans%202026.pdf",
            imagery="IGN BD ORTHO 2022 (MP4: 2016), Licence Ouverte Etalab 2.0",
        ),
        boundaries=SLOW_ZONE_POSTS,
        items=[
            dict(id=f"sz{n}", label=f"SZ{n}", labels=dict(official=name, driver=f"SZ{n}"),
                 entry_ref=entry, exit_ref=exit, warning_ref=warning)
            for n, name, entry, exit, warning in [
                (1, "Dunlop", "FL", "Z4", "MP35"),
                (2, "Tertre Rouge", "Z4", "IP1", "MP3"),
                (3, "Hunaudières (1st chicane)", "IP1", "Z12", "MP5"),
                (4, "Hunaudières (2nd chicane)", "Z12", "A7-1", "MP11"),
                (5, "Mulsanne corner", "A7-1", "A8-1", "MP16"),
                (6, "Indianapolis", "A8-1", "SCLB", "MP20"),
                (7, "Arnage", "SCLB", "PORIN", "MP26"),
                (8, "Porsche Curves", "PORIN", "POROUT", "MP29"),
                (9, "Ford Chicanes", "POROUT", "FL", "MP32"),
            ]
        ],
    ),
)

# Facility context sidecars (docs/CONTEXT.md): terrain contours + mapped surroundings.
t.context(
    margin_m=450,
    terrain=dict(zoom=14, interval_m=5, major_interval_m=25),
    surroundings=dict(source="osm"),
)
