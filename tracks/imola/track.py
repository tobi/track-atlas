from lib.dsl import Track, osm

t = Track(
    "imola",
    "Autodromo Enzo e Dino Ferrari",
    aka=["Imola"],
    country="IT",
    series=["wec", "elms", "f1"],
    location=dict(
        lat=44.338,
        lon=11.708,
        locality="Imola",
        region="Emilia-Romagna",
        timezone="Europe/Rome",
    ),
    external_ids=dict(imsa_data="imola"),
    osm=osm([44.308, 11.678, 44.368, 11.738], relation=9291096),
    lovely=dict(gp="lmu/autodromo-enzo-e-dino-ferrari.json"),
)

# -- gp --------------------------------------------------------------------
lap = t.layout("gp", "Grand Prix Circuit", length_m=4909, direction="anticlockwise", lovely="gp")
lap.summary(
    "Variante Bassa is the fast right kink at T1 (OSM official way 'Variante Bassa' spans "
    "the start/finish line); T19 is an unnamed gentle right kink before it and carries no name. "
    "Variante Alta is officially named 'Gresini' (OSM old_name='Variante Alta'); driver name "
    "Variante Alta kept. Acque Minerali covers T11-T13 (T13 is the left exit kink, marker moved "
    "from 0.59 to its left apex ~0.606); Piratella is the double-left T9-T10. All apex markers "
    "aligned to centreline curvature peaks."
)
lap.corner(1, official="Variante Bassa", driver="Variante Bassa", direction="right", scale=6, marker=0.0163)
lap.corner(2, driver="Tamburello", official="Variante Tamburello", complex="Tamburello", direction="left", scale=3, marker=0.1517)
lap.corner(3, driver="Tamburello", official="Variante Tamburello", complex="Tamburello", direction="right", scale=3, marker=0.1656)
lap.corner(4, driver="Tamburello", official="Variante Tamburello", complex="Tamburello", direction="left", scale=4, marker=0.1925)
lap.corner(5, driver="Villeneuve", official="Variante Villeneuve", complex="Villeneuve", direction="left", scale=5, marker=0.2822)
lap.corner(6, driver="Villeneuve", official="Variante Villeneuve", complex="Villeneuve", direction="right", scale=3, marker=0.3002)
lap.corner(7, driver="Tosa", official="Tosa", direction="left", scale=1, marker=0.3605)
lap.corner(8, direction="right", scale=6, marker=0.4429)
lap.corner(9, driver="Piratella", official="Piratella", complex="Piratella", direction="left", scale=4, marker=0.4869)
lap.corner(10, driver="Piratella", official="Piratella", complex="Piratella", direction="left", scale=4, marker=0.5212)
lap.corner(11, driver="Acque Minerali 1", official="Acque Minerali", complex="Acque Minerali", direction="right", scale=4, marker=0.5685)
lap.corner(12, driver="Acque Minerali 2", official="Acque Minerali", complex="Acque Minerali", direction="right", scale=3, marker=0.5922)
lap.corner(13, driver="Acque Minerali", official="Acque Minerali", complex="Acque Minerali", direction="left", scale=4, marker=0.6060)
lap.corner(14, driver="Variante Alta", official="Gresini", complex="Variante Alta", direction="right", scale=3, marker=0.6909)
lap.corner(15, driver="Variante Alta", official="Gresini", complex="Variante Alta", direction="left", scale=3, marker=0.7047)
lap.corner(16, direction="right", scale=6, marker=0.8165)
lap.corner(17, driver="Rivazza 1", official="Rivazza", complex="Rivazza", direction="left", scale=3, marker=0.8548)
lap.corner(18, driver="Rivazza 2", official="Rivazza", complex="Rivazza", direction="left", scale=3, marker=0.8801)
lap.corner(19, direction="right", scale=6, marker=0.9535)

# Facility context sidecars (docs/CONTEXT.md): terrain contours + mapped surroundings.
t.context(
    margin_m=450,
    terrain=dict(zoom=14, interval_m=5, major_interval_m=25),
    surroundings=dict(source="osm"),
)
