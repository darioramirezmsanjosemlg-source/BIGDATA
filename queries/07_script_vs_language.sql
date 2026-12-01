-- ¿Coincide el alfabeto del texto con la etiqueta language? ja/zh sin ideogramas ni kana, y el resto con ellos.
SELECT
    language,
    count(*) AS n,
    count(*) FILTER (regexp_matches(review_body, '[\p{Han}\p{Hiragana}\p{Katakana}]')) AS with_cjk,
    count(*) FILTER (NOT regexp_matches(review_body, '[\p{Han}\p{Hiragana}\p{Katakana}]')) AS without_cjk
FROM reviews
GROUP BY language
ORDER BY language;
