-- Los 15 textos más repetidos: para revisar a mano si son spam o frases genéricas.
SELECT language, review_body, count(*) AS copies, count(DISTINCT stars) AS distinct_stars,
       count(DISTINCT reviewer_id) AS distinct_reviewers
FROM reviews
GROUP BY language, review_body
HAVING count(*) > 1
ORDER BY copies DESC, language, review_body
LIMIT 15;
