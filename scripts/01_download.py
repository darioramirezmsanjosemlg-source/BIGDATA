"""
Descarga el dataset de Hugging Face y crea la base DuckDB del análisis.

    uv run scripts/01_download.py                  # dataset completo (partición train, 1.200.000 filas)
    uv run scripts/01_download.py --sample 20000   # muestra fija para desarrollar sin gastar cuota
    uv run scripts/01_download.py --splits train validation test

Resultado: data/analysis.duckdb con
  * tabla `reviews`: las columnas originales + `row_id` (clave única) + `split`;
  * tabla `load_info`: qué se cargó (commit del dataset, particiones, muestra o completo).

Los datos se cargan TAL CUAL: la limpieza se decide después de perfilarlos y se hace en queries/.
La muestra es determinista (orden por hash de review_id): en cualquier ordenador salen las mismas filas.
"""

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

import duckdb
from huggingface_hub import hf_hub_download

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import (
    DATABASE_PATH,
    DATASET,
    DATASET_REVISION,
    META_TABLE,
    RAW_DIR,
    SPLIT_FILES,
    TABLE,
    format_int,
)


def download(split):
    path = hf_hub_download(
        repo_id=DATASET,
        repo_type="dataset",
        filename=SPLIT_FILES[split],
        revision=DATASET_REVISION,
        local_dir=RAW_DIR,
    )
    return Path(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--splits", nargs="+", default=["train"], choices=sorted(SPLIT_FILES))
    parser.add_argument("--sample", type=int, default=None, help="número de filas de la muestra fija")
    args = parser.parse_args()

    files = []
    for split in args.splits:
        print(f"Descargando {split} ({DATASET}@{DATASET_REVISION[:8]})...")
        files.append((split, download(split).as_posix()))

    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    if DATABASE_PATH.exists():
        DATABASE_PATH.unlink()

    union = " UNION ALL ".join(
        f"SELECT *, '{split}' AS split FROM read_parquet('{path}')" for split, path in files
    )
    limit = f"ORDER BY hash(review_id), review_id LIMIT {args.sample}" if args.sample else ""

    con = duckdb.connect(str(DATABASE_PATH))
    con.execute(
        f"""
        CREATE TABLE {TABLE} AS
        SELECT row_number() OVER (ORDER BY split, review_id) AS row_id, *
        FROM (SELECT * FROM ({union}) {limit})
        """
    )
    rows = con.sql(f"SELECT count(*) FROM {TABLE}").fetchall()[0][0]
    con.execute(
        f"""
        CREATE TABLE {META_TABLE} AS SELECT
            ? AS dataset, ? AS revision, ? AS splits, ? AS sample_rows, ? AS total_rows, ? AS loaded_at
        """,
        [DATASET, DATASET_REVISION, ",".join(args.splits), args.sample, rows,
         datetime.now(timezone.utc).isoformat(timespec="seconds")],
    )
    con.close()

    kind = f"MUESTRA de {format_int(args.sample)}" if args.sample else "dataset COMPLETO"
    print(f"[OK] {DATABASE_PATH.relative_to(DATABASE_PATH.parents[1])}: tabla {TABLE} con {format_int(rows)} filas ({kind}).")
    if args.sample:
        print("     Recuerda: los resultados finales se calculan sin --sample.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
