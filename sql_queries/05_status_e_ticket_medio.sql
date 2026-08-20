-- (a) Distribuição de pedidos por status.
-- Corresponde ao gráfico de rosca "Status dos pedidos".
SELECT
    status,
    COUNT(*) AS quantidade
FROM motor_sale
GROUP BY status
ORDER BY quantidade DESC;

-- (b) Ticket médio exato: soma o amount por pedido (um pedido pode ter
-- vários itens/SKUs) e depois tira a média dessas somas. É o mesmo cálculo
-- feito em motor/views.py com Sum + Avg encadeados no Django ORM.
SELECT
    ROUND(AVG(total_pedido), 2) AS ticket_medio
FROM (
    SELECT order_id, SUM(amount) AS total_pedido
    FROM motor_sale
    GROUP BY order_id
) pedidos;
