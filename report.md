# Informe: ¿refleja el texto de una reseña sus estrellas?

Cada cifra indica entre paréntesis su n y el fichero de `results/` del que sale. Los nombres `NN` remiten a
`queries/NN_*.sql` y a su resultado `results/NN_*.csv`.

## 1. Pregunta

**¿Hasta qué punto el texto de una reseña refleja las estrellas que le pone su autor, y de qué depende esa coherencia?**
Subpreguntas en [question.md](question.md): precisión por idioma, dónde falla, categoría, longitud y textos repetidos.

La coherencia se mide como la coincidencia entre las estrellas reales y las que predice desde el texto un modelo
de sentimiento. Por eso lo que se mide es la coincidencia **modelo↔autor**: un desacuerdo puede deberse al texto o al modelo.

## 2. Datos

- **Origen:** corpus MARC (*Multilingual Amazon Reviews Corpus*; Keung, Lu, Szarvas y Smith, EMNLP 2020).
  Amazon dejó de distribuirlo: la versión original en Hugging Face (`amazon_reviews_multi`) está marcada como *defunct*.
  La identificación con MARC se basa en que coinciden idiomas, columnas, tamaños y formato de identificadores; la copia no lo declara.
- **Copia usada:** `srvmishra832/multilingual-amazon-reviews-6-languages`, commit `190acc6408a383fcaed0578c105d688b720cd4f2`,
  partición `train`. Es una resubida no oficial sin licencia declarada: uso académico, los datos no se suben al repositorio.
- **Tamaño:** 1.200.000 reseñas (`01`), 200.000 por idioma (de, en, es, fr, ja, zh) y exactamente 40.000 por idioma y
  estrella en las 30 combinaciones (`02`). Es una muestra **construida**, no aleatoria.
- **Calidad:** `review_id` única en las 1.200.000 filas; ningún texto NULL ni vacío; 43 títulos NULL (`01`).
  13.101 reseñas tienen un texto idéntico a otra del mismo idioma (`05`).
- **Muestras clasificadas:**
  - Muestra principal: 400 reseñas por idioma y estrella, 12.000 en total (`results/predictions.csv`), elegidas de forma
    determinista (las de menor `hash(review_id)` en cada celda).
  - Textos repetidos: **todas** las reseñas con texto repetido de de/en/es/fr, 7.048 (`results/predictions_repeated.csv`).

## 3. Método

1. `scripts/01_download.py` descarga el commit fijado y crea `data/analysis.duckdb` (tablas `reviews` y `load_info`).
2. Perfilado con SQL (`01`-`08`): tamaño, nulos, reparto de estrellas, categorías por idioma, longitudes, duplicados,
   alfabeto frente a idioma, revisores y productos. Las trampas encontradas están en la skill `amazon-reviews-data` y en `CLAUDE.md`.
3. `scripts/02_classify.py` clasifica con `nlptown/bert-base-multilingual-uncased-sentiment` (commit `8f6f4e3a`), que
   predice de 1 a 5 estrellas. Ese modelo se entrenó en en, nl, de, fr, it y es: **ja y zh quedan fuera de su soporte** y
   se presentan aparte, como control.
   - Los textos se recortan a 256 tokens porque en este portátil sin GPU el modelo procesa unos 10-30 textos/s y los
     textos largos dominan el tiempo. El recorte afecta a entre el 0,05 % y el 0,65 % de la muestra en de/en/es/fr
     (n = 2.000 por idioma) y al 2,65 % en ja (`15`).
   - Duración: 1.212 s la muestra principal y 199 s los textos repetidos (`results/predictions*_meta.json`).
4. Análisis con SQL (`09`-`19`) y cuadres de totales (`20`). Métricas: `pct_exact` (estrellas exactas), `pct_within_1` (error de 1 estrella como
   mucho), `mean_signed_error` (media de predichas − reales; > 0 = el modelo puntúa más alto que el autor) y margen de
   error al 95 % (`pct_exact_ci95`, aproximación normal) donde se comparan grupos.
5. `scripts/reproduce.py` ejecuta las 20 consultas, guarda `results/*.csv` y las huellas, y con `--check` comprueba que salen iguales.

## 4. Resultados

### 4.1 Precisión por idioma (`09`, n = 2.000 por idioma)

