-- Subpregunta 5: coherencia de reseñas con texto repetido frente a texto único, estrella a estrella
-- (de, en, es, fr juntos). Se compara por estrellas porque la precisión depende mucho de ellas.
WITH copies AS (
    SELECT language, review_body, count(*) AS corpus_copies
    FROM reviews
    WHERE language IN ('de', 'en', 'es', 'fr')
    GROUP BY language, review_body
), repeated AS (
    -- Todas las reseñas con texto repetido (clasificadas con: scripts/02_classify.py --repeated)
    SELECT 'repeated' AS text_group, r.row_id, r.language, r.stars, r.review_body, p.predicted_stars
    FROM reviews r JOIN read_csv('results/predictions_repeated.csv') p USING (row_id)
), unique_sample AS (
    -- Reseñas de texto único de la muestra estratificada principal
    SELECT 'unique' AS text_group, r.row_id, r.language, r.stars, r.review_body, p.predicted_stars
    FROM reviews r
    JOIN read_csv('results/predictions.csv') p USING (row_id)
    JOIN copies c USING (language, review_body)
    WHERE c.corpus_copies = 1
), scored AS (
    SELECT * FROM repeated UNION ALL SELECT * FROM unique_sample
)
SELECT text_group, stars,
    count(*) AS n,
    count(DISTINCT review_body) AS n_distinct_texts,
    round(100.0 * avg((predicted_stars = stars)::INT), 2) AS pct_exact,
    round(196.0 * sqrt(avg((predicted_stars = stars)::INT) * (1 - avg((predicted_stars = stars)::INT)) / count(*)), 2) AS pct_exact_ci95,
    round(100.0 * avg((abs(predicted_stars - stars) <= 1)::INT), 2) AS pct_within_1,
    round(avg(predicted_stars - stars), 3) AS mean_signed_error
FROM scored
GROUP BY text_group, stars
ORDER BY text_group, stars;
