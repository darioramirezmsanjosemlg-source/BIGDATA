-- Reparto de estrellas por idioma: comprueba si el dataset está equilibrado por diseño.
SELECT language, stars, count(*) AS n
FROM reviews
GROUP BY language, stars
ORDER BY language, stars;
