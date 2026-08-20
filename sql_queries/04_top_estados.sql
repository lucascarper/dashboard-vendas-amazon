-- Top 10 estados (ship-state) por faturamento.
-- Corresponde ao gráfico de barras "Top estados por faturamento".

SELECT
    ship_state,
    ROUND(SUM(amount), 2) AS faturamento,
    COUNT(DISTINCT order_id) AS pedidos
FROM motor_sale
WHERE ship_state IS NOT NULL
GROUP BY ship_state
ORDER BY faturamento DESC
LIMIT 10;
