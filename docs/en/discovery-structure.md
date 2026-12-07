# Layer discovery structure

## Purpose

This repository is the central discovery and routing point for xfetch layers.
It answers one question:

> Given a layer name, which category repository should `xfetch layer install`
> search?

It does not contain layer implementations, layer manifests or release
artifacts. Those live in the category repositories.

```text
github.com/xfetch-layers/
├── catalog/        this repository: ordered routes
├── docs/           user and author documentation
├── dev/            category repository: layers + own index.json
├── cybersec/       category repository: layers + own index.json
├── sysops/         category repository: layers + own index.json
└── .github/        org profile and community files
```

## The three levels

| Level | Repository | Responsibility |
| --- | --- | --- |
| Routing | `xfetch-layers/catalog` | Ordered category routes; `dev` first |
| Category catalog | `xfetch-layers/dev`, `xfetch-layers/cybersec`, ... | List of layers in that category |
| Layer source | `xfetch-layers/<category>/layers/<name>` | `Cargo.toml` or `xfetch-layer.json`, tests, README |

The core reads the routing catalog, then the category index, then installs the
matching layer source. Each layer owns its own manifest and its own
`xfetch <layer> --help`.

## Central routing catalog

`index.json` at the root of this repository.

```json
{
  "schema_version": 1,
  "catalog_version": "0.1.0",
  "default_category": "dev",
  "routes": [
    {
      "category": "dev",
      "priority": 0,
      "description": "Developer workflow layers",
      "repo": "https://github.com/xfetch-layers/dev.git",
      "index": "https://raw.githubusercontent.com/xfetch-layers/dev/main/index.json"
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
| `routes` | Yes | Ordered category routes |
| `entries` | No | Reserved for explicit overrides; normally empty |

### Route fields

| Field | Required | Meaning |
| --- | --- | --- |
| `category` | Yes | Stable category name, lowercase kebab-case |
| `priority` | No | Lower values are searched first; array order is authoritative |
| `description` | No | Human-readable category description |
| `repo` | Yes | Git repository used for installation |
| `index` | Yes | Raw `index.json` URL for that category |

### Rules

- `dev` must be the first route.
- Category names must be unique.
- Priorities must be non-decreasing in array order when present.
- Every route must have `repo` and `index`.
- `entries` is normally empty; routing is dynamic through category indexes.

### Why `dev` is first

`dev` is the default and first route. When a layer name exists in more than one
category (which should not happen), the first route wins. More importantly,
when the catalog has no explicit entry, the core falls back to the `dev`
repository.

## Category index

Each category repository publishes `index.json` at its root.

```json
{
  "schema_version": 1,
  "catalog_version": "0.1.0",
  "entries": [
    {
      "name": "git-context",
      "description": "Inject git repository context into xfetch",
      "version": "0.1.0",
      "kind": "layer",
      "runtime": "native",
      "path": "layers/git-context",
      "install": "git-context",
      "sdk_version": "0.3.3",
      "min_xfetch_version": "1.0.5"
    }
  ]
}
```

The category index may omit `repo`; the core fills it from the route. If `repo`
is present, it must match the route repository. `category` may also be omitted;
the core fills it from the route.

### Entry fields

| Field | Required | Meaning |
| --- | --- | --- |
| `name` | Yes | Global layer command name |
| `description` | Yes | Short user-facing description |
| `version` | Yes | Layer package version |
| `kind` | Yes | Must be `"layer"` |
| `runtime` | Yes | `native` or `wasm` |
| `path` | Yes | Source directory inside the category repository |
| `install` | Yes | Install name, usually equal to `name` |
| `repo` | No | Repository override; must match the route |
| `ref` | No | Tag, branch or commit |
| `sdk_version` | No | `xfetch-layer-api` version used |
| `min_xfetch_version` | No | Minimum core version |
| `category` | No | Category override; must match the route |

## Layer source

Each layer keeps its own implementation and manifest.

Native:

```text
dev/layers/git-context/
├── Cargo.toml
├── README.md
└── src/main.rs
```

Wasm:

```text
dev/layers/git-context/
├── Cargo.toml
├── README.md
├── src/main.rs
├── xfetch-layer.json
└── dist/xfetch-layer-git-context.wasm
```

The manifest is the source of truth for capabilities and limits. The catalog
only advertises the layer.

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
unavailable category does not hide the rest.

## Fallbacks and errors

| Situation | Behavior |
| --- | --- |
| Central catalog unavailable | Install falls back to the default repo with a warning |
| One category index unavailable | That route is skipped with a warning |
| Name found in a route | Install from that route |
| Name not found in any route | Try the default `dev` repository |
| Duplicate names across routes | Validation error in this catalog |
| `--offline` | Network catalog resolution is rejected before install |

## Naming rules

- Layer command names are global.
- Lowercase kebab-case: `git-context`, `sec-audit`, `ops-disk`.
- The installed name is `xfetch-layer-<name>`.
- Avoid built-in xfetch commands:
  `plugin`, `extension`, `command`, `layer`, `run`, `theme`, `logo`, `effects`,
  `addon`, `wasm`, `update`, `doctor`, `modules`, `config`, `completions`,
  `man`, `schema`, `paths`, `env`, `build-info`, `self-uninstall`.
- Prefer category prefixes when collisions are possible:
  `dev-git`, `sec-scan`, `ops-disk`.
- A name must be unique across all categories.

## Adding a category

1. Create `github.com/xfetch-layers/<category>`.
2. Add a category `index.json`.
3. Add the route to this repository:

```json
{
  "category": "cybersec",
  "priority": 10,
  "description": "Security and audit layers",
  "repo": "https://github.com/xfetch-layers/cybersec.git",
  "index": "https://raw.githubusercontent.com/xfetch-layers/cybersec/main/index.json"
}
```

4. Keep `dev` at index 0.
5. Run:

```bash
python3 scripts/validate.py
```

## Adding a layer

1. Add `layers/<name>` to the category repository.
2. Build the native binary or wasm artifact.
3. Add the entry to the category `index.json`.
4. Run the category validator.
5. Run this repository validator to ensure no name collisions.

No central entry is required when routing is dynamic.

## Validation

`scripts/validate.py` checks:

- `schema_version == 1`;
- `catalog_version` is present;
- `routes` is a non-empty array;
- `dev` is the first route;
- category names are unique;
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

- `catalog_version` tracks this routing repository's release train.
- Category index `catalog_version` tracks that category repository.
- Layer `version` is the layer package semver.
- `min_xfetch_version` is the minimum compatible core.
- `sdk_version` is the `xfetch-layer-api` version.
- Do not change `schema_version` without a deliberate core contract change.

## Local testing

Use a local catalog file:

```bash
XFETCH_LAYER_INDEX=./index.json xfetch layer search git
XFETCH_LAYER_INDEX=./index.json xfetch layer install git-context
```

Use a local category index while developing:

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
| `xfetch-layers/dev` | First category, dev layers |
| `xfetch-layers/<category>` | Additional categories |
| `xfetch-layers/.github` | Org profile and community files |

## Future work

- Core support for a catalog list or catalog-of-catalogs.
- Dynamic layer listing in `xfetch --help` and completions.
- Generic `xfetch schema <layer>` delegation.
- Online route health checks in CI.
