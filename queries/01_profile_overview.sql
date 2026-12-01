-- Perfil general: tamaño, claves y nulos/vacíos por columna (sobre toda la tabla reviews).
SELECT
    count(*)                                              AS n_reviews,
    count(DISTINCT review_id)                             AS distinct_review_id,
    count(DISTINCT product_id)                            AS distinct_product_id,
    count(DISTINCT reviewer_id)                           AS distinct_reviewer_id,
    count(DISTINCT product_category)                      AS distinct_categories,
    count(*) FILTER (review_body IS NULL)                 AS body_null,
    count(*) FILTER (trim(review_body) = '')              AS body_empty,
    count(*) FILTER (review_title IS NULL)                AS title_null,
    count(*) FILTER (stars IS NULL)                       AS stars_null,
    count(*) FILTER (language IS NULL)                    AS language_null,
    count(*) FILTER (product_category IS NULL)            AS category_null,
    count(*) FILTER (product_id IS NULL OR reviewer_id IS NULL) AS id_null
FROM reviews
ORDER BY n_reviews;
