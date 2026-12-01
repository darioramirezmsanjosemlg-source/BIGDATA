---
name: text-classification-check
description: Método para convertir el texto de las reseñas en estrellas predichas con un modelo de Hugging Face y medir su error frente a las estrellas reales. Úsala cuando haya que clasificar, puntuar o etiquetar texto libre, o analizar results/predictions.csv.
---

# Clasificar texto y medir el error

## Reparto del trabajo
- Claude escribe y ejecuta el código. **No clasifica textos leyéndolos**: no escala, gasta cuota y no se puede repetir.
- El modelo `nlptown/bert-base-multilingual-uncased-sentiment` (commit fijado en `scripts/common.py`) hace
  el trabajo masivo en local, con `scripts/02_classify.py`.
- DuckDB elige la muestra y analiza las predicciones con SQL (`queries/09` a `15`).

## Antes de clasificar: comprueba qué cubre el modelo
- Lee la ficha del modelo. Este se entrenó en **en, nl, de, fr, it, es**: **no cubre ja ni zh**.
  Los resultados de ja/zh se presentan aparte, como control fuera de soporte, nunca mezclados con los demás.
- Si el modelo pudo entrenarse con reseñas parecidas (de Amazon), dilo como limitación: la precisión podría estar inflada.

## Muestra
1. Estratificada y determinista: dentro de cada (idioma, estrellas), las N filas con menor `hash(review_id)`.
   Así se respeta el diseño equilibrado del corpus y salen las mismas filas en cualquier ordenador.
2. No uses `USING SAMPLE ... WHERE`: en DuckDB el muestreo se aplica antes del filtro.
3. Desarrolla con `--per-cell 10`; la muestra del análisis es `--per-cell 400` (12.000 reseñas).
4. Los grupos con n < 30 en la muestra no se interpretan (`HAVING count(*) >= 30`).

## Coste en un portátil sin GPU
- Con este equipo el modelo clasifica unos 5-15 textos/s. El coste lo dominan los textos largos
  (la atención crece con el cuadrado de la longitud), por eso se recortan a 256 tokens (`--max-tokens`).
- Se guarda `n_tokens` (longitud sin recortar) para contar los textos recortados (`queries/15`) y declararlo.
- El script guarda el progreso por idioma en `results/.partial/`: si se corta, se relanza y sigue.

## Medir el error (siempre, con n)
- `pct_exact`: % de reseñas con las estrellas exactas.
- `pct_within_1`: % con error de 1 estrella como mucho.
- `mean_signed_error` = media de (predichas − reales): > 0 el modelo puntúa más alto que el autor.
- Matriz de confusión por idioma (`queries/10`): dice si los errores son de vecindad (3↔4) o de polaridad (1↔5).
- Referencia: la ficha del modelo da 58-67 % exacto y 93-95 % a ±1 en sus idiomas. Si salen cifras muy
  por encima, sospecha (fuga de datos, muestra mal hecha) antes de celebrarlo.

## Al informar
- Es una **predicción**: di el modelo, su commit, cuántos textos se clasificaron y el error medido.
- «Baja coincidencia» no significa «el autor miente»: puede fallar el modelo. La coherencia que se mide es
  modelo↔autor, no texto↔autor.
- Las comparaciones entre idiomas mezclan el texto con la calidad del modelo en cada idioma:
  compara categorías, longitudes o textos repetidos **dentro** de cada idioma.
- Para reproducir el análisis no hace falta volver a ejecutar el modelo: las predicciones están en `results/predictions.csv`.
