-- Subpregunta 4: precisión por cuartil de longitud (tokens del modelo), cuartiles calculados DENTRO de cada idioma.
WITH scored AS (
    SELECT r.row_id, r.language, r.stars, r.product_category, r.review_body,
           p.predicted_stars, p.confidence, p.n_tokens,
           r.language IN ('de', 'en', 'es', 'fr') AS model_supports_language
    FROM reviews r
    JOIN read_csv('results/predictions.csv') p USING (row_id)
), quartiled AS (
    SELECT *, ntile(4) OVER (PARTITION BY language ORDER BY n_tokens, row_id) AS length_quartile
    FROM scored
)
SELECT language, model_supports_language, length_quartile,
    min(n_tokens) AS min_tokens, max(n_tokens) AS max_tokens,
    count(*) AS n,
    round(100.0 * avg((predicted_stars = stars)::INT), 2) AS pct_exact,
    -- Margen de error al 95 % (aproximación normal): diferencias menores que la suma de márgenes no son concluyentes.
    round(196.0 * sqrt(avg((predicted_stars = stars)::INT) * (1 - avg((predicted_stars = stars)::INT)) / count(*)), 2) AS pct_exact_ci95,
    round(100.0 * avg((abs(predicted_stars - stars) <= 1)::INT), 2) AS pct_within_1,
    round(avg(predicted_stars - stars), 3) AS mean_signed_error
FROM quartiled
GROUP BY language, model_supports_language, length_quartile
ORDER BY language, length_quartile;
