# Pregunta de investigación

**¿Hasta qué punto el texto de una reseña refleja las estrellas que le pone su autor, y de qué depende esa coherencia?**

La coherencia se mide comparando las estrellas reales (`stars`) con las que predice a partir del
texto un modelo de sentimiento (`nlptown/bert-base-multilingual-uncased-sentiment`), sobre una
muestra fija y estratificada por idioma y estrellas.

No se pregunta qué idioma o categoría está «más satisfecho»: el dataset tiene exactamente 40.000
reseñas por idioma y estrella, así que el reparto de estrellas está fijado por diseño
(`results/02_stars_by_language.csv`).

## Subpreguntas

1. **Precisión por idioma.** ¿Qué % de reseñas acierta el modelo exactamente y a ±1 estrella, en los
   4 idiomas que el modelo soporta (de, en, es, fr)? ¿Cuánto empeora en ja y zh, que no soporta?
2. **Dónde falla.** ¿En qué estrellas se concentran los errores: en las intermedias (2-4) o en los
   extremos (1 y 5)? ¿El modelo tiende a subir o a bajar la puntuación?
3. **Categoría.** Dentro de cada idioma, ¿cambia la coherencia entre categorías de producto
   (solo categorías con n ≥ 30 en la muestra)?
4. **Longitud.** Dentro de cada idioma, ¿las reseñas cortas son menos coherentes que las largas
   (cuartiles de longitud calculados dentro del idioma)?
5. **Textos repetidos.** ¿Las reseñas cuyo texto aparece varias veces en el corpus (frases genéricas o
   spam) son menos coherentes con sus estrellas que las de texto único?
