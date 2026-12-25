# Run inside `nix develop` (or direnv).

set shell := ["bash", "-euo", "pipefail", "-c"]

default: build

# Serve the atlas (http://127.0.0.1:4173/) and the Lap Lab (/sim/); rerun to rebuild.
dev: deps
    python scripts/build_site.py --no-write-ledger
    bun run build:sim
    bun run serve:sim

# Hermetic build of the Pages site (result/).
build:
    nix build .#default

# Static checks only: formatting, workflows, lock file, TypeScript types.
check: deps
    nixfmt --check flake.nix nix/*.nix
    actionlint
    uv lock --check
    bun run check:sim

# Runtime tests: simulator unit tests, track data verification, browser tests.
test: deps
    bun run test:sim
    uv run python scripts/verify.py
    uv run python -m unittest discover -s tests/context
    uv run python scripts/build_context.py --check --all
    bun run test:browser

# Everything to run before pushing.
verify: check test

# What GitHub Actions runs. Every gate in check and test must also be a flake
# check (nix/checks.nix), so verify is not repeated here.
ci: nix-check build

nix-check:
    nix flake check --keep-going

# Format the Nix sources (the repo has no Python or TypeScript formatter).
format:
    nixfmt flake.nix nix/*.nix

# Refresh uv.lock and bun.lock against the public registries.
lock:
    UV_NO_CONFIG=1 UV_DEFAULT_INDEX=https://pypi.org/simple uv lock
    BUN_CONFIG_REGISTRY=https://registry.npmjs.org bun install --lockfile-only

# Install the JavaScript dependencies bun.lock pins (node_modules/).
[private]
deps:
    bun install --frozen-lockfile
