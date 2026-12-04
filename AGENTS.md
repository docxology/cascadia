# cascadia — Agent Guide

This guide applies to the standalone `docxology/cascadia` repository.

## What this is

H3-based geospatial data integration and visualization system (Python/uv):
acquire raw geodata (earthquakes, states, cities), process into H3 cells,
integrate layers, and view in a Dash dashboard with toggleable layers.

## Layout (verified on disk)

| Path | Purpose |
|---|---|
| `cascadia.py` | Real CLI entry point (argparse): acquire / process / integrate / dashboard / test. Fixed 2026-08-31: `acquire --sources` now filters to the named sources (unknown names exit 2 with the configured list). |
|`test_*.py`, `debug_dashboard.py` (root)|Manual smoke/debug scripts; not collected by pytest (`testpaths = ["tests"]`), and they need generated layers under `data/processed/layers/`.|
| `src/data/` | acquisition.py, processing.py, integration.py |
| `src/visualization/` | dashboard.py (Dash app), layers.py |
| `src/utils/` | h3_utils.py, config.py (DATA_SOURCES defines pipeline inputs) |
| `tests/` | pytest suite: test_acquisition, test_config, test_dashboard, test_h3_utils, test_integration, test_layers, test_processing |
| `data/` | raw/, processed/ (+processed/layers/), cache/ — regeneratable |
| `docs/` | README.md, AGENTS.md, examples/, manuscript/ |

## Gotchas

- Use the locked test command below. The suite does not measure coverage.
- Do not commit anything under `data/`.
- `__pycache__` dirs are out of scope for documentation.

## Verify

Use the locked environment described in the [usage guide](docs/usage.md).

```bash
uv sync --locked --python 3.15.2
uv run --no-sync --python 3.15.2 pytest tests/
```

See the [documentation index](docs/README.md) and the [pinned manuscript build](docs/manuscript-build.md).
