# Versioning and releases

`cascadia` uses calendar versioning. The planned development version is
`2026.12.29`. Use `YYYY.MM.DD` for a new day and add a numeric suffix
for a second revision on that day.

Align `pyproject.toml`, the package `__version__` when present,
`CITATION.cff`, `codemeta.json`, the manuscript's `paper.version` and
the newest numbered `CHANGELOG.md` heading. A planned heading does not
indicate a published release. Keep the previous dates with their releases.

Before publishing, regenerate derived documentation, run the
[verification checks](../verification.md), add release notes under
`docs/releases/` and replace the planned marker with the actual release
date. Create a tag only with maintainer authorization. Preserve earlier tags
and permanent identifiers.
