---
name: text-classification-check
description: Método para convertir el texto de las reseñas en una columna con un modelo de Hugging Face y medir su error frente a las estrellas reales. Úsala cuando haya que clasificar, puntuar o etiquetar texto libre.
---

# Clasificar texto y medir el error

<!-- TODO (días 4-5): completar con lo aprendido al aplicarlo. Punto de partida: skill classify-text del seminario. -->

## Método
1. Muestra con semilla, filtrando ANTES de muestrear (en DuckDB `USING SAMPLE` se aplica antes del `WHERE`).
2. Clasificar con un modelo pequeño en local; Claude escribe el código pero no clasifica leyendo textos.
3. Medir el error frente a `stars`: % de aciertos exactos y % a ±1 estrella, por idioma.
4. Guardar las predicciones en `results/` para que el análisis se repita sin volver a ejecutar el modelo.

## Al informar
- Es una predicción: di cuántos textos se clasificaron y el error medido.
