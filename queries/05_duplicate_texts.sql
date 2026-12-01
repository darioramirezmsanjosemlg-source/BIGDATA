-- Textos de reseña repetidos (mismo review_body exacto) por idioma.
WITH body_counts AS (
    SELECT language, review_body, count(*) AS copies
    FROM reviews
    GROUP BY language, review_body
)
SELECT
    language,
    sum(copies)::BIGINT AS n_reviews,
    (sum(copies) FILTER (copies > 1))::BIGINT AS reviews_with_repeated_body,
    count(*) FILTER (copies > 1) AS distinct_repeated_bodies,
    max(copies) AS max_copies
FROM body_counts
GROUP BY language
ORDER BY language;
