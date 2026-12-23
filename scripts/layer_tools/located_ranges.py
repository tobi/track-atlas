#!/usr/bin/env python3
"""Range layer whose boundaries are surveyed coordinates.

Each boundary in params is a named [lon, lat]; the tool projects it onto the
layout centerline (the `centerline` resource) to get its lap fraction, so the
source stays valid when the lap origin or the lap basis changes. A range that
crosses the lap origin becomes two items: `<id>` from the origin to its end, and
`<id>_before_origin` from its start to the origin.

params: boundaries {ref: {location, ...}}, items [{id, label, labels,
entry_ref, exit_ref, warning_ref?}], plus the usual layer fields. The boundary
table is published in the layer's provenance.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib import geo  # noqa: E402

MAX_OFFSET_M = 15.0     # a boundary farther from the centerline is a wrong coordinate


def main() -> None:
    payload = json.load(sys.stdin)
    params = payload["params"]
    gj = json.loads(Path(payload["resources"]["centerline"]["local_path"]).read_text())
    line = next(f for f in gj["features"] if f["properties"].get("role") == "outline")["geometry"]["coordinates"]
    frame = geo.Frame.around(line)
    ring = geo.open_ring(frame.to_xy(line))
    cum = geo.cumulative(ring)

    def fraction(ref: str) -> float:
        station, offset = geo.project(ring, cum, frame.to_xy(params["boundaries"][ref]["location"]))[:2]
        if abs(offset) > MAX_OFFSET_M:
            raise ValueError(f"boundary {ref} is {abs(offset):.0f} m from the centerline")
        return round(float(station / cum[-1]) % 1.0, 6)

    items = []
    for spec in params["items"]:
        base = {k: spec[k] for k in ("label", "labels") if k in spec}
        start, end = fraction(spec["entry_ref"]), fraction(spec["exit_ref"])
        first = {**base, "id": spec["id"], "start": start, "end": end or 1.0, "entry_ref": spec["entry_ref"]}
        if "warning_ref" in spec:
            first["warning_start"] = fraction(spec["warning_ref"])
        last = first
        if first["end"] < start:
            first.update(id=f"{spec['id']}_before_origin", end=1.0)
            last = {**base, "id": spec["id"], "start": 0.0, "end": end}
            items.append(last)
        last["exit_ref"] = spec["exit_ref"]
        items.append(first)
    items.sort(key=lambda it: it["start"])

    layer = {k: params[k] for k in ("kind", "label", "description", "series", "coverage") if k in params}
    layer.update(id=params["layer_id"], items=items,
                 provenance={**params["provenance"], "boundaries": params["boundaries"]})
    print(json.dumps({"range_layers": [layer]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
