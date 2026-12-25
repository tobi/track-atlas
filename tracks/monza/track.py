from lib.dsl import Track, osm

t = Track(
    "monza",
    "Autodromo Nazionale Monza",
    aka=["Monza", "Temple of Speed"],
    country="IT",
    series=["wec", "elms", "f1"],
    location=dict(lat=45.619, lon=9.287, locality="Monza", region="Lombardy", timezone="Europe/Rome"),
    external_ids=dict(imsa_data="monza"),
    osm=osm([45.589, 9.257, 45.649, 9.317], relation=284565),
    lovely=dict(gp="lmu/autodromo-nazionale-monza.json"),
)

# -- gp --------------------------------------------------------------------
lap = t.layout("gp", "Grand Prix Circuit", length_m=5793, direction="clockwise", lovely="gp")
lap.summary(
    "All 11 corners named. Directions verified against the centreline curvature: Variante del "
    "Rettifilo right-left (T1-T2), Variante della Roggia left-right (T4-T5), Variante Ascari "
    "left-right-left (T8-T10); apex markers aligned to curvature peaks. Curva Parabolica kept "
    "as the driver name while the official name is Curva Alboreto (OSM current; old_name Curva Parabolica)."
)
lap.corner(1, driver="First Chicane", official="Variante del Rettifilo", complex="Variante del Rettifilo", direction="right", scale=2, marker=0.1380)
lap.corner(2, driver="First Chicane", official="Variante del Rettifilo", complex="Variante del Rettifilo", direction="left", scale=2, marker=0.1511)
lap.corner(3, driver="Curva Grande", official="Curva Grande", direction="right", scale=5, marker=0.2291)
lap.corner(4, driver="Roggia", official="Variante della Roggia", complex="Variante della Roggia", direction="left", scale=2, marker=0.3492)
lap.corner(5, driver="Roggia", official="Variante della Roggia", complex="Variante della Roggia", direction="right", scale=2, marker=0.3623)
lap.corner(6, driver="Lesmo 1", official="Lesmo 1", direction="right", scale=3, marker=0.4210)
lap.corner(7, driver="Lesmo 2", official="Lesmo 2", direction="right", scale=3, marker=0.4783)
lap.corner(8, driver="Ascari", official="Variante Ascari", complex="Variante Ascari", direction="left", scale=3, marker=0.6625)
lap.corner(9, driver="Ascari", official="Variante Ascari", complex="Variante Ascari", direction="right", scale=3, marker=0.6818)
lap.corner(10, driver="Ascari", official="Variante Ascari", complex="Variante Ascari", direction="left", scale=3, marker=0.6984)
lap.corner(11, driver="Parabolica", official="Curva Alboreto", direction="right", scale=3, marker=0.8979)

# Facility context sidecars (docs/CONTEXT.md): terrain contours + mapped surroundings.
t.context(
    margin_m=450,
    terrain=dict(zoom=14, interval_m=5, major_interval_m=25),
    surroundings=dict(source="osm"),
)
