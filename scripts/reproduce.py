"""
Ejecuta todas las consultas de queries/ y comprueba que los resultados no cambian.
Adaptado de scripts/demo/reproduce.py del repositorio del seminario.

    uv run scripts/reproduce.py            # ejecuta, guarda results/*.csv y results/fingerprints.json
    uv run scripts/reproduce.py --check    # ejecuta y compara con las huellas guardadas

Reglas de una consulta repetible:
  * ORDER BY completo (sin él, el orden de las filas puede cambiar);
  * sin rutas absolutas ni funciones aleatorias sin semilla;
  * los números se redondean en el propio SQL.

Las huellas solo se guardan si la base es el dataset COMPLETO (ver tabla load_info),
para que nunca se entreguen resultados calculados sobre la muestra de desarrollo.
"""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import DATABASE_PATH, META_TABLE, QUERIES_DIR, RESULTS_DIR

FINGERPRINTS = RESULTS_DIR / "fingerprints.json"


def fingerprint(csv_text):
    return hashlib.sha256(csv_text.encode("utf-8")).hexdigest()[:16]


def lint(name, sql):
    """Avisos baratos que evitan los fallos de reproducibilidad más comunes."""
    warnings = []
    if not re.search(r"\border\s+by\b", sql, re.IGNORECASE):
        warnings.append("no tiene ORDER BY")
    if re.search(r"[A-Za-z]:[\\/]|/Users/|/home/", sql):
        warnings.append("contiene una ruta absoluta")
    if re.search(r"\brandom\s*\(", sql, re.IGNORECASE):
        warnings.append("usa random() sin semilla")
    for warning in warnings:
        print(f"[AVISO] {name}: {warning}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--db", default=str(DATABASE_PATH))
    parser.add_argument("--check", action="store_true", help="compara con results/fingerprints.json")
    parser.add_argument("--allow-sample", action="store_true", help="permite guardar huellas sobre una muestra")
    args = parser.parse_args()

    if not Path(args.db).exists():
        print(f"[FALLO] No existe {args.db}. Ejecuta antes: uv run scripts/01_download.py")
        return 2
    query_files = sorted(QUERIES_DIR.glob("*.sql"))
    if not query_files:
        print("[FALLO] No hay consultas en queries/*.sql")
        return 2

    expected = {}
    if args.check:
        if not FINGERPRINTS.exists():
            print("[FALLO] No existe results/fingerprints.json: ejecuta antes sin --check")
            return 2
        expected = json.loads(FINGERPRINTS.read_text(encoding="utf-8"))["queries"]

    RESULTS_DIR.mkdir(exist_ok=True)
    current, failures = {}, 0
    with duckdb.connect(args.db, read_only=True) as connection:
        meta = connection.sql(f"SELECT revision, splits, sample_rows, total_rows FROM {META_TABLE}").fetchall()[0]
        revision, splits, sample_rows, total_rows = meta
        print(f"Base: {total_rows} filas, particiones {splits}, " + (f"MUESTRA de {sample_rows}" if sample_rows else "COMPLETA"))
        if sample_rows and not args.check and not args.allow_sample:
            print("[FALLO] La base es una muestra: los resultados de la entrega se calculan con el dataset completo.\n"
                  "        Ejecuta uv run scripts/01_download.py (sin --sample) o añade --allow-sample para pruebas.")
            return 2

        for query_file in query_files:
            name = query_file.stem
            sql = query_file.read_text(encoding="utf-8")
            lint(name, sql)
            try:
                frame = connection.sql(sql).df()
            except Exception as error:
                print(f"[FALLO] {name}: error al ejecutar -> {str(error).splitlines()[0][:120]}")
                failures += 1
                continue
            csv_text = frame.to_csv(index=False, lineterminator="\n")
            (RESULTS_DIR / f"{name}.csv").write_text(csv_text, encoding="utf-8")
            current[name] = fingerprint(csv_text)
            if not args.check:
                print(f"[ OK  ] {name}: {len(frame)} filas -> results/{name}.csv")
            elif expected.get(name) == current[name]:
                print(f"[ OK  ] {name}: coincide ({len(frame)} filas)")
            else:
                print(f"[FALLO] {name}: NO coincide con la huella guardada")
                failures += 1

    if args.check:
        missing = sorted(set(expected) - set(current))
        for name in missing:
            print(f"[FALLO] {name}: está en las huellas pero no en queries/")
        failures += len(missing)
        print("\nREPRODUCIBLE" if failures == 0 else f"\nNO REPRODUCIBLE ({failures} problema/s)")
    elif failures == 0:
        payload = {
            "dataset_revision": revision,
            "splits": splits,
            "sample_rows": sample_rows,
            "total_rows": total_rows,
            "queries": current,
        }
        FINGERPRINTS.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        print("Huellas guardadas en results/fingerprints.json (súbelas con la entrega)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
