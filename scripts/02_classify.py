"""
Clasifica una muestra fija de reseñas con un modelo de sentimiento (1-5 estrellas) y guarda las predicciones.

    uv run scripts/02_classify.py                    # muestra del análisis: 400 reseñas por idioma y estrella
    uv run scripts/02_classify.py --per-cell 10      # prueba rápida (300 reseñas)
    uv run scripts/02_classify.py --repeated         # TODAS las reseñas con texto repetido en de, en, es, fr

Muestra: dentro de cada (idioma, estrellas) se toman las `--per-cell` reseñas con menor hash(review_id).
Es determinista (las mismas filas en cualquier ordenador) y respeta el diseño equilibrado del corpus.
Los textos se recortan a --max-tokens (256 por defecto) para que quepa en un portátil sin GPU;
la columna n_tokens permite contar cuántos se recortaron.

Con --repeated se clasifican todas las reseñas cuyo review_body aparece más de una vez en su idioma
(subpregunta 5) y la salida va a results/predictions_repeated.csv y results/predictions_repeated_meta.json.

Salida (se sube al repositorio, porque respalda las cifras del informe):
  * results/predictions.csv       row_id, predicted_stars, confidence, n_tokens
  * results/predictions_meta.json modelo, commit del modelo, tamaño de muestra, duración

El trabajo se guarda por idioma en results/.partial/: si se interrumpe, al relanzar sigue donde lo dejó.
Las consultas de queries/ leen results/predictions.csv; no hace falta volver a ejecutar el modelo para reproducirlas.
"""

import argparse
import json
import os
import sys
import time
from pathlib import Path

import duckdb
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import (
    DATABASE_PATH,
    META_TABLE,
    MODEL_LANGUAGES,
    PREDICTIONS_META_PATH,
    PREDICTIONS_PATH,
    RESULTS_DIR,
    SENTIMENT_MODEL,
    SENTIMENT_MODEL_REVISION,
    TABLE,
    format_int,
)

PARTIAL_DIR = RESULTS_DIR / ".partial"
LANGUAGES = ["de", "en", "es", "fr", "ja", "zh"]


def load_sample(language, per_cell):
    with duckdb.connect(str(DATABASE_PATH), read_only=True) as con:
        sample_rows = con.sql(f"SELECT sample_rows FROM {META_TABLE}").fetchall()[0][0]
        if sample_rows:
            print(f"[AVISO] La base es una muestra de {format_int(sample_rows)} filas: úsalo solo para pruebas.")
        return con.execute(
            f"""
            SELECT row_id, review_body
            FROM (
                SELECT row_id, review_body,
                       row_number() OVER (PARTITION BY stars ORDER BY hash(review_id), review_id) AS rn
                FROM {TABLE}
                WHERE language = ?
            )
            WHERE rn <= ?
            ORDER BY row_id
            """,
            [language, per_cell],
        ).df()


def load_repeated(language):
    """Todas las reseñas del idioma cuyo texto exacto aparece más de una vez (cada copia es una fila)."""
    with duckdb.connect(str(DATABASE_PATH), read_only=True) as con:
        return con.execute(
            f"""
            SELECT row_id, review_body
            FROM (
                SELECT row_id, review_body, count(*) OVER (PARTITION BY review_body) AS copies
                FROM {TABLE}
                WHERE language = ?
            )
            WHERE copies > 1
            ORDER BY row_id
            """,
            [language],
        ).df()


def build_classifier(batch_size, max_tokens):
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer, pipeline

    torch.set_num_threads(os.cpu_count() or 1)

    tokenizer = AutoTokenizer.from_pretrained(SENTIMENT_MODEL, revision=SENTIMENT_MODEL_REVISION)
    model = AutoModelForSequenceClassification.from_pretrained(SENTIMENT_MODEL, revision=SENTIMENT_MODEL_REVISION)
    return tokenizer, pipeline(
        "sentiment-analysis", model=model, tokenizer=tokenizer,
        truncation=True, max_length=max_tokens, batch_size=batch_size, device=-1,
    )


