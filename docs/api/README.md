# Cascadia interfaces

Use the [usage guide](../usage.md) for setup, CLI examples, status behavior,
and the offline walkthrough. The checkout exposes a command-line entry
point and Python modules under `src`.

| Surface | Contract and source |
| --- | --- |
| CLI | [cascadia.py](../../cascadia.py) exposes `acquire`, `process`, `integrate`, `dashboard`, and `test`. |
| Configured inputs and acquisition | [config.py](../../src/utils/config.py) supplies the source definitions and local paths. [DataAcquirer](../../src/data/acquisition.py) can reuse local inputs unless acquisition is forced. |
| Processing and H3 | [DataProcessor](../../src/data/processing.py) cleans source geometries and writes processed tables. [H3Processor](../../src/utils/h3_utils.py) assigns cell keys to points, handles supported polygon inputs, and reconstructs cell geometries. |
| Integration and export | [DataIntegrator](../../src/data/integration.py) loads processed tables, joins their H3 keys, and writes a combined GeoJSON dataset. Its separate `export_data_layers` method returns a mapping from exported column names to GeoJSON paths. |
| Display | [CascadiaDashboard](../../src/visualization/dashboard.py) discovers `*_layer.geojson` files in the configured processed layers directory. [LayerManager](../../src/visualization/layers.py) provides layer discovery and local layer state. |

## Processing mixed geometries

`H3Processor.aggregate_to_h3(gdf, value_column, aggregation_func="sum")`
accepts points, polygons and multipolygons. Each non-null reading contributes
once to each covered cell. For two points valued 2 and 4 and a polygon
valued 12 in one cell, `count` gives 3, `mean` gives 6 and `sum` gives 18.
To refresh a cached mixed-source count or mean from an earlier version,
call `DataProcessor.process_data_source` with the same `aggregation_func`
and `force_reprocess=True`.

## Integration defaults

`merge_h3_data(data_frames, how="outer")` expects a mapping from source
names to data frames with `h3_index` and `value` columns. It renames each
`value` column to `<source>_value`, joins on the cell key, then fills missing
values in the merged frame with zero. The outer join retains keys present in
any loaded table. A loaded source with no value for that cell can therefore
produce a zero; a source whose entire file was skipped may have no column.

`create_visualization_dataset(source_names, ...)` writes
`integrated_dataset.geojson` under the configured processed-data directory
when it has a dataset. It returns `None` if no tables can be loaded, the
merged frame is empty, or a requested composite metric cannot be evaluated.
Call `export_data_layers(dataset)` separately to write dashboard layers for
eligible `int64` and `float64` columns.

The [synthetic example](../examples/README.md) checks totals and reads the
exported GeoJSON back without live inputs.
