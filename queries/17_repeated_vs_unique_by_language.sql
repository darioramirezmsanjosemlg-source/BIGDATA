-- Subpregunta 5 por idioma. pct_exact_raw depende del reparto de estrellas de cada grupo;
-- pct_exact_star_standardized (media de la precisión de cada estrella) lo neutraliza y es la cifra comparable.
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
), per_star AS (
    SELECT language, text_group, stars, count(*) AS n,
           avg((predicted_stars = stars)::INT) AS acc
    FROM scored
    GROUP BY language, text_group, stars
)
SELECT language, text_group,
    sum(n)::BIGINT AS n,
    min(n) AS min_n_per_star,
    round(100.0 * sum(acc * n) / sum(n), 2) AS pct_exact_raw,
    round(100.0 * avg(acc), 2) AS pct_exact_star_standardized,
    round(100.0 * sum(n) FILTER (stars IN (1, 5)) / sum(n), 2) AS pct_extreme_stars
FROM per_star
GROUP BY language, text_group
ORDER BY language, text_group;
