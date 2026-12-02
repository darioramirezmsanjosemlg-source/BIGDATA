# Proyecto: reseñas de Amazon en 6 idiomas

## Contexto
- Datos: `data/analysis.duckdb`, tabla `reviews` (una fila por reseña, clave `row_id`).
  Tabla `load_info`: dice si la base es el dataset completo o una muestra.
- Columnas: `review_id`, `product_id`, `reviewer_id`, `stars`, `review_body`, `review_title`,
  `language`, `product_category`, `split`.
- Ejecuta Python siempre con `uv run`. No instales paquetes fuera de `pyproject.toml`.

## Reglas de trabajo (síguelas siempre)
1. Usa DuckDB (SQL) y trae a Python solo resultados, nunca la tabla.
   Motivo: 1.200.000 filas con texto largo no caben con holgura en pandas en un portátil de 8 GB.
2. Abre la base en solo lectura y no modifiques `data/`.
   Motivo: los resultados tienen que poder repetirse desde la descarga.
3. Da cada cifra con su n (sobre cuántas reseñas está calculada).
   Motivo: lo exige el informe y permite detectar grupos demasiado pequeños.
4. Guarda cada consulta final en `queries/NN_nombre.sql` con `ORDER BY` completo, y comprueba con `uv run scripts/reproduce.py`.
   Motivo: sin ORDER BY el orden cambia y la huella no se repite.
5. No uses la media o el reparto de estrellas para comparar idiomas ni para hablar de satisfacción.
   Motivo: el dataset tiene exactamente 40.000 reseñas por idioma y estrella (`results/02_stars_by_language.csv`);
   la media es 3,0 en todos los idiomas por construcción.
6. Al comparar idiomas, controla la categoría y usa solo categorías con n ≥ 30 en cada idioma comparado.
   Motivo: `book` es el 31,53 % de zh y `furniture` tiene 3 reseñas en zh (`results/03_category_by_language.csv`).
7. No compares longitudes de texto en caracteres entre idiomas; compáralas dentro de cada idioma.
   Motivo: la mediana es 37 caracteres en zh y 157 en de (`results/04_text_length_by_language.csv`).
8. Antes de analizar el texto, di cuántas reseñas tienen texto repetido y cómo las tratas.
   Motivo: hay 13.101 reseñas con texto repetido, incluido spam de plantilla en zh (`results/05_duplicate_texts.csv`).
9. No cruces `product_id` ni `reviewer_id` entre idiomas, y no trates las reseñas como independientes.
   Motivo: los identificadores llevan el idioma en el prefijo, y hay revisores con hasta 16 reseñas (`results/08_reviewers_products.csv`).
10. Escribe las conclusiones como «en este corpus», nunca como «en Amazon».
    Motivo: es una muestra construida (corpus MARC), no aleatoria. Detalles en la skill `amazon-reviews-data`.
11. Presenta los resultados del modelo de sentimiento de ja y zh aparte, como control, nunca junto a de/en/es/fr.
    Motivo: `nlptown/bert-base-multilingual-uncased-sentiment` solo se entrenó en en, nl, de, fr, it, es (ficha del modelo).
12. No clasifiques textos leyéndolos tú: usa `scripts/02_classify.py` y analiza `results/predictions.csv` con SQL.
    Motivo: no escala, gasta cuota y no se puede repetir. Método en la skill `text-classification-check`.
13. Antes de escribir una opción de línea de comandos en un script o configuración, compruébala con `--help` en la versión fijada.
    Motivo: se escribió `--read-only` para `mcp-server-motherduck@1.1.0` y no existe (informe, sección 7).
14. Al comparar porcentajes entre grupos, da el margen de error al 95 % y no concluyas si los márgenes se solapan.
    Motivo: entre categorías los márgenes llegan a ±17 puntos (`results/12_accuracy_by_category.csv`).
15. Si una comprobación da un resultado inesperado (un fichero que falta, una cifra que no cuadra), confírmalo por otra vía antes de actuar.
    Motivo: una comprobación con Git Bash dio por ausente `.mcp.json.example` y estaba en GitHub (informe, sección 7).

## Formato de respuesta
- Primero la respuesta en 2-3 líneas; después las tablas; después las limitaciones.
- Termina siempre con «Qué no sé / qué conviene verificar».