| Idioma | Soportado | % exacto | % a ±1 | Error medio con signo |
|---|---|---|---|---|
| de | sí | 58,50 | 93,00 | +0,001 |
| en | sí | 56,05 | 93,10 | −0,085 |
| es | sí | 56,60 | 92,05 | −0,024 |
| fr | sí | 55,90 | 92,50 | −0,038 |
| ja | **no** | 34,20 | 73,10 | −0,080 |
| zh | **no** | 37,95 | 74,15 | −0,616 |

En los cuatro idiomas soportados, el texto y las estrellas coinciden exactamente en algo más de la mitad de los casos
y a ±1 en más del 92 %. Los errores de polaridad, cuando el modelo lee una reseña de 1-2 estrellas como de 4-5 o al
revés, son el 2,20-3,00 % (`18`, n = 2.000 por idioma). Fuera de soporte la precisión cae unos 20 puntos y los errores de
polaridad suben al 15,60 % (ja) y 14,80 % (zh). En zh, además, el modelo puntúa de media 0,616 estrellas por debajo del autor.
**Esa caída mide el modelo, no a los usuarios japoneses o chinos.**

### 4.2 Dónde falla (`11`, de/en/es/fr, n = 1.600 por estrella)

| Estrellas reales | % exacto | % a ±1 | Error medio con signo |
|---|---|---|---|
| 1 | 71,44 | 93,00 | +0,387 |
| 2 | 46,19 | 95,88 | +0,050 |
| 3 | 44,50 | 85,44 | −0,202 |
| 4 | 47,69 | 94,94 | −0,064 |
| 5 | 74,00 | 94,06 | −0,353 |

Los extremos son mucho más coherentes que las puntuaciones intermedias. Las de 3 estrellas son las más ambiguas: solo
el 85,44 % queda a ±1. El modelo tira hacia el centro, ya que sube las de 1 estrella y baja las de 5. Las confusiones
completas 1↔5 son raras: entre 2 y 7 reseñas de 400 por idioma (`10`).

### 4.3 Categoría (`12`, dentro de cada idioma soportado, solo categorías con n ≥ 30)

Entran 24 categorías en de, 22 en en, 21 en es y 19 en fr. Peor y mejor categoría de cada idioma:

| Idioma | Peor categoría | Mejor categoría | ¿Se solapan los márgenes? |
|---|---|---|---|
| de | lawn_and_garden: 45,61 % ± 12,93 (n = 57) | toy: 70,19 % ± 8,79 (n = 104) | no |
| en | grocery: 46,94 % ± 13,97 (n = 49) | pc: 69,09 % ± 12,21 (n = 55) | sí |
| es | sports: 50,42 % ± 8,98 (n = 119) | camera: 66,67 % ± 16,87 (n = 30) | sí |
| fr | furniture: 43,64 % ± 13,11 (n = 55) | book: 67,78 % ± 9,66 (n = 90) | no |

**No hay evidencia sólida de que la categoría importe.** En en y es la peor y la mejor categoría caben dentro del margen
de error. En de y fr no, pero al elegir el máximo y el mínimo entre 19-24 categorías es esperable que alguna diferencia
salga por azar (comparaciones múltiples). Además, la peor y la mejor categoría son distintas en cada idioma.

### 4.4 Longitud (`13`, cuartiles de tokens dentro de cada idioma, n = 500 por cuartil)

| Idioma | Cuartil más corto: % exacto | Cuartil más largo: % exacto |
|---|---|---|
| de | 58,0 ± 4,33 | 59,2 ± 4,31 |
| en | 51,2 ± 4,38 | 59,4 ± 4,30 |
| es | 53,4 ± 4,37 | 58,0 ± 4,33 |
| fr | 54,6 ± 4,36 | 57,6 ± 4,33 |

Las reseñas más cortas son algo menos coherentes **en inglés**, donde los márgenes no se solapan. En español la
diferencia es de 4,6 puntos (58,0 − 53,4), pero los márgenes se solapan, y en alemán y francés no hay diferencia clara. El efecto de la
longitud es pequeño y no se da en todos los idiomas.

### 4.5 Textos repetidos (`16`, `17`, `19`)

Estrella a estrella, en de/en/es/fr juntos (`16`):

