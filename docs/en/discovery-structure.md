# Layer discovery structure

## Purpose

This repository is the central discovery and routing point for xfetch layers.
It answers one question:

> Given a layer name, which layer repository should `xfetch layer install`
> search?

It does not contain layer implementations or manifests. Those live in the layer
repositories.

```text
github.com/xfetch-layers/
├── catalog/        this repository: ordered routes
├── docs/           user and author documentation
├── dev/            layer repository: the `dev` bundle + index.json
├── Security/       layer repository: the security bundle + index.json
├── git/            layer repository: the git bundle + index.json
├── net/            layer repository: the net bundle + index.json
├── wasm/           layer repository: the wasm guest runtime + index.json
├── sysops/         future layer repository
└── .github/        org profile and community files
```

## The three levels

| Level | Repository | Responsibility |
| --- | --- | --- |
| Routing | `xfetch-layers/catalog` | Ordered routes; `dev` first |
| Layer catalog | `xfetch-layers/dev`, `xfetch-layers/security`, `xfetch-layers/git`, `xfetch-layers/net`, `xfetch-layers/wasm`, ... | One entry for the layer in that repository |
| Layer source | the layer repository root or `layers/<name>` | Manifest, Cargo crate, features, tests, README |

A layer repository is normally **one layer**: one installable bundle with
several features. `dev` is one layer with `project`, `release`, `review` and
`tools` features. It is not a catalog of independent developer layers. Git
inspection lives in its own `git` layer.

The core reads the routing catalog, then the layer index, then installs the
layer source. Each layer owns its manifest and its `xfetch <layer> --help`.

## Central routing catalog

`index.json` at the root of this repository.

```json
{
  "schema_version": 1,
  "catalog_version": "0.2.0",
  "default_category": "dev",
  "routes": [
    {
      "category": "dev",
      "priority": 0,
      "description": "Developer workflow toolkit",
      "repo": "https://github.com/xfetch-layers/dev.git",
      "index": "https://raw.githubusercontent.com/xfetch-layers/dev/main/index.json"
    },
    {
      "category": "security",
      "priority": 10,
      "description": "Security, audit and verification layers",
      "repo": "https://github.com/xfetch-layers/security.git",
      "index": "https://raw.githubusercontent.com/xfetch-layers/security/main/index.json"
    },
    {
      "category": "git",
      "priority": 20,
      "description": "Git repository inspection layer",
      "repo": "https://github.com/xfetch-layers/git.git",
      "index": "https://raw.githubusercontent.com/xfetch-layers/git/main/index.json"
    },
    {
      "category": "net",
      "priority": 30,
      "description": "Local network monitoring toolkit",
      "repo": "https://github.com/xfetch-layers/net.git",
      "index": "https://raw.githubusercontent.com/xfetch-layers/net/main/index.json"
    },
    {
      "category": "wasm",
      "priority": 40,
      "description": "WebAssembly guest runtime and tooling",
      "repo": "https://github.com/xfetch-layers/wasm.git",
      "index": "https://raw.githubusercontent.com/xfetch-layers/wasm/main/index.json"
    }
  ],
  "entries": []
}
```

### Top-level fields

| Field | Required | Meaning |
| --- | --- | --- |
| `schema_version` | Yes | Must be `1` |
| `catalog_version` | Yes | Release train of this catalog |
| `default_category` | Yes | Usually `dev`; must match the first route |
| `routes` | Yes | Ordered routes |
| `entries` | No | Reserved for explicit overrides; normally empty |

### Route fields

| Field | Required | Meaning |
| --- | --- | --- |
| `category` | Yes | Route name, normally the layer name and repository name |
| `priority` | No | Lower values are searched first; array order is authoritative |
| `description` | No | Human-readable route description |
| `repo` | Yes | Git repository used for installation |
| `index` | Yes | Raw `index.json` URL for that layer repository |

### Rules

- `dev` must be the first route.
- Route names must be unique.
- Priorities must be non-decreasing in array order when present.
- Every route must have `repo` and `index`.
- `entries` is normally empty; routing is dynamic through layer indexes.
- Adding a layer route does not change `catalog_version`; it only changes for
  structural changes to this repository (schema, layout or routing mechanics).

### Why `dev` is first

`dev` is the default and first route. It is also the fallback repository when
no route matches.

## Layer index

Each layer repository publishes `index.json` at its root. It normally has one
entry.

```json
{
  "schema_version": 1,
  "catalog_version": "0.1.0",
  "entries": [
    {
      "name": "dev",
      "description": "Developer workflow toolkit for xfetch",
      "version": "0.1.0",
      "kind": "layer",
      "runtime": "native",
      "path": ".",
      "install": "dev",
      "sdk_version": "0.3.3",
      "min_xfetch_version": "1.0.5"
    }
  ]
}
```

The layer index may omit `repo`; the core fills it from the route. If `repo` is
present, it must match the route repository. `category` may also be omitted;
the core fills it from the route.

### Entry fields

| Field | Required | Meaning |
| --- | --- | --- |
| `name` | Yes | Global layer command name |
| `description` | Yes | Short user-facing description |
| `version` | Yes | Layer package version |
| `kind` | Yes | Must be `"layer"` |
| `runtime` | Yes | `native` or `wasm` |
| `path` | Yes | Source directory inside the repository; `.` for the root |
| `install` | Yes | Install name, usually equal to `name` |
| `repo` | No | Repository override; must match the route |
| `ref` | No | Tag, branch or commit |
| `sdk_version` | No | `xfetch-layer-api` version used |
| `min_xfetch_version` | No | Minimum core version |
| `category` | No | Route override; must match the route |

## Layer source

