-- Visão geral: total de linhas, pedidos únicos, faturamento total,
-- ticket médio (por pedido) e taxa de cancelamento.
-- Usado para validar os cards de KPI do dashboard (motor/views.py).

SELECT
    COUNT(*) AS total_linhas,
    COUNT(DISTINCT order_id) AS total_pedidos,
    ROUND(SUM(amount), 2) AS faturamento_total,
    ROUND(
        SUM(amount) / (
            SELECT COUNT(DISTINCT order_id) FROM motor_sale
        ),
        2
    ) AS ticket_medio_aproximado,
    ROUND(
        100.0 * SUM(CASE WHEN status = 'Cancelled' THEN 1 ELSE 0 END) / COUNT(DISTINCT order_id),
        1
    ) AS taxa_cancelamento_aproximada
FROM motor_sale;

-- Nota: o ticket médio "aproximado" aqui divide o faturamento total pelo
-- número de pedidos únicos. O valor exato mostrado no dashboard é calculado
-- somando o amount por pedido e tirando a média dessas somas (ver query 05),
-- o que é ligeiramente diferente quando um pedido tem múltiplos itens.
