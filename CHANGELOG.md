# Changelog

## Unreleased

### Added

- Initial central routing catalog for xfetch layers.
- Ordered routes with `dev` first and `security` second.
- Bilingual discovery-structure documentation.
- Catalog validator for route order, required fields, names and built-in
  collisions.
- Local CI script.

### Changed

- The catalog is a routing table, not an aggregated copy of layer entries.
  Each layer repository publishes its own `index.json`.
- Route names identify layer repositories; `dev` is the first route and the
  fallback repository.
