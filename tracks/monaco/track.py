from lib.dsl import Track, osm

t = Track(
    "monaco",
    "Circuit de Monaco",
    aka=["Monte Carlo"],
    country="MC",
    series=["f1"],
    location=dict(
        lat=43.7347,
        lon=7.4206,
        locality="Monte Carlo",
        region="Monaco",
        timezone="Europe/Monaco",
    ),
    osm=osm([43.7047, 7.3906, 43.7647, 7.4506], relation=148194),
    lovely=dict(gp="f12025/monaco.json"),
)

# -- gp --------------------------------------------------------------------
lap = t.layout("gp", "Grand Prix Circuit", length_m=3337, direction="clockwise", lovely="gp",
                start_finish=dict(marker=0.0, location=[7.4212652, 43.7350269]))
lap.summary(
    "Directions corrected against the OSM relation 148194 centerline curvature; Lovely F1-25 agrees "
    "on 18/19 corners. Earlier overrides had flipped T3 Massenet and T6 Fairmont Hairpin (both LEFT), "
    "T7 Mirabeau Bas, T10 Nouvelle Chicane entry (left), T11 exit (right), T15 Piscine and T17 La "
    "Rascasse (all RIGHT); T19 is the left exit kink onto the start/finish straight. T7 renamed "
    "'Mirabeau Bas' (it duplicated T8's 'Portier'; Portier is T8). Start/finish is pinned to the OSM "
    "relation start-finish node (7.4212652, 43.7350269) and the relation centerline is oriented "
    "clockwise upstream, so the corner markers sit on their apexes. The remaining 'apex marker far "
    "from curvature peak' warnings on T2 Beau Rivage and T9 Tunnel are gentle flat-out bends below the "
    "curvature-apex detector's threshold; their markers sit inside the bends.",
)
lap.corner(1, driver="Sainte Devote", official="Sainte Dévote", direction="right", scale=2)
lap.corner(2, driver="Beau Rivage", official="Beau Rivage", direction="left", scale=6)
lap.corner(3, driver="Massenet", official="Massenet", direction="left", scale=3)
lap.corner(4, driver="Casino", official="Casino Square", direction="right", scale=3)
lap.corner(5, driver="Mirabeau", official="Mirabeau", direction="right", scale=2)
lap.corner(
    6,
    driver="Fairmont Hairpin",
    official="Grand Hotel Hairpin",
    direction="left",
    scale=1,
)
lap.corner(7, driver="Mirabeau Bas", official="Mirabeau Bas", direction="right", scale=3)
lap.corner(8, driver="Portier", official="Portier", direction="right", scale=2)
lap.corner(9, driver="Tunnel", official="Tunnel Entry", direction="right", scale=5)
lap.corner(
    10,
    driver="Nouvelle Chicane",
    official="Nouvelle Chicane",
    complex="Nouvelle Chicane",
    direction="left",
    scale=2,
)
lap.corner(
    11,
    driver="Nouvelle Chicane",
    official="Nouvelle Chicane",
    complex="Nouvelle Chicane",
    direction="right",
    scale=2,
)
lap.corner(12, driver="Tabac", official="Tabac", direction="left", scale=3)
lap.corner(
    13,
    driver="Swimming Pool",
    official="Louis Chiron",
    complex="Swimming Pool",
    direction="left",
    scale=3,
)
lap.corner(
    14,
    driver="Swimming Pool",
    official="Swimming Pool",
    complex="Swimming Pool",
    direction="right",
    scale=2,
)
lap.corner(
    15,
    driver="Swimming Pool",
    official="Swimming Pool",
    complex="Swimming Pool",
    direction="right",
    scale=2,
)
lap.corner(
    16,
    driver="Swimming Pool",
    official="Swimming Pool",
    complex="Swimming Pool",
    direction="left",
    scale=3,
)
lap.corner(17, driver="Rascasse", official="La Rascasse", direction="right", scale=1)
lap.corner(
    18,
    driver="Anthony Noghes",
    official="Virage Anthony Noghès",
    direction="right",
    scale=3,
)
lap.corner(
    19,
    driver="Anthony Noghes",
    official="Virage Anthony Noghès",
    direction="left",
    scale=4,
)

# Facility context sidecars (docs/CONTEXT.md): terrain contours + mapped surroundings.
t.context(
    margin_m=450,
    # floor: sea, lake and flat-ground noise
    terrain=dict(zoom=14, interval_m=5, major_interval_m=25, min_elevation_m=1),
    surroundings=dict(source="osm"),
)
