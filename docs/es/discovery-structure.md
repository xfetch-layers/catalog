# Estructura de descubrimiento de capas

## Propósito

Este repositorio es el punto central de descubrimiento y enrutamiento de capas
de xfetch. Responde una pregunta:

> Dado un nombre de capa, ¿en qué repositorio de categoría debe buscar
> `xfetch layer install`?

No contiene implementaciones de capas, manifiestos de capas ni artefactos de
release. Eso vive en los repositorios de categoría.

```text
github.com/xfetch-layers/
├── catalog/        este repositorio: rutas ordenadas
├── docs/           documentación de usuario y autor
├── dev/            repo de categoría: capas + su propio index.json
├── cybersec/       repo de categoría: capas + su propio index.json
├── sysops/         repo de categoría: capas + su propio index.json
└── .github/        perfil de org y ficheros de comunidad
```

## Los tres niveles

| Nivel | Repositorio | Responsabilidad |
| --- | --- | --- |
| Enrutamiento | `xfetch-layers/catalog` | Rutas de categoría ordenadas; `dev` primero |
| Catálogo de categoría | `xfetch-layers/dev`, `xfetch-layers/cybersec`, ... | Lista de capas de esa categoría |
| Source de capa | `xfetch-layers/<category>/layers/<name>` | `Cargo.toml` o `xfetch-layer.json`, tests, README |

El core lee el catálogo de enrutamiento, después el índice de categoría y
después instala el source de la capa que coincide. Cada capa es dueña de su
manifiesto y de su propio `xfetch <layer> --help`.

## Catálogo central de enrutamiento

`index.json` en la raíz de este repositorio.

