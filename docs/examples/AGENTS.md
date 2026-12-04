# Maintaining Cascadia examples

Follow the [documentation guidance](../AGENTS.md). Keep the
[basic workflow](basic_workflow.py) runnable from the repository root with
synthetic points and a temporary output directory. After editing it, run
the [offline example](../usage.md#try-the-offline-example) and check the totals
and GeoJSON round trip. If the fixture values change, update the expected
totals in both the assertions and the [local guide](README.md).

Keep [custom processing](custom_processing.py) aligned with the public
[processor](../../src/data/processing.py) and [integrator](../../src/data/integration.py)
interfaces. Document any required input columns and files in the local guide
when the extension example changes.
