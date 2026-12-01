-- Cuadres del informe (sección 5): totales que comprueban que las consultas encajan entre sí.
WITH copies AS (
    SELECT language, review_body, count(*) AS corpus_copies
    FROM reviews
    GROUP BY language, review_body
), sample AS (
    SELECT r.language, r.review_body
    FROM reviews r JOIN read_csv('results/predictions.csv') p USING (row_id)
)
SELECT 'cells_language_x_stars' AS check_name, count(*)::BIGINT AS value
    FROM (SELECT DISTINCT language, stars FROM reviews)
UNION ALL SELECT 'reviews_total', count(*) FROM reviews
UNION ALL SELECT 'reviews_with_repeated_body_all_languages', sum(corpus_copies)::BIGINT FROM copies WHERE corpus_copies > 1
UNION ALL SELECT 'reviews_with_repeated_body_de_en_es_fr', sum(corpus_copies)::BIGINT FROM copies
    WHERE corpus_copies > 1 AND language IN ('de', 'en', 'es', 'fr')
UNION ALL SELECT 'predictions_repeated_rows', count(*) FROM read_csv('results/predictions_repeated.csv')
UNION ALL SELECT 'sample_de_en_es_fr', count(*) FROM sample WHERE language IN ('de', 'en', 'es', 'fr')
UNION ALL SELECT 'sample_de_en_es_fr_repeated_body', count(*) FROM sample s JOIN copies c USING (language, review_body)
    WHERE s.language IN ('de', 'en', 'es', 'fr') AND c.corpus_copies > 1
UNION ALL SELECT 'sample_de_en_es_fr_unique_body', count(*) FROM sample s JOIN copies c USING (language, review_body)
    WHERE s.language IN ('de', 'en', 'es', 'fr') AND c.corpus_copies = 1
ORDER BY check_name;
