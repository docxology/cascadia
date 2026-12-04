# Cascadia examples

Start with [basic_workflow.py](basic_workflow.py) to verify the point-to-H3
workflow offline. Use the [locked Python setup and example command](../usage.md#try-the-offline-example)
from the repository root. The script prints a total of 7 for the first
layer and 2 for the second. It reads the temporary GeoJSON files back to
check their H3 cell IDs and removes them on exit.

[custom_processing.py](custom_processing.py) shows where to extend the
processor and integrator. It expects a separately supplied environmental
GeoJSON input with an `environmental_score` column and processed source
layers for the integration example. Consult the [source and output layout](../usage.md#run-the-cli-on-configured-inputs)
when adapting it to local data.
