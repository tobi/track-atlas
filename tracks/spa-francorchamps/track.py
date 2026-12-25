from lib.dsl import Track, osm

t = Track(
    "spa-francorchamps",
    "Circuit de Spa-Francorchamps",
    aka=["Spa"],
    country="BE",
    series=["wec", "elms", "f1"],
    location=dict(
        lat=50.4357,
        lon=5.9695,
        locality="Stavelot",
        region="Wallonia",
        timezone="Europe/Brussels",
    ),
    external_ids=dict(imsa_data="spa-francorchamps"),
    osm=osm([50.4057, 5.9395, 50.4657, 5.9995], relation=284560),
    lovely=dict(gp="lmu/circuit-de-spa-francorchamps.json"),
)

# -- gp --------------------------------------------------------------------
lap = t.layout("gp", "Grand Prix Circuit", length_m=7004, direction="clockwise", lovely="gp")
lap.summary(
    "Names/positions resolved against OSM named ways: T13-T14 are Les Fagnes right-left "
    "(complex Fagnes); T15 is Campus (right); T16 is Courbe Paul Frère (official; driver "
    "Stavelot) right; T17-T18 are the Blanchimont double-left complex (T17 scale corrected "
    "from 1 to 5). Snapped-up names: La Source, Bruxelles, Double Gauche (driver Pouhon), "
    "Blanchimont. T2 is the gentle downhill right kink (scale 6) between La Source and Eau "
    "Rouge: its low-curvature apex is below the verifier's apex threshold, so the 'T2 far "
    "from curvature apex' warning is a false positive. T6 is the unnamed Raidillon crest "
    "kink at the Kemmel entry (OSM 'Kemmel' is the straight, not a corner)."
)
lap.corner(1, official="La Source", driver="La Source", direction="right", scale=1)
lap.corner(2, direction="right", scale=6)
lap.corner(3, driver="Eau Rouge", official="Eau Rouge", complex="Eau Rouge-Raidillon", direction="left", scale=5)
lap.corner(4, driver="Raidillon", official="Raidillon", complex="Eau Rouge-Raidillon", direction="right", scale=5)
lap.corner(5, driver="Raidillon", official="Raidillon", complex="Eau Rouge-Raidillon", direction="left", scale=5)
lap.corner(6, direction="right", scale=6)
lap.corner(7, driver="Les Combes", official="Les Combes", direction="right", scale=3)
lap.corner(8, driver="Les Combes", official="Les Combes", direction="left", scale=3)
lap.corner(9, driver="Malmedy", official="Malmedy", direction="right", scale=4)
lap.corner(10, official="Bruxelles", driver="Bruxelles", direction="right", scale=1)
lap.corner(11, driver="Rivage", official="Rivage", direction="left", scale=4)
lap.corner(12, official="Double Gauche", driver="Pouhon", direction="left", scale=4)
lap.corner(13, driver="Les Fagnes", official="Les Fagnes", complex="Fagnes", direction="right", scale=3)
lap.corner(14, driver="Les Fagnes", official="Les Fagnes", complex="Fagnes", direction="left", scale=3)
lap.corner(15, driver="Campus", official="Campus", direction="right", scale=3)
lap.corner(16, driver="Stavelot", official="Courbe Paul Frère", direction="right", scale=3)
lap.corner(17, driver="Blanchimont", official="Blanchimont", complex="Blanchimont", direction="left", scale=5)
lap.corner(18, driver="Blanchimont", official="Blanchimont", complex="Blanchimont", direction="left", scale=5)
lap.corner(19, driver="Bus Stop Chicane", official="Chicane", complex="Bus Stop", direction="right", scale=1)
lap.corner(20, driver="Bus Stop Chicane", official="Chicane", complex="Bus Stop", direction="left", scale=1)

# Facility context sidecars (docs/CONTEXT.md): terrain contours + mapped surroundings.
t.context(
    margin_m=450,
    terrain=dict(zoom=14, interval_m=5, major_interval_m=25),
    surroundings=dict(source="osm"),
)