| Estrellas | Repetidos: % exacto (n) | Únicos: % exacto (n) |
|---|---|---|
| 1 | 85,84 ± 2,11 (1.052) | 71,28 ± 2,23 (1.588) |
| 2 | 40,88 ± 4,04 (570) | 46,11 ± 2,45 (1.594) |
| 3 | **20,35 ± 2,52** (983) | **44,72 ± 2,44** (1.590) |
| 4 | 47,28 ± 2,07 (2.225) | 47,81 ± 2,47 (1.573) |
| 5 | 71,87 ± 1,87 (2.218) | 73,93 ± 2,16 (1.584) |

Por idioma, con la precisión estandarizada por estrellas, es decir, la media de la precisión de cada estrella (`17`):
de 49,68 % repetidos frente a 58,53 % únicos (n = 1.313 / 1.985); es 53,88 % frente a 56,43 % (n = 2.483 / 1.977);
fr 52,52 % frente a 56,05 % (n = 2.368 / 1.977); en 56,30 % frente a 56,09 % (n = 884 / 1.990).

**Los textos repetidos son menos coherentes en de, es y fr, y la diferencia se concentra en las 3 estrellas**, donde
la coincidencia cae a menos de la mitad. La revisión manual (`19`) muestra por qué: son frases hechas que se usan con
cualquier puntuación. «Bon rapport qualité prix» aparece en el corpus con las 5 puntuaciones posibles, 20 veces con 3
estrellas, y el modelo la lee como un 4. Lo mismo pasa con «Buena relación calidad precio» y «Conforme à la
description» (4 puntuaciones distintas cada una). Ahí el texto no contiene la información de la nota: un mismo texto
con estrellas distintas solo puede coincidir con una de ellas. En 1 estrella ocurre lo contrario: las quejas repetidas
son más claras y aciertan más (85,84 % frente a 71,28 %).

### Respuesta a la pregunta

En los idiomas que el modelo entiende, el texto refleja bien la **dirección** de la nota (más del 92 % a ±1 y un
3,0 % de errores de polaridad como mucho) pero solo a medias la **nota exacta** (55,90-58,50 %). La coherencia depende sobre todo de
la puntuación: es alta en los extremos y baja en las de 3 estrellas. También depende de si el texto es una fórmula
genérica, que es lo que más la reduce en las de 3 estrellas. Con esta muestra no hay evidencia sólida de que dependa
de la categoría, y la longitud solo tiene un efecto pequeño, claro únicamente en inglés.

## 5. Cómo se ha comprobado cada resultado

| Resultado | Comprobación |
|---|---|
| Diseño equilibrado (`02`) | 30 celdas (`20`) × 40.000 = 1.200.000 = total de `01`. |
| Reseñas con texto repetido (`05`) | La suma por idioma de `05` coincide con el total calculado sobre toda la tabla sin agrupar por idioma: 13.101 (`20`). |
| Precisión por idioma (`09`) | Recalculada en pandas uniendo `predictions.csv` con la base, sin SQL: coincide en todos los idiomas. La muestra tiene 400 filas en cada una de las 30 celdas y ningún `row_id` repetido. |
| Coherencia con `18` | Errores de 2 o más estrellas en de: 140 de 2.000 → 93,0 % a ±1, igual que en `09`. |
| Plausibilidad del modelo | La ficha del modelo da 58-67 % exacto y 93-95 % a ±1 en sus idiomas; aquí salen 55,90-58,50 % y 92,05-93,10 %, algo por debajo y no sospechosamente alto. |
| Textos repetidos (`16`) | Repetidos: 7.048 filas en `predictions_repeated.csv` = reseñas repetidas de de/en/es/fr en el corpus. Únicos: 7.929 = 8.000 de la muestra menos 71 repetidos. Todo en `20`. |
| Interpretación de la subpregunta 5 | Revisión manual de los textos más frecuentes con 3 estrellas (`19`). |
| Sesgo por el reparto de estrellas (`17`) | Las reseñas repetidas tienen más estrellas extremas, que son las más fáciles de acertar (`11`): en inglés, el 54,3 % de las repetidas son de 1 o 5 estrellas frente al 40,0 % de las únicas. Sin ajustar, inglés daría 63,91 % frente a 56,08 %, una ventaja aparente de 8 puntos; estandarizando por estrellas queda en 56,30 % frente a 56,09 %, sin diferencia. Por eso `16` compara estrella a estrella y `17` estandariza. |
| Reproducibilidad | `uv run scripts/reproduce.py --check` → REPRODUCIBLE con las 20 consultas, también desde una copia limpia del repositorio (sin `data/` ni entorno previo). |
| MCP en solo lectura | El servidor arrancado con `.mcp.json.example` responde a `SELECT` (40.000 por idioma y estrella) y rechaza `CREATE TABLE` y `DELETE` con «attached in read-only mode». |

