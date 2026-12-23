# Attribution

This project combines data from multiple sources. Respect their licenses.

## OpenStreetMap
Geometry and named-corner coordinates are derived from OpenStreetMap data via
the Overpass API.

> © OpenStreetMap contributors, licensed under the
> [Open Database License (ODbL)](https://opendatacommons.org/licenses/odbl/).

Any distributed geometry (the `layers/*.geojson` files and corner `location`
fields in `track.json`) is a Produced Work / derived database under ODbL and
must carry this attribution.

## Lovely-Sim-Racing/lovely-track-data
Ordered corner metadata (apex/sector/pit lap fractions, severity, direction) and
the colloquial corner-name base layer come from
[Lovely-Sim-Racing/lovely-track-data](https://github.com/Lovely-Sim-Racing/lovely-track-data).
Their corner/straight names are credited upstream to Racing Circuits. Follow the
upstream repository's terms for reuse.

## Curated overrides
The curation calls in `tracks/*/track.py` (official names + complex grouping)
are hand-maintained for this project and offered under the repository's MIT
code license.

## IGN (France)
The measured track surface and the marshal-post positions at Le Mans are derived
from IGN BD ORTHO and LiDAR HD, © IGN, under the
[Licence Ouverte / Open Licence Etalab 2.0](https://www.etalab.gouv.fr/licence-ouverte-open-licence/).

## Le Mans slow zones
Which zones exist, and at which marshal posts and timing loops they start, is
taken from the *2026 24 Hours of Le Mans supplementary regulations* (ACO, Art.
14.9 and Appendix 11) and the *Al Kamel Systems circuit map V3-2026*. Neither is
openly licensed: this repository cites them and contains only facts and this
project's own coordinates, no copy of a document or map.
