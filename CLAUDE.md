# Proyecto: reseñas de Amazon en 6 idiomas

## Contexto
- Datos: `data/analysis.duckdb`, tabla `reviews` (una fila por reseña, clave `row_id`).
  Tabla `load_info`: dice si la base es el dataset completo o una muestra.
- Columnas: `review_id`, `product_id`, `reviewer_id`, `stars`, `review_body`, `review_title`,
  `language`, `product_category`, `split`.
- Ejecuta Python siempre con `uv run`. No instales paquetes fuera de `pyproject.toml`.

## Reglas de trabajo (síguelas siempre)
<!-- Cada regla con su MOTIVO en los datos o en el método. Mínimo 6, máximo 200 líneas en total.
     Las reglas sobre los datos se completan después del perfilado (día 2). -->
1. Usa DuckDB (SQL) y trae a Python solo resultados, nunca la tabla.
   Motivo: 1.200.000 filas con texto largo no caben con holgura en pandas en un portátil de 8 GB.
2. Abre la base en solo lectura y no modifiques `data/`.
   Motivo: los resultados tienen que poder repetirse desde la descarga.
3. Da cada cifra con su n (sobre cuántas reseñas está calculada).
   Motivo: lo exige el informe y permite detectar grupos demasiado pequeños.
4. Guarda cada consulta final en `queries/NN_nombre.sql` con `ORDER BY` completo, y comprueba con `uv run scripts/reproduce.py`.
   Motivo: sin ORDER BY el orden cambia y la huella no se repite.
5. TODO (dato): …  Motivo: …
6. TODO (dato): …  Motivo: …

## Formato de respuesta
- Primero la respuesta en 2-3 líneas; después las tablas; después las limitaciones.
- Termina siempre con «Qué no sé / qué conviene verificar».