One layer per repository is the default model.

```text
dev/
├── Cargo.toml
├── xfetch-layer.json
├── index.json
├── README.md
├── docs/
└── src/
    ├── main.rs
    └── features/
        ├── git.rs
        ├── project.rs
        ├── tools.rs
        └── review.rs
```

The root is the layer source when `xfetch-layer.json` declares the requested
name. A repository may also keep multiple sources under `layers/<name>`; the
core checks the root and those layouts.

## Install resolution

`xfetch layer install <name>`:

1. Reads the central routing catalog.
   - Default URL:
     `https://raw.githubusercontent.com/xfetch-layers/catalog/main/index.json`
   - Override with `XFETCH_LAYER_INDEX` (URL or local path).
2. If `--repo` is supplied, bypass routing and install from that repository.
3. If `<name>` is a local path, file or URL, bypass routing.
4. Otherwise iterate `routes` in order, `dev` first:
   1. fetch the route `index`;
   2. find an entry where `name` or `install` matches;
   3. fill `repo` and `category` from the route when missing;
   4. install from the resolved repository and source path.
5. If no route matches, fall back to the default layer repository, currently
   `https://github.com/xfetch-layers/dev.git`.
6. If the fallback repository does not contain the layer, report the failure.

`--all`, `search`, `available` and `update` aggregate entries from every route
in order. A route whose index cannot be fetched is reported and skipped so one
unavailable repository does not hide the rest.

## Fallbacks and errors

| Situation | Behavior |
| --- | --- |
| Central catalog unavailable | Install falls back to the default repo with a warning |
| One layer index unavailable | That route is skipped with a warning |
| Name found in a route | Install from that route |
| Name not found in any route | Try the default `dev` repository |
| Duplicate names across routes | Validation error in this catalog |
| `--offline` | Network catalog resolution is rejected before install |

## Naming rules

- Layer command names are global.
- Lowercase kebab-case: `dev`, `security`, `git`, `net`, `wasm`, `sysops`.
- The installed name is `xfetch-layer-<name>`.
- Avoid built-in xfetch commands:
  `plugin`, `extension`, `command`, `layer`, `run`, `theme`, `logo`, `effects`,
  `addon`, `update`, `doctor`, `modules`, `config`, `completions`,
  `man`, `schema`, `paths`, `env`, `build-info`, `self-uninstall`.
- A name must be unique across all routes.

## Adding a layer repository

1. Create `github.com/xfetch-layers/<name>`.
2. Add `xfetch-layer.json` at the root.
3. Add a layer `index.json` with one entry, `path: "."`.
4. Add the route to this repository:

```json
{
  "category": "sysops",
  "priority": 50,
  "description": "Operations toolkit",
  "repo": "https://github.com/xfetch-layers/sysops.git",
  "index": "https://raw.githubusercontent.com/xfetch-layers/sysops/main/index.json"
}
```

5. Keep `dev` at index 0.
6. Run:

```bash
python3 scripts/validate.py
```

## Adding a feature to a layer

1. Add the feature module under `src/features/`.
2. Register it in the layer dispatcher and help.
3. Add tests and documentation.
4. Release the same layer with a new version.

Do not add a new central route or layer entry for a feature.

## Validation

`scripts/validate.py` checks:

- `schema_version == 1`;
- `catalog_version` is present;
- `routes` is a non-empty array;
- `dev` is the first route;
- route names are unique;
- every route has `repo` and `index`;
- priorities are non-decreasing;
- `default_category` matches the first route;
- entries have `kind: "layer"`;
- entry names are safe, unique and not built-in;
- entry `runtime` is `native` or `wasm`;
- entries with a category match a route;
- entries with a repo match the route repo.

Run:

```bash
python3 scripts/validate.py
bash scripts/ci.sh
```

## Versioning

- `catalog_version` tracks structural changes to this routing repository
  (schema, layout or routing mechanics); adding a layer route does not bump it.
- Layer index `catalog_version` tracks that layer repository.
- Layer `version` is the layer package semver.
- `min_xfetch_version` is the minimum compatible core.
- `sdk_version` is the `xfetch-layer-api` version.
- Do not change `schema_version` without a deliberate core contract change.

## Local testing

Use a local catalog file:

```bash
XFETCH_LAYER_INDEX=./index.json xfetch layer search git
XFETCH_LAYER_INDEX=./index.json xfetch layer install dev
```

Use a local layer index while developing:

```json
{
  "schema_version": 1,
  "routes": [
    {
      "category": "dev",
      "priority": 0,
      "repo": "/absolute/path/to/dev",
      "index": "/absolute/path/to/dev/index.json"
    }
  ],
  "entries": []
}
```

The core treats non-URL sources as local paths for testing.

## Relation to the other repositories

| Repository | Responsibility |
| --- | --- |
| `xfetch-cli/xfetch` | Core: reads this catalog, resolves routes, installs |
| `xfetch-cli/api` | Layer protocol, WIT and SDK |
| `xfetch-layers/docs` | User and author documentation |
| `xfetch-layers/catalog` | This routing catalog |
| `xfetch-layers/dev` | First layer repository: `dev` bundle |
| `xfetch-layers/security` | Security layer repository |
| `xfetch-layers/git` | Git repository inspection layer repository |
| `xfetch-layers/net` | Local network monitoring layer repository |
| `xfetch-layers/wasm` | WebAssembly guest runtime and tooling layer repository |
| `xfetch-layers/.github` | Org profile and community files |

## Future work

- Core support for a catalog list or catalog-of-catalogs.
- Dynamic layer listing in `xfetch --help` and completions.
- Generic `xfetch schema <layer>` delegation.
- Online route health checks in CI.
