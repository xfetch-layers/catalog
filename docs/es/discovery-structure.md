# Estructura de descubrimiento de capas

## Propósito

Este repositorio es el punto central de descubrimiento y enrutamiento de capas
de xfetch. Responde una pregunta:

> Dado un nombre de capa, ¿en qué repositorio de capa debe buscar
> `xfetch layer install`?

No contiene implementaciones ni manifiestos. Eso vive en los repositorios de
capa.

```text
github.com/xfetch-layers/
├── catalog/        este repositorio: rutas ordenadas
├── docs/           documentación de usuario y autor
├── dev/              repo de capa: bundle `dev` + index.json
├── Security/         repo de capa: bundle de seguridad + index.json
├── git/              repo de capa: bundle git + index.json
├── net/              repo de capa: bundle net + index.json
├── wasm/             repo de capa: runtime de invitados wasm + index.json
├── sysops/           futuro repo de capa
└── .github/        perfil de org y ficheros de comunidad
```

## Los tres niveles

| Nivel | Repositorio | Responsabilidad |
| --- | --- | --- |
| Enrutamiento | `xfetch-layers/catalog` | Rutas ordenadas; `dev` primero |
| Catálogo de capa | `xfetch-layers/dev`, `xfetch-layers/security`, `xfetch-layers/git`, `xfetch-layers/net`, `xfetch-layers/wasm`, ... | Una entrada para la capa del repo |
| Source de capa | raíz del repo o `layers/<name>` | Manifiesto, crate, features, tests, README |

Un repositorio de capa es normalmente **una capa**: un bundle instalable con
varias features. `dev` es una capa con features `project`, `release`, `review`
y `tools`. No es un catálogo de capas independientes de desarrollo. La
inspección de Git vive en su propia capa `git`.

El core lee el catálogo de enrutamiento, después el índice de la capa y después
instala el source. Cada capa es dueña de su manifiesto y de su
`xfetch <layer> --help`.

## Catálogo central de enrutamiento

`index.json` en la raíz de este repositorio.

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

### Campos top-level

| Campo | Obligatorio | Significado |
| --- | --- | --- |
| `schema_version` | Sí | Debe ser `1` |
| `catalog_version` | Sí | Tren de release de este catálogo |
| `default_category` | Sí | Normalmente `dev`; debe coincidir con la primera ruta |
| `routes` | Sí | Rutas ordenadas |
| `entries` | No | Reservado para overrides; normalmente vacío |

### Campos de ruta

| Campo | Obligatorio | Significado |
| --- | --- | --- |
| `category` | Sí | Nombre de ruta, normalmente capa y repo |
| `priority` | No | Valores menores se buscan primero; manda el orden del array |
| `description` | No | Descripción humana |
| `repo` | Sí | Repositorio git usado para instalar |
| `index` | Sí | URL raw del `index.json` del repo de capa |

### Reglas

- `dev` debe ser la primera ruta.
- Los nombres de ruta deben ser únicos.
- Las prioridades deben ser no decrecientes en el orden del array si existen.
- Toda ruta debe tener `repo` e `index`.
- `entries` normalmente está vacío; el enrutamiento es dinámico.
- Añadir una ruta de capa no cambia `catalog_version`; solo cambia ante
  cambios estructurales de este repositorio (esquema, layout o mecánica de
  enrutamiento).

### Por qué `dev` va primero

`dev` es la ruta por defecto y la primera. También es el repo de fallback cuando
ninguna ruta coincide.

## Índice de capa

Cada repositorio de capa publica `index.json` en su raíz. Normalmente tiene una
entrada.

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

El índice puede omitir `repo`; el core lo rellena desde la ruta. Si `repo` está
presente, debe coincidir con el repo de la ruta. `category` también puede
omitirse; el core lo rellena desde la ruta.

### Campos de entrada

| Campo | Obligatorio | Significado |
| --- | --- | --- |
| `name` | Sí | Nombre global del comando de capa |
| `description` | Sí | Descripción corta |
| `version` | Sí | Versión del paquete |
| `kind` | Sí | Debe ser `"layer"` |
| `runtime` | Sí | `native` o `wasm` |
| `path` | Sí | Directorio de source; `.` para la raíz |
| `install` | Sí | Nombre de instalación, normalmente igual a `name` |
| `repo` | No | Override de repositorio; debe coincidir con la ruta |
| `ref` | No | Tag, branch o commit |
| `sdk_version` | No | Versión de `xfetch-layer-api` usada |
| `min_xfetch_version` | No | Versión mínima del core |
| `category` | No | Override de ruta; debe coincidir |

## Source de capa

El modelo por defecto es una capa por repositorio.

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

La raíz es el source de la capa cuando `xfetch-layer.json` declara el nombre
solicitado. Un repositorio también puede tener varios sources bajo
`layers/<name>`; el core comprueba la raíz y esos layouts.

## Resolución de install

`xfetch layer install <nombre>`:

1. Lee el catálogo central de enrutamiento.
   - URL por defecto:
     `https://raw.githubusercontent.com/xfetch-layers/catalog/main/index.json`
   - Override con `XFETCH_LAYER_INDEX` (URL o ruta local).
