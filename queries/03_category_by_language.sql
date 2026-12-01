-- Composición por categoría dentro de cada idioma (n y % sobre las reseñas del idioma).
SELECT
    product_category,
    language,
    count(*) AS n,
    round(100.0 * count(*) / sum(count(*)) OVER (PARTITION BY language), 2) AS pct_of_language
FROM reviews
GROUP BY product_category, language
ORDER BY product_category, language;