## 6. Limitaciones

- **Corpus construido:** estrellas, idiomas y categorías no reflejan Amazon. Las conclusiones valen para este corpus.
  En particular, nada aquí dice qué idioma o categoría está más satisfecho.
- **Se mide modelo↔autor, no texto↔autor.** Una parte del desacuerdo es error del modelo. No se sabe con qué reseñas
  se entrenó: si incluían reseñas de Amazon parecidas, la precisión podría estar inflada.
- **ja y zh** quedan sin respuesta real: el modelo no los soporta y sus cifras solo sirven de control.
- **Muestra de 400 por idioma y estrella:** las categorías quedan con n = 30-261 y márgenes de ±9 a ±17 puntos.
  Los márgenes de error suponen reseñas independientes, pero hay revisores con hasta 16 reseñas y productos con
  hasta 12 (`08`), así que son algo optimistas.
- **Recorte a 256 tokens:** como mucho el 0,65 % de los textos en de/en/es/fr (`15`). Para ellos el modelo solo vio el principio.
- **Textos repetidos:** cada copia cuenta como una reseña. El grupo «repetidos» es el corpus completo y el grupo
  «únicos» es una muestra.
- Solo se usa la partición `train`. No hay fechas, precios ni verificación de compra.

## 7. Errores de la IA detectados y corregidos

1. **Opción inventada en la configuración MCP.** Claude escribió `--read-only` en `.mcp.json.example`. Al ejecutar
   `uvx mcp-server-motherduck@1.1.0 --help` se vio que esa opción no existe: el servidor ya es de solo lectura por
   defecto y solo `--read-write` lo cambia. Se quitó, se explicó en el README y se añadió la regla 13 de `CLAUDE.md`.
2. **Modelo aplicado a idiomas que no soporta.** El modelo venía del seminario como el modelo «por defecto» para
   reseñas en varios idiomas, y el plan inicial era aplicarlo a los 6. Al leer la ficha del modelo se vio que no cubre
   ja ni zh. Desde entonces se presentan aparte (regla 11 y skill `text-classification-check`); la caída de unos 20
   puntos en `09` lo confirma.
3. **Diferencias entre categorías presentadas sin margen de error.** El primer resumen enumeraba la peor y la mejor
   categoría (44-70 %) como si fueran diferencias reales. Al calcular los márgenes (±9 a ±17 puntos) la mayoría resultó
   no concluyente. Se añadió `pct_exact_ci95` a `12` y `13`, y la regla 14 de `CLAUDE.md`.
4. **Subpregunta respondida con grupos diminutos.** La primera consulta sobre textos repetidos (`14`) tenía solo
   10-23 reseñas repetidas por idioma. Se detectó con la regla de n ≥ 30 y se clasificaron todas las repetidas (`--repeated`).
5. **Comprobación que dio un falso fallo.** En la revisión final contra el enunciado, una comprobación de Claude
   (`git cat-file -e origin/main:.mcp.json.example`) informó de que `.mcp.json.example` faltaba en GitHub. Era falso,
   probablemente por cómo Git Bash en Windows interpreta ese argumento. Se detectó al comprobarlo de otras dos formas:
   `git ls-tree origin/main` lo listaba y la descarga directa desde GitHub respondía 200. Se añadió la regla 15 de
   `CLAUDE.md`: un resultado inesperado se confirma por otra vía antes de actuar sobre él.
6. **Tipo de dato.** `sum()` devolvía decimales (`200000.0`) en `05`. Se detectó al leer el CSV y se corrigió con `::BIGINT`.

## 8. Cómo reproducirlo

Ver el [README](README.md): `uv sync`, `uv run scripts/01_download.py` y `uv run scripts/reproduce.py --check`, que debe
terminar en REPRODUCIBLE. Volver a ejecutar el modelo (`scripts/02_classify.py`) es opcional porque las predicciones
están guardadas en `results/`.