2. Si se pasa `--repo`, se salta el enrutamiento.
3. Si `<nombre>` es ruta local, fichero o URL, se salta el enrutamiento.
4. Si no, recorre `routes` en orden, `dev` primero:
   1. descarga el `index` de la ruta;
   2. busca una entrada cuyo `name` o `install` coincida;
   3. rellena `repo` y `category` desde la ruta si faltan;
   4. instala desde el repositorio y source resueltos.
5. Si ninguna ruta coincide, cae al repo por defecto,
   `https://github.com/xfetch-layers/dev.git`.
6. Si el repo de fallback no contiene la capa, reporta el fallo.

`--all`, `search`, `available` y `update` agregan entradas de todas las rutas en
orden. Una ruta cuyo índice no se pueda descargar se reporta y se omite.

## Fallbacks y errores

| Situación | Comportamiento |
| --- | --- |
| Catálogo central no disponible | Install cae al repo por defecto con warning |
| Un índice de capa no disponible | Esa ruta se omite con warning |
| Nombre encontrado en una ruta | Instala desde esa ruta |
| Nombre no encontrado | Prueba el repo por defecto `dev` |
| Nombres duplicados entre rutas | Error de validación |
| `--offline` | La resolución por red se rechaza antes de instalar |

## Reglas de nombres

- Los nombres de comando son globales.
- Kebab-case en minúsculas: `dev`, `security`, `git`, `net`, `wasm`, `sysops`.
- El nombre instalado es `xfetch-layer-<name>`.
- Evita comandos built-in de xfetch:
  `plugin`, `extension`, `command`, `layer`, `run`, `theme`, `logo`, `effects`,
  `addon`, `update`, `doctor`, `modules`, `config`, `completions`,
  `man`, `schema`, `paths`, `env`, `build-info`, `self-uninstall`.
- Un nombre debe ser único en todas las rutas.

## Añadir un repositorio de capa

1. Crear `github.com/xfetch-layers/<name>`.
2. Añadir `xfetch-layer.json` en la raíz.
3. Añadir un `index.json` con una entrada, `path: "."`.
4. Añadir la ruta a este repositorio:

```json
{
  "category": "sysops",
  "priority": 50,
  "description": "Operations toolkit",
  "repo": "https://github.com/xfetch-layers/sysops.git",
  "index": "https://raw.githubusercontent.com/xfetch-layers/sysops/main/index.json"
}
```

5. Mantener `dev` en el índice 0.
6. Ejecutar:

```bash
python3 scripts/validate.py
```

## Añadir una feature a una capa

1. Añadir el módulo de feature bajo `src/features/`.
2. Registrarlo en el dispatcher y el help.
3. Añadir tests y documentación.
4. Publicar la misma capa con nueva versión.

No añadas una ruta central ni una entrada de capa nueva por una feature.

## Validación

`scripts/validate.py` comprueba:

- `schema_version == 1`;
- `catalog_version` presente;
- `routes` es un array no vacío;
- `dev` es la primera ruta;
- nombres de ruta únicos;
- toda ruta tiene `repo` e `index`;
- prioridades no decrecientes;
- `default_category` coincide con la primera ruta;
- las entradas tienen `kind: "layer"`;
- nombres seguros, únicos y no built-in;
- `runtime` es `native` o `wasm`;
- entradas con categoría coinciden con una ruta;
- entradas con repo coinciden con el repo de la ruta.

Ejecutar:

```bash
python3 scripts/validate.py
bash scripts/ci.sh
```

## Versionado

- `catalog_version` sigue los cambios estructurales de este repositorio de
  rutas (esquema, layout o mecánica de enrutamiento); añadir una ruta de capa
  no lo incrementa.
- El `catalog_version` del índice de capa sigue el tren del repo de capa.
- La `version` de la capa es el semver del paquete.
- `min_xfetch_version` es la versión mínima compatible del core.
- `sdk_version` es la versión de `xfetch-layer-api`.
- No cambies `schema_version` sin un cambio deliberado de contrato.

## Pruebas locales

Usa un catálogo local:

```bash
XFETCH_LAYER_INDEX=./index.json xfetch layer search git
XFETCH_LAYER_INDEX=./index.json xfetch layer install dev
```

Usa un índice de capa local mientras desarrollas:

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

El core trata las fuentes que no son URL como rutas locales para pruebas.

## Relación con los otros repositorios

| Repositorio | Responsabilidad |
| --- | --- |
| `xfetch-cli/xfetch` | Core: lee este catálogo, resuelve rutas, instala |
| `xfetch-cli/api` | Protocolo de capas, WIT y SDK |
| `xfetch-layers/docs` | Documentación de usuario y autor |
| `xfetch-layers/catalog` | Este catálogo de enrutamiento |
| `xfetch-layers/dev` | Primer repo de capa: bundle `dev` |
| `xfetch-layers/security` | Repo de capa de seguridad |
| `xfetch-layers/git` | Repo de capa de inspección de Git |
| `xfetch-layers/net` | Repo de capa de monitorización de red local |
| `xfetch-layers/wasm` | Repo de capa del runtime de invitados WebAssembly y sus herramientas |
| `xfetch-layers/.github` | Perfil de org y ficheros de comunidad |

## Trabajo futuro

- Soporte del core para una lista de catálogos o catálogo-de-catálogos.
- Listado dinámico de capas en `xfetch --help` y completions.
- Delegación genérica de `xfetch schema <layer>`.
- Comprobación online de salud de rutas en CI.
