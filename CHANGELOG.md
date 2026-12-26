# Changelog

## Unreleased

### Added

- Initial central routing catalog for xfetch layers.
- Ordered routes with `dev` first, then `security`, `git` and `net`.
- Route for the `wasm` layer repository (`priority: 40`), so
  `xfetch install wasm` / `xfetch layer install wasm` resolves the WebAssembly
  guest runtime layer by name.
- Bilingual discovery-structure documentation.
- Catalog validator for route order, required fields, names and built-in
  collisions. `wasm` is no longer treated as a built-in command now that it
  ships as an external layer.
- Local CI script.

### Changed

- The catalog is a routing table, not an aggregated copy of layer entries.
  Each layer repository publishes its own `index.json`.
- Route names identify layer repositories; `dev` is the first route and the
  fallback repository.
- Catalog release train stays at `0.2.0`: adding a layer route is not a structural change and does not bump `catalog_version`.
