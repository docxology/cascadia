# Install and use Cascadia

Run commands from the checkout root with uv. The commands use the committed
lockfile and CPython 3.15.2, the version selected by `.python-version`. On Linux
x86-64, you can also use CPython 3.14 or 3.13 with the same lockfile. Specify
the same `--python` version for `uv sync` and `uv run`.

```sh
uv sync --locked --python 3.15.2
uv run --no-sync --python 3.15.2 python cascadia.py --help
uv run --no-sync --python 3.15.2 pytest tests/
```

## Try the offline example

```sh
uv run --no-sync --python 3.15.2 python -m docs.examples.basic_workflow
```

The example passes two synthetic point layers through the H3 aggregator and
outer join. It checks distinct source totals and writes demonstration GeoJSON
layers in a temporary directory. The example uses no live data.

To profile the same command with Python's built-in profiler, sort by cumulative
time to see both import time and the cost of the workflow.

```sh
uv run --no-sync --python 3.15.2 python -m cProfile -s cumulative -m docs.examples.basic_workflow
```

## Run the CLI on configured inputs

The `acquire`, `process`, and `integrate` commands accept the sources
`earthquakes`, `us_states`, and `world_cities`. Unknown names exit with
status 2. `acquire` and `process` attempt every requested source and exit
with status 1 if any source fails, even when other sources succeed. A failed
processed-table write leaves the previous table and cache record in place.

`integrate` warns about missing processed tables and skips them. It can exit
with status 0 after exporting a **partial dataset**. For example, if only
the earthquake table exists, requesting `earthquakes world_cities` can produce
`earthquakes_value` without a `world_cities_value` column. Check the output
columns when every source is required. The command exits with status 1 if
no dataset can be produced, including when all requested tables are missing.

These example commands use the public USGS feed configured in
[`src/utils/config.py`](../src/utils/config.py).

```sh
uv run --no-sync --python 3.15.2 python cascadia.py acquire --sources earthquakes
uv run --no-sync --python 3.15.2 python cascadia.py process --sources earthquakes
uv run --no-sync --python 3.15.2 python cascadia.py integrate --sources earthquakes
```

Acquisition depends on availability and schema compatibility at the upstream
URL. Acquisition and processing accept `--force` to bypass local reuse. The
integrator accepts `--metrics` with trusted `name=expression` arguments. A
malformed argument, meaning one without `=` or with an empty name or
expression, exits with status 2 before integration runs. If a requested metric
cannot be evaluated, integration aborts: it logs the failure, writes no
integrated dataset, and the command exits with status 1.

| Surface | Behavior |
| --- | --- |
| `data/raw/` | Acquired source files |
| `data/cache/` | Local processing records |
| `data/processed/<source>_processed.h3` | CSV with H3 cell IDs and aggregated values |
| `data/processed/integrated_dataset.geojson` | Integrated H3 cell geometries and source columns |
| `data/processed/layers/` | Separate GeoJSON layers written by the Python layer-export API and discovered by the dashboard |

Export layers after integration using the same Python environment.

```sh
uv run --no-sync --python 3.15.2 python - <<'PY'
from src.data.integration import DataIntegrator

integrator = DataIntegrator()
dataset = integrator.create_visualization_dataset(["earthquakes"])
if dataset is None:
    raise SystemExit("Process the earthquakes source first")
integrator.export_data_layers(dataset)
PY
uv run --no-sync --python 3.15.2 python cascadia.py dashboard --host 127.0.0.1 --port 8050
```

Open `http://127.0.0.1:8050` and select an exported layer. The dashboard also
includes illustrative sample data.

## Configuration and interpretation

`H3_RESOLUTION` defaults to `9`, `MAX_DOWNLOAD_RETRIES` to `3`, and
`REQUEST_TIMEOUT` to `30` seconds. These settings come from the environment.
Reprocess with `--force` after changing resolution. Use a lower resolution
when exploring large polygon inputs to control the number of cells.

Integration defaults to an outer join across loaded source tables on
`h3_index`, and then fills missing values in the merged table with zero.
A zero in integrated output can therefore reflect a missing source value.
Use the input tables when an analysis needs to preserve that distinction.
The [API index](api/README.md#integration-defaults) describes the join and
output contract.
State boundaries need a source-supplied `density` column for the default
processing command. A missing column makes processing fail. The processor
and integrator use `us_states_source_values_processed.h3` for new state
tables. Older `us_states_processed.h3` files may contain a geographic-area
proxy. Regenerate the state table and any exported layers before reusing them.
Aggregated earthquake magnitudes are software output values. See the [manuscript's scope](manuscript/03_scope.md)
and the [backlog](../TODO.md) before treating outputs as measurements.

The [custom-processing example](examples/README.md#custom-environmental-processing)
computes risk categories from a local environmental score or three weighted
inputs. The earthquake and state tables are optional for that example.
