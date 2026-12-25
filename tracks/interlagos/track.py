from lib.dsl import Track, osm

t = Track(
    "interlagos",
    "Autodromo Jose Carlos Pace",
    aka=["Interlagos"],
    country="BR",
    series=["wec", "f1"],
    location=dict(
        lat=-23.7022,
        lon=-46.6932,
        locality="Sao Paulo",
        region="Sao Paulo",
        timezone="America/Sao_Paulo",
    ),
    external_ids=dict(imsa_data="sao-paulo"),
    osm=osm([-23.7322, -46.7232, -23.6722, -46.6632], relation=6781071),
    lovely=dict(gp="lmu/autodromo-jose-carlos-pace.json"),
)

# -- gp --------------------------------------------------------------------
# Anticlockwise. Directions below are the measured centerline curvature sign,
# which confirms the lmu Lovely directions (T6/T7/T8 are the right-hand
# Ferradura-Laranjinha-Esse sequence, T9 Pinheirinho is the left, T15
# Arquibancadas the final left). Names/groupings follow the geometry-tagged OSM
# raceway ways: 'S do Senna' 0.075-0.146 (T1-T2), 'Curva do Sol' 0.146-0.189
# (T3), 'Descida do Lago' 0.325-0.381 (T4-T5), 'Ferradura' 0.467-0.493 (T6),
# 'Curva do Laranjinha' 0.493-0.523 (T7), 'Esse' 0.538-0.567 (T8),
# 'Pinherinho' 0.567-0.605 (T9), 'Bico de Pato' 0.605-0.675 (T10),
# 'Mergulho' 0.675-0.727 (T11), 'Junção' 0.736-0.773 (T12), 'Café' 0.787-0.804
# (T13), 'Subida dos Boxes' 0.841-0.885 (T14), 'Arquibancadas' 0.912-0.973 (T15).
lap = t.layout("gp", "Grand Prix Circuit", length_m=4309, direction="anticlockwise", lovely="gp")
lap.summary(
    "The earlier curation had the direction of T7 (Laranjinha), T8 and T15 (Arquibancadas) wrong and T13 named Junção; the measured centerline curvature agrees with the lmu Lovely directions on every corner: T6 Ferradura, T7 Laranjinha and T8 are the long right-hand sequence (T7 R~43 m, T8 R~27 m), T9 Pinheirinho is the left, T10 Bico de Pato the 151-degree right, T15 Arquibancadas the final gentle left (R~250 m). Names are taken from the geometry-tagged OSM ways: T1/T2 'S do Senna' (complex S do Senna), T4/T5 'Descida do Lago' (complex), T7 'Curva do Laranjinha', T8 'Esse' (OSM way; it is NOT Pinheirinho), T9 'Pinheirinho' (OSM 'Pinherinho' typo), T13 'Café' (OSM way; previously mislabelled Junção, the Junção complex is T12 alone). Scales now follow the curvature apex radius buckets (Pinheirinho, Bico de Pato, Esse, Junção, S do Senna = 1; Café R~85 m = 2 and Subida dos Boxes R~110 m = 3, both previously left at Lovely's 6). Markers T1, T2 and T10 moved onto their curvature peaks. Remaining verify warning is a false positive: T15 Arquibancadas is a gentle 22-degree left (R~260 m) whose curvature peak is below the 70 m smoothing / 65th-percentile apex-candidate threshold, so no candidate exists near 0.94-0.95 and the marker at 0.94 is already inside the bend.",
)
lap.corner(
    1,
    marker=0.0799,
    driver="Senna S",
    official="S do Senna",
    complex="Senna S",
    direction="left",
    scale=1,
)
lap.corner(
    2,
    marker=0.1021,
    driver="Senna S",
    official="S do Senna",
    complex="Senna S",
    direction="right",
    scale=1,
)
lap.corner(3, driver="Curva do Sol", official="Curva do Sol", direction="left", scale=3)
lap.corner(
    4,
    driver="Descida do Lago",
    official="Descida do Lago",
    complex="Descida do Lago",
    direction="left",
    scale=2,
)
lap.corner(
    5,
    complex="Descida do Lago",
    direction="left",
    scale=3,
    driver="Descida do Lago",
    official="Descida do Lago",
)
lap.corner(
    6,
    driver="Ferradura",
    official="Ferradura",
    direction="right",
    scale=2,
)
lap.corner(
    7,
    driver="Laranjinha",
    official="Curva do Laranjinha",
    direction="right",
    scale=2,
)
lap.corner(
    8,
    driver="Esse",
    official="Esse",
    direction="right",
    scale=1,
)
lap.corner(
    9,
    driver="Pinheirinho",
    official="Pinheirinho",
    direction="left",
    scale=1,
)
lap.corner(
    10,
    marker=0.6490,
    driver="Bico de Pato",
    official="Bico de Pato",
    direction="right",
    scale=1,
)
lap.corner(
    11,
    driver="Mergulho",
    official="Mergulho",
    direction="left",
    scale=2,
)
lap.corner(
    12,
    driver="Juncao",
    official="Junção",
    direction="left",
    scale=1,
)
lap.corner(
    13,
    driver="Café",
    official="Café",
    direction="left",
    scale=2,
)
lap.corner(
    14,
    driver="Subida dos Boxes",
    official="Subida dos Boxes",
    direction="left",
    scale=3,
)
lap.corner(
    15,
    driver="Arquibancadas",
    official="Arquibancadas",
    direction="left",
    scale=4,
)

# Facility context sidecars (docs/CONTEXT.md): terrain contours + mapped surroundings.
t.context(
    margin_m=450,
    terrain=dict(zoom=14, interval_m=5, major_interval_m=25),
    surroundings=dict(source="osm"),
)
