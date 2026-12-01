-- Control del método: textos de la muestra más largos que los 256 tokens que ve el modelo (se recortan).
WITH scored AS (
    SELECT r.row_id, r.language, r.stars, r.product_category, r.review_body,
           p.predicted_stars, p.confidence, p.n_tokens,
           r.language IN ('de', 'en', 'es', 'fr') AS model_supports_language
    FROM reviews r
    JOIN read_csv('results/predictions.csv') p USING (row_id)
)
SELECT language, count(*) AS n,
    count(*) FILTER (n_tokens > 256) AS n_truncated,
    round(100.0 * avg((n_tokens > 256)::INT), 2) AS pct_truncated
FROM scored
GROUP BY language
ORDER BY language;