```json
{
  "schema_version": 1,
  "catalog_version": "0.1.0",
  "default_category": "dev",
  "routes": [
    {
      "category": "dev",
      "priority": 0,
      "description": "Capas de flujo de desarrollo",
      "repo": "https://github.com/xfetch-layers/dev.git",
      "index": "https://raw.githubusercontent.com/xfetch-layers/dev/main/index.json"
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
| `routes` | Sí | Rutas de categoría ordenadas |
| `entries` | No | Reservado para overrides explícitos; normalmente vacío |

### Campos de ruta

| Campo | Obligatorio | Significado |
| --- | --- | --- |
| `category` | Sí | Nombre estable de categoría, kebab-case minúsculas |
| `priority` | No | Valores menores se buscan primero; manda el orden del array |
| `description` | No | Descripción humana de la categoría |
| `repo` | Sí | Repositorio git usado para instalar |
| `index` | Sí | URL raw del `index.json` de esa categoría |

### Reglas

- `dev` debe ser la primera ruta.
- Los nombres de categoría deben ser únicos.
- Las prioridades deben ser no decrecientes en el orden del array si existen.
- Toda ruta debe tener `repo` e `index`.
- `entries` normalmente está vacío; el enrutamiento es dinámico mediante los
  índices de categoría.

### Por qué `dev` va primero

`dev` es la ruta por defecto y la primera. Si un nombre de capa existe en más de
una categoría (algo que no debería pasar), gana la primera ruta. Además, cuando
el catálogo no tiene una entrada explícita, el core cae al repositorio `dev`.

## Índice de categoría

Cada repositorio de categoría publica `index.json` en su raíz.

```json
{
  "schema_version": 1,
  "catalog_version": "0.1.0",
  "entries": [
    {
      "name": "git-context",
      "description": "Inyecta contexto de repositorio git en xfetch",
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

El índice de categoría puede omitir `repo`; el core lo rellena desde la ruta. Si
`repo` está presente, debe coincidir con el repo de la ruta. `category` también
puede omitirse; el core lo rellena desde la ruta.

### Campos de entrada

| Campo | Obligatorio | Significado |
| --- | --- | --- |
| `name` | Sí | Nombre global del comando de capa |
| `description` | Sí | Descripción corta para el usuario |
| `version` | Sí | Versión del paquete de la capa |
| `kind` | Sí | Debe ser `"layer"` |
| `runtime` | Sí | `native` o `wasm` |
| `path` | Sí | Directorio de source dentro del repo de categoría |
| `install` | Sí | Nombre de instalación, normalmente igual a `name` |
| `repo` | No | Override de repositorio; debe coincidir con la ruta |
| `ref` | No | Tag, branch o commit |
| `sdk_version` | No | Versión de `xfetch-layer-api` usada |
| `min_xfetch_version` | No | Versión mínima del core |
| `category` | No | Override de categoría; debe coincidir con la ruta |

## Source de capa

Cada capa mantiene su implementación y su manifiesto.

Nativa:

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

El manifiesto es la fuente de verdad de capacidades y límites. El catálogo solo
anuncia la capa.

## Resolución de install

`xfetch layer install <nombre>`:

1. Lee el catálogo central de enrutamiento.
   - URL por defecto:
     `https://raw.githubusercontent.com/xfetch-layers/catalog/main/index.json`
   - Override con `XFETCH_LAYER_INDEX` (URL o ruta local).
2. Si se pasa `--repo`, se salta el enrutamiento y se instala desde ese repo.
3. Si `<nombre>` es una ruta local, fichero o URL, se salta el enrutamiento.
4. Si no, recorre `routes` en orden, `dev` primero:
   1. descarga el `index` de la ruta;
   2. busca una entrada cuyo `name` o `install` coincida;
   3. rellena `repo` y `category` desde la ruta si faltan;
   4. instala desde el repositorio y source resueltos.
5. Si ninguna ruta coincide, cae al repo por defecto de capas, actualmente
   `https://github.com/xfetch-layers/dev.git`.
6. Si el repo de fallback no contiene la capa, reporta el fallo.

`--all`, `search`, `available` y `update` agregan entradas de todas las rutas en
orden. Una ruta cuyo índice no se pueda descargar se reporta y se omite, para
que una categoría no disponible no oculte el resto.

## Fallbacks y errores

| Situación | Comportamiento |
| --- | --- |
| Catálogo central no disponible | Install cae al repo por defecto con warning |
| Un índice de categoría no disponible | Esa ruta se omite con warning |
| Nombre encontrado en una ruta | Instala desde esa ruta |
| Nombre no encontrado en ninguna ruta | Prueba el repo por defecto `dev` |
| Nombres duplicados entre rutas | Error de validación en este catálogo |
| `--offline` | La resolución de catálogo por red se rechaza antes de instalar |

## Reglas de nombres

- Los nombres de comando de capa son globales.
- Kebab-case en minúsculas: `git-context`, `sec-audit`, `ops-disk`.
- El nombre instalado es `xfetch-layer-<name>`.
- Evita comandos built-in de xfetch:
  `plugin`, `extension`, `command`, `layer`, `run`, `theme`, `logo`, `effects`,
  `addon`, `wasm`, `update`, `doctor`, `modules`, `config`, `completions`,
  `man`, `schema`, `paths`, `env`, `build-info`, `self-uninstall`.
- Prefiere prefijos de categoría cuando pueda haber colisión:
  `dev-git`, `sec-scan`, `ops-disk`.
- Un nombre debe ser único en todas las categorías.

## Añadir una categoría

1. Crear `github.com/xfetch-layers/<category>`.
2. Añadir un `index.json` de categoría.
3. Añadir la ruta a este repositorio:

```json
{
  "category": "cybersec",
  "priority": 10,
  "description": "Capas de seguridad y auditoría",
  "repo": "https://github.com/xfetch-layers/cybersec.git",
  "index": "https://raw.githubusercontent.com/xfetch-layers/cybersec/main/index.json"
}
```

4. Mantener `dev` en el índice 0.
5. Ejecutar:

```bash
python3 scripts/validate.py
```

## Añadir una capa

1. Añadir `layers/<name>` al repo de categoría.
2. Compilar el binario nativo o el artefacto wasm.
3. Añadir la entrada al `index.json` de la categoría.
4. Ejecutar el validador de la categoría.
5. Ejecutar el validador de este repositorio para comprobar colisiones.

No hace falta una entrada central cuando el enrutamiento es dinámico.

## Validación

`scripts/validate.py` comprueba:

- `schema_version == 1`;
- `catalog_version` presente;
- `routes` es un array no vacío;
- `dev` es la primera ruta;
- nombres de categoría únicos;
- toda ruta tiene `repo` e `index`;
- prioridades no decrecientes;
- `default_category` coincide con la primera ruta;
- las entradas tienen `kind: "layer"`;
- nombres de capa seguros, únicos y no built-in;
- `runtime` es `native` o `wasm`;
- entradas con categoría coinciden con una ruta;
- entradas con repo coinciden con el repo de la ruta.

Ejecutar:

```bash
python3 scripts/validate.py
bash scripts/ci.sh
```

## Versionado

- `catalog_version` sigue el tren de release de este repositorio de rutas.
- El `catalog_version` del índice de categoría sigue el tren de ese repo.
- La `version` de la capa es el semver del paquete.
- `min_xfetch_version` es la versión mínima compatible del core.
- `sdk_version` es la versión de `xfetch-layer-api`.
- No cambies `schema_version` sin un cambio deliberado del contrato del core.

## Pruebas locales

Usa un catálogo local:

```bash
XFETCH_LAYER_INDEX=./index.json xfetch layer search git
XFETCH_LAYER_INDEX=./index.json xfetch layer install git-context
```

Usa un índice de categoría local mientras desarrollas:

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
| `xfetch-layers/dev` | Primera categoría, capas dev |
| `xfetch-layers/<category>` | Categorías adicionales |
| `xfetch-layers/.github` | Perfil de org y ficheros de comunidad |

## Trabajo futuro

- Soporte del core para una lista de catálogos o catálogo-de-catálogos.
- Listado dinámico de capas en `xfetch --help` y completions.
- Delegación genérica de `xfetch schema <layer>`.
- Comprobación online de salud de rutas en CI.
