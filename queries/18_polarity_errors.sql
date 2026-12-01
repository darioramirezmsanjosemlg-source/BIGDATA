-- Subpregunta 2: errores de polaridad (el modelo lee lo contrario: 1-2 estrellas como 4-5 o al revés), por idioma.
WITH scored AS (
    SELECT r.language, r.stars, p.predicted_stars
    FROM reviews r
    JOIN read_csv('results/predictions.csv') p USING (row_id)
)
SELECT language,
    count(*) AS n,
    count(*) FILTER (abs(predicted_stars - stars) >= 2) AS n_error_2plus,
    count(*) FILTER ((stars <= 2 AND predicted_stars >= 4) OR (stars >= 4 AND predicted_stars <= 2)) AS n_polarity_flip,
    round(100.0 * avg(((stars <= 2 AND predicted_stars >= 4) OR (stars >= 4 AND predicted_stars <= 2))::INT), 2) AS pct_polarity_flip
FROM scored
GROUP BY language
ORDER BY language;