def classify(tokenizer, classifier, frame, chunk=256):
    # Ordenar por longitud agrupa textos parecidos en cada lote: menos relleno, bastante más rápido.
    order = frame["review_body"].str.len().sort_values(kind="stable").index
    texts = frame.loc[order, "review_body"].tolist()
    outputs, start = [], time.time()
    for i in range(0, len(texts), chunk):
        outputs.extend(classifier(texts[i:i + chunk]))
        done = min(i + chunk, len(texts))
        print(f"    {format_int(done)}/{format_int(len(texts))}  ({done / (time.time() - start):.0f} textos/s)", flush=True)
    result = pd.DataFrame({
        "row_id": frame.loc[order, "row_id"].to_numpy(),
        # Las etiquetas del modelo son "1 star" ... "5 stars".
        "predicted_stars": [int(o["label"].split()[0]) for o in outputs],
        "confidence": [round(float(o["score"]), 3) for o in outputs],
        # Tokens del texto completo (sin recortar): si supera --max-tokens, el modelo solo vio el principio.
        "n_tokens": [len(ids) for ids in tokenizer(texts, truncation=False)["input_ids"]],
    })
    return result.sort_values("row_id").reset_index(drop=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--per-cell", type=int, default=400, help="reseñas por (idioma, estrellas)")
    parser.add_argument("--max-tokens", type=int, default=256, help="tokens máximos que ve el modelo")
    parser.add_argument("--languages", nargs="+", default=None, choices=LANGUAGES,
                        help="por defecto: los 6 idiomas; con --repeated, solo los que soporta el modelo")
    parser.add_argument("--repeated", action="store_true", help="clasifica todas las reseñas con texto repetido")
    parser.add_argument("--batch-size", type=int, default=32)
    args = parser.parse_args()
    args.languages = args.languages or (MODEL_LANGUAGES if args.repeated else LANGUAGES)
    if args.repeated:
        out_path = RESULTS_DIR / "predictions_repeated.csv"
        meta_path = RESULTS_DIR / "predictions_repeated_meta.json"
        tag, sampling = "repeated", "todas las reseñas cuyo review_body aparece más de una vez en su idioma"
    else:
        out_path, meta_path = PREDICTIONS_PATH, PREDICTIONS_META_PATH
        tag, sampling = str(args.per_cell), "por (language, stars): las per_cell filas con menor hash(review_id)"

    if not DATABASE_PATH.exists():
        print("[FALLO] No existe data/analysis.duckdb. Ejecuta antes: uv run scripts/01_download.py")
        return 2

    PARTIAL_DIR.mkdir(parents=True, exist_ok=True)
    classifier, started = None, time.time()
    parts = []
    for language in args.languages:
        partial = PARTIAL_DIR / f"{language}_{tag}_{args.max_tokens}.csv"
        if partial.exists():
            print(f"[ OK  ] {language}: ya clasificado ({partial.name})")
        else:
            frame = load_repeated(language) if args.repeated else load_sample(language, args.per_cell)
            print(f"Clasificando {language}: {format_int(len(frame))} reseñas")
            classifier = classifier or build_classifier(args.batch_size, args.max_tokens)
            classify(*classifier, frame).to_csv(partial, index=False, lineterminator="\n")
        parts.append(pd.read_csv(partial))

    predictions = pd.concat(parts).sort_values("row_id")
    predictions.to_csv(out_path, index=False, lineterminator="\n")
    meta = {
        "model": SENTIMENT_MODEL,
        "model_revision": SENTIMENT_MODEL_REVISION,
        "per_cell": None if args.repeated else args.per_cell,
        "max_tokens": args.max_tokens,
        "languages": args.languages,
        "n_predictions": len(predictions),
        "sampling": sampling,
        "seconds_last_run": round(time.time() - started),
    }
    meta_path.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(f"[OK] {format_int(len(predictions))} predicciones -> results/{out_path.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
