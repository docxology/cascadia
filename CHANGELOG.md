# Changelog

All notable changes to `cascadia` are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and
[Calendar Versioning](https://calver.org/).

## [Unreleased]

### Fixed

- Count and average point and polygon observations together in each H3 cell.
  Reprocess cached mixed-source counts and means with `force_reprocess=True`.
- Report processed-table write failures and preserve the previous CSV and cache.
- Compute the custom example's risk categories from its environmental readings.
- Clarify when integration can export a partial dataset and mark CAS-002 through
  CAS-004 complete in the backlog.

## [2026.12.29] (planned)

### Changed

- Adopt calendar versions for development. Keep existing release identifiers.

## [0.1.0] - 2026-12-26

### Added

- Docxology public-repository standard surfaces: `docs/`, `docs/manuscript/`,
  `docs/api/`, `docs/guides/`, verification notes, citation metadata, tests/CI
  baseline, and version alignment.
