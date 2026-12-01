"""Rutas y ajustes compartidos por todos los scripts del proyecto.

Todas las rutas son relativas a la raíz del repositorio: nada depende del ordenador.
"""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
DATABASE_PATH = DATA_DIR / "analysis.duckdb"
QUERIES_DIR = ROOT / "queries"
RESULTS_DIR = ROOT / "results"

TABLE = "reviews"
META_TABLE = "load_info"

DATASET = "srvmishra832/multilingual-amazon-reviews-6-languages"
# Commit fijo del dataset: si el autor lo cambia, seguimos analizando exactamente los mismos datos.
DATASET_REVISION = "190acc6408a383fcaed0578c105d688b720cd4f2"
SPLIT_FILES = {
    "train": "data/train-00000-of-00001.parquet",
    "validation": "data/validation-00000-of-00001.parquet",
    "test": "data/test-00000-of-00001.parquet",
}

SEED = 42

# Modelo de sentimiento (1-5 estrellas). Entrenado SOLO en en, nl, de, fr, it, es: no cubre ja ni zh.
SENTIMENT_MODEL = "nlptown/bert-base-multilingual-uncased-sentiment"
SENTIMENT_MODEL_REVISION = "8f6f4e3a8f70be4b65d3a4a8762b6d781cda240d"
MODEL_LANGUAGES = ["de", "en", "es", "fr"]
PREDICTIONS_PATH = RESULTS_DIR / "predictions.csv"
PREDICTIONS_META_PATH = RESULTS_DIR / "predictions_meta.json"

os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
os.environ.setdefault("TRANSFORMERS_NO_ADVISORY_WARNINGS", "1")

# Las consolas antiguas de Windows rompen los acentos.
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def format_int(number):
    """Separador de miles en español, p. ej. 1.200.000."""
    return f"{number:,}".replace(",", ".")
