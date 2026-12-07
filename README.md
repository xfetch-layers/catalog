# xfetch-layers catalog

Central discovery and routing catalog for xfetch layers.

This repository does not contain layer implementations. It contains the
ordered routing table that tells `xfetch layer install <name>` which category
repository to search. Each layer keeps its own manifest and its own
`xfetch <layer> --help` in its own repository; each category repository keeps
its own `index.json`. The core management help is
`xfetch layer install --help`.

- English guide: [docs/en/discovery-structure.md](docs/en/discovery-structure.md)
- Guía en español: [docs/es/discovery-structure.md](docs/es/discovery-structure.md)

## Current routing

The first route is always `dev`:

```json
{
  "category": "dev",
  "priority": 0,
  "repo": "https://github.com/xfetch-layers/dev.git",
  "index": "https://raw.githubusercontent.com/xfetch-layers/dev/main/index.json"
}
```

`dev` is intentionally first. New categories are appended with a higher
`priority` value and a stable category name such as `cybersec` or `sysops`.

## Install flow

```text
xfetch layer install git-context
  -> read the central routing catalog
  -> iterate routes in order (dev first)
  -> fetch each route index
  -> find git-context
  -> install from the matching entry repo/path
  -> fall back to the default layer repo only when no route matches
```

`--repo` bypasses routing for one install. `--all`, `search`, `available` and
`update` use the routed entries.

## Validation

```bash
python3 scripts/validate.py
```

The validator enforces:

- `schema_version` is `1`;
- `dev` is the first route;
- route categories are unique;
- every route has `repo` and `index`;
- layer names are unique, safe and do not collide with built-in xfetch
  commands;
- catalog entries use `kind: "layer"`.

## Adding a category

1. Create the category repository under `github.com/xfetch-layers/<category>`.
2. Add an `index.json` at its root.
3. Add a route to `index.json` here with the next priority.
4. Validate.

## Adding a layer

1. Add the layer source and manifest to the category repository.
2. Add the entry to that category's `index.json`.
3. Run the category validator.
4. No central entry is needed when the core resolves routes dynamically.

## Security

The catalog is discovery metadata, not a capability grant. Installation still
validates the layer name, manifest, wasm artifact, optional `--sha256` and the
shipped source.

## Español

Catálogo central de descubrimiento y enrutamiento para capas de xfetch.

Este repositorio no contiene implementaciones de capas. Contiene la tabla de
rutas ordenada que indica a `xfetch layer install <nombre>` en qué repositorio
de categoría buscar. Cada capa mantiene su propio manifiesto y su propio
`xfetch <layer> --help` en su propio repositorio; cada repositorio de categoría
mantiene su propio `index.json`. La ayuda de gestión del core es
`xfetch layer install --help`.

La primera ruta es siempre `dev`. Para añadir una categoría, crea su repo,
publica su `index.json` y añade una ruta con la siguiente prioridad. Después
ejecuta:

```bash
python3 scripts/validate.py
```

La guía completa está en [docs/es/discovery-structure.md](docs/es/discovery-structure.md).
