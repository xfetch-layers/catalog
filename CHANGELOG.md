# Changelog

## Unreleased

### Added

- Initial central routing catalog for xfetch layers.
- Ordered routes with `dev` first, then `security`, `git` and `net`.
- Bilingual discovery-structure documentation.
- Catalog validator for route order, required fields, names and built-in
  collisions.
- Local CI script.

### Changed

- The catalog is a routing table, not an aggregated copy of layer entries.
  Each layer repository publishes its own `index.json`.
- Route names identify layer repositories; `dev` is the first route and the
  fallback repository.
- Catalog release train stays at `0.2.0`: adding a layer route is not a structural change and does not bump `catalog_version`.
