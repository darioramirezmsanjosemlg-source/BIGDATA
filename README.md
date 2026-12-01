# Reseñas de Amazon en 6 idiomas: análisis reproducible con IA

Análisis del dataset [`srvmishra832/multilingual-amazon-reviews-6-languages`](https://huggingface.co/datasets/srvmishra832/multilingual-amazon-reviews-6-languages)
(1.200.000 reseñas en la partición `train`; idiomas de, en, es, fr, ja, zh) con DuckDB y Claude Code.

- Pregunta de investigación: [question.md](question.md)
- Informe: [report.md](report.md)
- Reglas de trabajo para Claude: [CLAUDE.md](CLAUDE.md)

## Requisitos

Git, [uv](https://docs.astral.sh/uv/getting-started/installation/) y, para trabajar con la IA, [Claude Code](https://code.claude.com/docs/en/setup).
Unos 2 GB libres (dataset ~200 MB + librerías).

## Repetir el análisis paso a paso

Todos los comandos se ejecutan desde la raíz del repositorio.

1. Instalar Python y las librerías con las versiones exactas de `uv.lock`:

   ```bash
   uv sync
   ```

2. Descargar los datos y crear `data/analysis.duckdb` (commit del dataset fijado en `scripts/common.py`):

   ```bash
   uv run scripts/01_download.py
   ```

3. Ejecutar todas las consultas de `queries/` y comprobar que los resultados coinciden con los entregados:

   ```bash
   uv run scripts/reproduce.py --check
   ```

   Tiene que terminar en **REPRODUCIBLE**.

<!-- TODO: añadir aquí los scripts de análisis (p. ej. clasificación de texto) en el orden en que se ejecutan. -->

## Desarrollo con una muestra

Para construir el sistema sin gastar cuota ni tiempo, se trabaja con una muestra fija (las mismas filas en cualquier ordenador):

```bash
uv run scripts/01_download.py --sample 20000
```

`reproduce.py` se niega a guardar huellas sobre una muestra: los resultados entregados siempre se calculan con el dataset completo.

## Servidor MCP de DuckDB (para Claude Code)

```bash
cp .mcp.json.example .mcp.json
```

Usa la ruta relativa `data/analysis.duckdb` y abre la base **en solo lectura** (es el modo por defecto de
`mcp-server-motherduck`; solo `--read-write` lo cambiaría, y no se usa). `.mcp.json` no se sube al repositorio.
Abre Claude Code siempre en la raíz del repositorio y comprueba el servidor con `/mcp`.

## Estructura

| Ruta | Contenido |
|---|---|
| `scripts/01_download.py` | Descarga y creación de la base DuckDB |
| `scripts/reproduce.py` | Ejecuta `queries/` y guarda/compara las huellas |
| `scripts/common.py` | Rutas y ajustes compartidos |
| `queries/` | Consultas SQL del análisis, numeradas |
| `results/` | Resultados que respaldan cada cifra del informe + `fingerprints.json` |
| `.claude/skills/` | Skill del dataset y skill de método |

Los datos (`data/`) no se suben: se descargan con el script.
