# Cascadia

Cascadia acquires geospatial inputs, aggregates their values into H3 cells,
joins the resulting datasets, and visualizes exported layers in Dash.

![Cascadia workflow showing source acquisition, H3 processing, data integration, and the interactive dashboard](docs/assets/overview.svg)

Start with the [documentation index](docs/README.md). It links to
[installation and usage](docs/usage.md), an [offline example](docs/usage.md#try-the-offline-example),
and the [software methods manuscript](docs/manuscript/README.md).

The [citation metadata](CITATION.cff) identifies the software. The
[backlog](TODO.md) records open implementation questions.

Licensed under the [MIT License](LICENSE).

## Tests

Run the offline test suite with `uv run pytest tests -q`; see [docs/verification.md](docs/verification.md).
