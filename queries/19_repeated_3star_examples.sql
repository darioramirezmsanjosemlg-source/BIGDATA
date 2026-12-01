-- Revisión manual de la subpregunta 5: textos repetidos más frecuentes con 3 estrellas,
-- su predicción más habitual y con cuántas puntuaciones distintas aparece cada texto en el corpus.
WITH stars_per_text AS (
    SELECT language, review_body, count(DISTINCT stars) AS distinct_stars_in_corpus
    FROM reviews
    GROUP BY language, review_body
)
SELECT r.language, r.review_body, count(*) AS n_with_3_stars,
       mode(p.predicted_stars ORDER BY p.predicted_stars) AS most_common_prediction,
       s.distinct_stars_in_corpus
FROM reviews r
JOIN read_csv('results/predictions_repeated.csv') p USING (row_id)
JOIN stars_per_text s USING (language, review_body)
WHERE r.stars = 3
GROUP BY r.language, r.review_body, s.distinct_stars_in_corpus
ORDER BY n_with_3_stars DESC, r.language, r.review_body
LIMIT 10;
