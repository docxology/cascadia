# Cascadia examples

Start with [basic_workflow.py](basic_workflow.py) to verify the point-to-H3
workflow offline. Use the [locked Python setup and example command](../usage.md#try-the-offline-example)
from the repository root. The script prints a total of 7 for the first
layer and 2 for the second. It reads the temporary GeoJSON files back to
check their H3 cell IDs and removes them on exit.

## Custom environmental processing

Run [custom_processing.py](custom_processing.py) from the repository root
after supplying local GeoJSON files under `data/raw/`.

```sh
uv run --no-sync --python 3.15.2 python -m docs.examples.custom_processing
```

Use WGS 84 points, polygons or multipolygons with a numeric
`environmental_score` property from 0 to 100. Higher scores indicate greater
risk in this illustrative example. The script filters outliers and averages
each input's readings by H3 cell at resolution 11.

- If `environmental.geojson` exists, its cell means are the risk scores.
- Otherwise supply `air_quality.geojson`, `water_quality.geojson` and
  `soil_contamination.geojson`. Only cells with all three readings are scored.
  The weights are 40%, 30% and 30%, respectively. For example, cell means of
  80, 40 and 60 give a score of 62 and the category `High`.

The example prints counts for `Low` (0–25), `Moderate` (above 25 through 50),
`High` (above 50 through 75) and `Critical` (above 75 through 100).
It computes these categories in memory. If processed earthquake or state
tables are available, the separate spatial analysis also writes the
[standard integrated dataset](../usage.md#run-the-cli-on-configured-inputs).
