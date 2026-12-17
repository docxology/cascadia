# Pipeline and data contracts

Acquisition downloads files from configured endpoints and reuses existing
local files unless a fresh download is requested. The earthquake source
uses the USGS GeoJSON feed [@usgs-feed]. Processing normalizes supported inputs to
WGS 84 and removes null and duplicate geometries. H3 assigns a cell key
to each point or supplies a polygon cover for supported polygon inputs
[@h3-docs]. Cell-level aggregation uses the configured value column.

![Cascadia moves from cached acquisition through H3 processing and integration to separately exported layers in Dash.](../../output/figures/cascadia-overview.png){#fig:cascadia-overview}

By default the integrator outer-joins loaded source tables on `h3_index`
and renames each table’s `value` column to `<source>_value`. It fills missing
values in the joined table with zero, so an output zero may represent a
missing input rather than an observed zero. The integrator reconstructs cell
geometries in the integrated GeoJSON and can export eligible numeric columns
as separate GeoJSON files.
The Dash interface [@dash-docs] discovers these layer files and exposes
them through map controls.
