# xfetch-layers catalog

Central discovery and routing catalog for xfetch layers.

This repository does not contain layer implementations. It contains the ordered
routing table that tells `xfetch layer install <name>` which layer repository
to search. Each layer repository owns one installable layer bundle, its
manifest and its own `index.json`.

- English guide: [docs/en/discovery-structure.md](docs/en/discovery-structure.md)
- Guía en español: [docs/es/discovery-structure.md](docs/es/discovery-structure.md)

## Current routing

The first route is always `dev`; `security`, `git`, `net` and `wasm` follow:

```json
[
  {
    "category": "dev",
    "priority": 0,
    "repo": "https://github.com/xfetch-layers/dev.git",
    "index": "https://raw.githubusercontent.com/xfetch-layers/dev/main/index.json"
  },
  {
    "category": "security",
    "priority": 10,
    "repo": "https://github.com/xfetch-layers/security.git",
    "index": "https://raw.githubusercontent.com/xfetch-layers/security/main/index.json"
  },
  {
    "category": "git",
    "priority": 20,
    "repo": "https://github.com/xfetch-layers/git.git",
    "index": "https://raw.githubusercontent.com/xfetch-layers/git/main/index.json"
  },
  {
    "category": "net",
    "priority": 30,
    "repo": "https://github.com/xfetch-layers/net.git",
    "index": "https://raw.githubusercontent.com/xfetch-layers/net/main/index.json"
  },
  {
    "category": "wasm",
    "priority": 40,
    "repo": "https://github.com/xfetch-layers/wasm.git",
    "index": "https://raw.githubusercontent.com/xfetch-layers/wasm/main/index.json"
  }
]
```

`dev` is intentionally first. New layer repositories are appended with a higher
`priority` value and a stable name such as `sysops` or `cloud`.
`catalog_version` only changes for structural changes to this repository
(schema, layout or routing mechanics); adding a layer route does not bump it.

## Install flow

```text
xfetch layer install dev
  -> read the central routing catalog
  -> iterate routes in order (dev first)
  -> fetch each layer repository index
  -> find the layer entry
  -> install from the matching repository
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
- route names are unique;
- every route has `repo` and `index`;
- layer names are unique, safe and do not collide with built-in xfetch
  commands;
- catalog entries use `kind: "layer"`.

## Adding a layer repository

1. Create the layer repository under `github.com/xfetch-layers/<name>`.
2. Add `xfetch-layer.json` and an `index.json` with one entry.
3. Add a route to `index.json` here with the next priority.
4. Validate.

## Adding a feature

Add the feature to the layer crate, not to a new repository and not as a new
catalog entry. Release the same layer with a new version.

## Security

The catalog is discovery metadata, not a capability grant. Installation still
validates the layer name, manifest, wasm artifact, optional `--sha256` and the
shipped source.

## Español

Catálogo central de descubrimiento y enrutamiento para capas de xfetch.

Este repositorio no contiene implementaciones de capas. Contiene la tabla de
rutas ordenada que indica a `xfetch layer install <nombre>` en qué repositorio
de capa buscar. Cada repositorio de capa es dueño de un bundle instalable, su
manifiesto y su propio `index.json`.

La primera ruta es siempre `dev`; después siguen `security`, `git`, `net` y `wasm`. Para añadir un repo
de capa, crea su repo, publica su `index.json` y añade una ruta con la
siguiente prioridad. `catalog_version` solo cambia ante cambios estructurales
de este repositorio (esquema, layout o mecánica de enrutamiento); añadir una
ruta de capa no lo incrementa. Después ejecuta:

```bash
python3 scripts/validate.py
```

La guía completa está en [docs/es/discovery-structure.md](docs/es/discovery-structure.md).
