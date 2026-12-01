-- Subpregunta 2: matriz de confusión (estrellas reales x predichas) por idioma, con % sobre cada fila real.
WITH scored AS (
    SELECT r.row_id, r.language, r.stars, r.product_category, r.review_body,
           p.predicted_stars, p.confidence, p.n_tokens,
           r.language IN ('de', 'en', 'es', 'fr') AS model_supports_language
    FROM reviews r
    JOIN read_csv('results/predictions.csv') p USING (row_id)
)
SELECT language, stars, predicted_stars, count(*) AS n,
    round(100.0 * count(*) / sum(count(*)) OVER (PARTITION BY language, stars), 2) AS pct_of_true_stars
FROM scored
GROUP BY language, stars, predicted_stars
ORDER BY language, stars, predicted_stars;
