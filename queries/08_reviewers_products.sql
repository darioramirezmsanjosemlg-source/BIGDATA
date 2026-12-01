-- Revisores y productos por idioma: cuántos aparecen más de una vez (las reseñas no son independientes).
WITH by_reviewer AS (
    SELECT language, reviewer_id, count(*) AS c FROM reviews GROUP BY language, reviewer_id
), by_product AS (
    SELECT language, product_id, count(*) AS c FROM reviews GROUP BY language, product_id
)
SELECT
    r.language,
    r.reviewers,
    r.reviewers_with_2plus,
    r.max_reviews_per_reviewer,
    p.products,
    p.products_with_2plus,
    p.max_reviews_per_product
FROM (SELECT language, count(*) AS reviewers, count(*) FILTER (c > 1) AS reviewers_with_2plus,
             max(c) AS max_reviews_per_reviewer FROM by_reviewer GROUP BY language) r
JOIN (SELECT language, count(*) AS products, count(*) FILTER (c > 1) AS products_with_2plus,
             max(c) AS max_reviews_per_product FROM by_product GROUP BY language) p USING (language)
ORDER BY r.language;
