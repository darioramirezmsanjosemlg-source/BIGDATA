---
name: amazon-reviews-data
description: Conocimiento del dataset de reseñas de Amazon en 6 idiomas (tabla reviews): columnas, cifras de referencia, calidad, trampas y limitaciones. Úsala siempre que la pregunta trate de estrellas, idiomas, categorías, productos, revisores o el texto de las reseñas.
---

# Dataset de reseñas de Amazon en 6 idiomas

Una fila = una reseña. Tabla `reviews`, clave `row_id` (también `review_id` es única).
Origen: Hugging Face `srvmishra832/multilingual-amazon-reviews-6-languages`, commit `190acc64`,
partición `train`. Licencia no declarada en la ficha. Es una copia del corpus MARC
(Multilingual Amazon Reviews Corpus), construido a propósito para clasificación.

## Cifras de referencia (comprobadas sobre el dataset completo)
| Dato | Valor | Respaldo |
|---|---|---|
| Reseñas | 1.200.000 | `results/01_profile_overview.csv` |
| `review_id` distintos | 1.200.000 | `01` |
| Productos distintos | 963.043 | `01` |
| Revisores distintos | 1.098.290 | `01` |
| Categorías | 31 | `01` |
| `review_title` NULL | 43 | `01` |
| Reseñas por idioma × estrellas | 40.000 exactas en las 30 celdas | `02` |
| Reseñas con texto repetido | 13.101 (zh: 5.657) | `05` |
| `book` dentro de zh | 63.058 (31,53 % del idioma) | `03` |

Si un cálculo contradice esta tabla, revisa el cálculo antes de seguir.

## Columnas
- `stars`: entero de 1 a 5, sin NULL.
- `language`: de, en, es, fr, ja, zh. Coincide con el alfabeto del texto salvo 13 casos (`07`).
- `product_category`: 31 valores en minúsculas (`home`, `wireless`, `book`, `other`...).
- `review_body`: texto, sin NULL ni vacíos; entre 11 y 3.908 caracteres (`04`).
- `review_title`: 43 NULL (sobre todo en en).
- `product_id`, `reviewer_id`, `review_id`: anonimizados y con el idioma en el prefijo
  (`product_de_0463963`): **no se pueden cruzar entre idiomas**.

## Trampas conocidas
1. **Estrellas equilibradas por diseño.** Cada idioma tiene exactamente 40.000 reseñas de cada
   estrella (`02`). La media de estrellas por idioma es siempre 3,0 y no mide satisfacción real.
   Nunca concluyas «los clientes de X están más satisfechos» a partir de las estrellas.
2. **La composición por categoría cambia mucho entre idiomas** (`03`). `book` es el 31,53 % de zh;
   `furniture` tiene 9 reseñas en ja y 3 en zh; `digital_video_download` solo existe en de, en y ja;
   `personal_care_appliances` no existe en ja. Comparar idiomas sin controlar la categoría mezcla
   dos efectos. Compara categoría por categoría, o solo categorías con n ≥ 30 en todos los idiomas.
3. **Longitud en caracteres no comparable entre idiomas.** Mediana de 37 caracteres en zh frente a
   157 en de (`04`): un ideograma no equivale a una letra. Compara longitudes dentro de cada idioma
   o normaliza (por ejemplo, percentil de longitud dentro del idioma).
4. **Textos repetidos y spam** (`05`, `06`). En zh hay plantillas de spam («很好，以前从不去评价…积分…»,
   198 copias) y en fr/es frases genéricas («Bon rapport qualité prix», 134 copias). Las copias de
   un mismo texto aparecen con estrellas distintas. Cuenta y declara cuántas reseñas repetidas hay
   antes de analizar el texto, y decide si deduplicarlas.
5. **Textos de relleno.** Algunas reseñas zh/ja son solo puntuación para alcanzar la longitud mínima
   (`，，，，`, `！！！！`): 12 textos ja/zh sin ningún ideograma ni kana (`07`).
6. **Reseñas no independientes** (`08`). Hay revisores con varias reseñas (hasta 16 en zh) y
   productos con varias reseñas (hasta 12). Ninguna prueba estadística puede tratar las filas como
   independientes sin comentarlo.

## Limitaciones
- Muestra construida, no aleatoria: no representa la distribución real de Amazon (ni de estrellas,
  ni de idiomas, ni de categorías). Las conclusiones valen **dentro de este corpus**.
- No hay fecha, precio, verificación de compra ni votos de utilidad.
- Solo se analiza la partición `train` (validation y test, 30.000 cada una, no están cargadas).
