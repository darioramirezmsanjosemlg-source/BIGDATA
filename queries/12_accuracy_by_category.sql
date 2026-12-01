-- Subpregunta 3: precisión por categoría DENTRO de cada idioma soportado. Solo grupos con n >= 30.
WITH scored AS (
    SELECT r.row_id, r.language, r.stars, r.product_category, r.review_body,
           p.predicted_stars, p.confidence, p.n_tokens,
           r.language IN ('de', 'en', 'es', 'fr') AS model_supports_language
    FROM reviews r
    JOIN read_csv('results/predictions.csv') p USING (row_id)
)
SELECT language, product_category,
    count(*) AS n,
    round(100.0 * avg((predicted_stars = stars)::INT), 2) AS pct_exact,
    -- Margen de error al 95 % (aproximación normal): diferencias menores que la suma de márgenes no son concluyentes.
    round(196.0 * sqrt(avg((predicted_stars = stars)::INT) * (1 - avg((predicted_stars = stars)::INT)) / count(*)), 2) AS pct_exact_ci95,
    round(100.0 * avg((abs(predicted_stars - stars) <= 1)::INT), 2) AS pct_within_1,
    round(avg(predicted_stars - stars), 3) AS mean_signed_error
FROM scored
WHERE model_supports_language
GROUP BY language, product_category
HAVING count(*) >= 30
ORDER BY language, product_category;
