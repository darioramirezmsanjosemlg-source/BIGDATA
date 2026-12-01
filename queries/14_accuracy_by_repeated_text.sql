-- Subpregunta 5: precisión según si el texto de la reseña aparece más de una vez en TODO el corpus (mismo idioma).
WITH scored AS (
    SELECT r.row_id, r.language, r.stars, r.product_category, r.review_body,
           p.predicted_stars, p.confidence, p.n_tokens,
           r.language IN ('de', 'en', 'es', 'fr') AS model_supports_language
    FROM reviews r
    JOIN read_csv('results/predictions.csv') p USING (row_id)
), copies AS (
    SELECT language, review_body, count(*) AS corpus_copies
    FROM reviews
    GROUP BY language, review_body
)
SELECT s.language, s.model_supports_language, c.corpus_copies > 1 AS repeated_text,
    count(*) AS n,
    round(100.0 * avg((predicted_stars = stars)::INT), 2) AS pct_exact,
    round(100.0 * avg((abs(predicted_stars - stars) <= 1)::INT), 2) AS pct_within_1,
    round(avg(predicted_stars - stars), 3) AS mean_signed_error
FROM scored s
JOIN copies c USING (language, review_body)
GROUP BY s.language, s.model_supports_language, repeated_text
ORDER BY s.language, repeated_text;
