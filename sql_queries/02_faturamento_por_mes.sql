-- Faturamento por mês (crescimento mês a mês).
-- Corresponde ao gráfico de linha "Faturamento por mês" do dashboard.

SELECT
    strftime('%Y-%m', date) AS mes,
    ROUND(SUM(amount), 2) AS faturamento,
    COUNT(DISTINCT order_id) AS pedidos
FROM motor_sale
GROUP BY mes
ORDER BY mes;
