-- Subpregunta 2: precisión según las estrellas reales, en los 4 idiomas que el modelo soporta.
WITH scored AS (
    SELECT r.row_id, r.language, r.stars, r.product_category, r.review_body,
           p.predicted_stars, p.confidence, p.n_tokens,
           r.language IN ('de', 'en', 'es', 'fr') AS model_supports_language
    FROM reviews r
    JOIN read_csv('results/predictions.csv') p USING (row_id)
)
SELECT stars,
    count(*) AS n,
    round(100.0 * avg((predicted_stars = stars)::INT), 2) AS pct_exact,
    round(100.0 * avg((abs(predicted_stars - stars) <= 1)::INT), 2) AS pct_within_1,
    round(avg(predicted_stars - stars), 3) AS mean_signed_error
FROM scored
WHERE model_supports_language
GROUP BY stars
ORDER BY stars;
