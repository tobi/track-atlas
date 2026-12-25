from lib.dsl import Track, osm

t = Track(
    "barcelona",
    "Circuit de Barcelona-Catalunya",
    aka=["Catalunya", "Montmelo"],
    country="ES",
    series=["elms", "f1"],
    location=dict(
        lat=41.5687,
        lon=2.2567,
        locality="Montmelo",
        region="Catalonia",
        timezone="Europe/Madrid",
    ),
    external_ids=dict(imsa_data="barcelona-catalunya"),
    osm=osm([41.5387, 2.2267, 41.5987, 2.2867], relation=284540),
    lovely=dict(gp="f12025/catalunya.json"),
)

# -- gp --------------------------------------------------------------------
lap = t.layout(
    "gp",
    "Grand Prix Circuit",
    length_m=4657,
    direction="clockwise",
    lovely="gp",
    start_finish=dict(marker=0.0, location=[2.262117, 41.571095]),
)
lap.summary(
    "Corner count (14) reflects the post-2023 chicane-removal layout. Official names: T1 Elf, T3 Renault, "
    "T4 Repsol, T5 Seat, T7 Wurth (Lovely's 'Wurth, TV3' cleaned to the single sponsor name), T9 Campsa, "
    "T10 La Caixa, T12 Banc de Sabadell, T13 Europcar, T14 New Holland (Lovely's 'Catalunya' was wrong). "
    "T2/T6/T8/T11 have no published name - Lovely's 'T2/T6/T8/T11' labels were placeholders, not names, and "
    "are cleared, so the display falls back to the turn number. Curated scales T1=3, T5=2, T9=4, T13=2, "
    "T14=4. T6 is a flat-out kink (scale 6) at a real gentle left (marker 0.5106, ~27 deg over 80 m) that the "
    "curvature-apex detector does not pick as a peak, so the verify/check_apexes 'T6 far from a curvature "
    "apex' warning (184 m to the Wurth apex) is a false positive and the marker is left where Lovely put it. "
    "The OSM ways named 'AZ' that check_corner_curation offers near T13/T14 are service/link raceways, not "
    "turn names - ignored.",
)
lap.corner(
    1,
    driver="Elf",
    official="Elf",
    direction="right",
    scale=3,
    error="Lovely scale 2 slightly understates it - T1 is a medium-speed right in 3rd/4th gear, scale 3",
)
lap.corner(2, driver=None, official=None, direction="left", scale=3)
lap.corner(3, driver="Renault", official="Renault", direction="right", scale=5)
lap.corner(4, driver="Repsol", official="Repsol", direction="right", scale=4)
lap.corner(
    5,
    driver="Seat",
    official="Seat",
    direction="left",
    scale=2,
    error="Lovely scale 1 overstates it - T5 is a slow downhill left but not a true hairpin, scale 2",
)
lap.corner(
    6,
    driver=None,
    official=None,
    direction="left",
    scale=6,
    error="flat-out kink; Lovely label 'T6' is a placeholder, not a name - cleared",
)
lap.corner(
    7,
    driver="Würth",
    official="Würth",
    direction="left",
    scale=2,
    error="Lovely's colloquial field held two names ('Würth, TV3'); 'Würth' is the established name for T7",
)
lap.corner(8, driver=None, official=None, direction="right", scale=4)
lap.corner(
    9,
    driver="Campsa",
    official="Campsa",
    direction="right",
    scale=4,
    error="Lovely scale 3 understates it - Campsa is a fast, blind, crested right taken near flat, scale 4",
)
lap.corner(10, driver="La Caixa", official="La Caixa", direction="left", scale=1)
lap.corner(11, driver=None, official=None, direction="left", scale=4)
lap.corner(12, driver="Banc Sabadell", official="Banc de Sabadell", direction="right", scale=3)
lap.corner(
    13,
    driver="Europcar",
    official="Europcar",
    direction="right",
    scale=2,
    error="Lovely scale 3 slightly high - T13 is a slow right onto the run to the final corner, scale 2",
)
lap.corner(
    14,
    driver="New Holland",
    official="New Holland",
    direction="right",
    scale=4,
    error="Lovely's 'Catalunya' is wrong - the final corner (former T16, renumbered T14 after the 2023 "
    "chicane removal) is New Holland; it is also a fast right onto the main straight, scale 4 not 3",
)

# Facility context sidecars (docs/CONTEXT.md): terrain contours + mapped surroundings.
t.context(
    margin_m=450,
    terrain=dict(zoom=14, interval_m=5, major_interval_m=25),
    surroundings=dict(source="osm"),
)
