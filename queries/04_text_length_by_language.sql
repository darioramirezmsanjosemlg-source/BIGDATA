-- Longitud de review_body en CARACTERES por idioma (no comparable entre idiomas con y sin ideogramas).
SELECT
    language,
    count(*) AS n,
    min(length(review_body)) AS min_chars,
    round(quantile_cont(length(review_body), 0.25), 1) AS p25_chars,
    round(quantile_cont(length(review_body), 0.50), 1) AS median_chars,
    round(quantile_cont(length(review_body), 0.75), 1) AS p75_chars,
    max(length(review_body)) AS max_chars,
    count(*) FILTER (length(review_body) < 20) AS under_20_chars
FROM reviews
GROUP BY language
ORDER BY language;
