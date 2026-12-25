#!/usr/bin/env python3
"""Deterministically build facility context sidecars offline (docs/CONTEXT.md).

Reads the cached sources under tracks/<slug>/raw/context-sources/ (written by
scripts/import_context.py) and writes:

  tracks/<slug>/raw/context/terrain.geojson       contour LineStrings
  tracks/<slug>/raw/context/surroundings.geojson  mapped surroundings

then merges the `context` block into raw/track.json. generate.py calls the
same code path; this script rebuilds context only. With --check it never
writes and exits non-zero when a sidecar differs from the deterministic build
(used by `just verify` / CI).

Usage:
    uv run python scripts/build_context.py spa-francorchamps road-atlanta
    uv run python scripts/build_context.py --all
    uv run python scripts/build_context.py --check --all
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib import context as ctxlib  # noqa: E402
from lib.config import load_source, raw_dir, slugs as all_slugs, track_json_path  # noqa: E402


def build_track(slug: str, *, check: bool = False) -> None:
    src = load_source(slug)
    cfg = src.get("context")
    if not cfg:
        print(f"[{slug}] no context configured; skipped")
        return
    raw = raw_dir(slug)
    layouts = [lo["id"] for lo in src["layouts"]]
    block = ctxlib.build_context(slug=slug, raw=raw, layouts=layouts, cfg=cfg, write=not check, check=check)
    if check:
        tj = json.loads(track_json_path(slug).read_text()) if track_json_path(slug).exists() else {}
        if tj.get("context") != block:
            raise SystemExit(f"[{slug}] raw/track.json context block differs from deterministic build "
                             "(run generate.py)")
        print(f"[{slug}] context deterministic: ok")
        return
    tj_path = track_json_path(slug)
    if tj_path.exists():
        track = json.loads(tj_path.read_text())
        if block is not None:
            track["context"] = block
        else:
            track.pop("context", None)
        tj_path.write_text(json.dumps(track, ensure_ascii=False, indent=2))
    n = {l["id"]: l["feature_count"] for l in (block or {}).get("layers", [])}
    print(f"[{slug}] context sidecars written: " + (", ".join(f"{k} {v} features" for k, v in n.items()) or "none"))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("slug", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--check", action="store_true", help="verify deterministic regeneration; write nothing")
    args = ap.parse_args()
    if args.all:
        slugs = [s for s in all_slugs() if load_source(s).get("context")]
    elif args.slug:
        slugs = args.slug
    else:
        ap.error("give one or more slugs or --all")
    for slug in slugs:
        build_track(slug, check=args.check)


if __name__ == "__main__":
    main()
