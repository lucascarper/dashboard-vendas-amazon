-- Top 8 categorias por faturamento.
-- Corresponde ao gráfico de barras "Top categorias por faturamento".

SELECT
    category,
    ROUND(SUM(amount), 2) AS faturamento,
    SUM(qty) AS unidades_vendidas
FROM motor_sale
GROUP BY category
ORDER BY faturamento DESC
LIMIT 8;
