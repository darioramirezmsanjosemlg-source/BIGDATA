# Informe

<!-- Ninguna cifra que no salga de results/. Cada cifra con su n. -->

## 1. Pregunta

## 2. Datos
- **Origen:** corpus MARC (*Multilingual Amazon Reviews Corpus*; Keung, Lu, Szarvas y Smith, EMNLP 2020).
  Amazon dejó de distribuirlo: la versión original en Hugging Face (`amazon_reviews_multi`) está marcada como *defunct*.
- **Copia usada:** `srvmishra832/multilingual-amazon-reviews-6-languages`, commit `190acc6408a383fcaed0578c105d688b720cd4f2`,
  partición `train`. Es una resubida no oficial y su ficha no declara licencia: uso académico, los datos no se suben al repositorio.
- **Tamaño:** 1.200.000 reseñas, 200.000 por idioma (de, en, es, fr, ja, zh) y 40.000 por idioma y estrella
  (`results/02_stars_by_language.csv`). Es una muestra construida, no aleatoria: las conclusiones valen para este corpus.
<!-- TODO: muestra clasificada (n) y filtros aplicados. -->

## 3. Método
Qué consultas (`queries/NN_*.sql`) y scripts, en qué orden.

## 4. Resultados
Una sección por subpregunta, con tablas y n.

## 5. Cómo se ha comprobado cada resultado
Consulta alternativa, totales cuadrados o revisión manual de una muestra.

## 6. Limitaciones

## 7. Errores de la IA detectados y corregidos
Qué propuso mal, cómo se detectó y qué regla o skill se cambió para que no se repita.

## 8. Cómo reproducirlo
Ver los comandos del [README](README.md).
