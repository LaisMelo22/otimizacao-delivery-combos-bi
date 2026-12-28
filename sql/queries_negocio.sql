-- funil Operacional por Unidade (Gargalo de Preparo vs. Entrega)
SELECT
    l.nome_unidade,
    COUNT(p.id_pedido) AS total_pedidos,
    ROUND(AVG(p.tempo_aceite_min), 1) AS media_aceite_min,
    ROUND(AVG(p.tempo_preparo_min), 1) AS media_preparo_min,
    ROUND(AVG(p.tempo_entrega_min), 1) AS media_entrega_min,
    ROUND(AVG(p.tempo_total_min), 1) AS media_total_min,
    ROUND(AVG(p.sla_estourado) * 100.0, 2) AS pct_sla_estourado,
    ROUND(AVG(p.nota_avaliacao), 2) AS nota_media
FROM fato_pedidos p
JOIN dim_lojas l ON p.id_loja = l.id_loja
GROUP BY l.nome_unidade
ORDER BY pct_sla_estourado DESC;

-- rentabilidade Real de Cupons (Com Cupom vs. Sem Cupom)
SELECT
    CASE WHEN usou_cupom = 1 THEN 'Com Cupom' ELSE 'Sem Cupom' END AS tipo_pedido,
    COUNT(id_pedido) AS total_pedidos,
    ROUND(AVG(valor_bruto), 2) AS ticket_medio_bruto,
    ROUND(AVG(valor_desconto), 2) AS desconto_medio,
    ROUND(AVG(valor_liquido), 2) AS ticket_medio_liquido,
    ROUND(AVG(margem_pedido), 2) AS margem_media_reais,
    ROUND(SUM(margem_pedido) / SUM(valor_liquido) * 100.0, 2) AS margem_pct
FROM fato_pedidos
GROUP BY usou_cupom;

-- impacto do Clima e Horario no SLA
SELECT
    clima,
    CASE
        WHEN CAST(strftime('%H', data_hora_pedido) AS INTEGER) BETWEEN 19 AND 21 THEN 'Pico Jantar (19h-21h)'
        ELSE 'Demais Horarios'
    END AS faixa_horaria,
    COUNT(id_pedido) AS total_pedidos,
    ROUND(AVG(tempo_entrega_min), 1) AS media_entrega_min,
    ROUND(AVG(sla_estourado) * 100.0, 2) AS pct_sla_estourado
FROM fato_pedidos
GROUP BY clima, faixa_horaria
ORDER BY pct_sla_estourado DESC;

-- impacto do Atraso na Recompra em 30 dias (Retencao)
WITH pedidos_ordenados AS (
    SELECT
        id_cliente,
        id_pedido,
        data_hora_pedido,
        sla_estourado,
        LEAD(data_hora_pedido) OVER (PARTITION BY id_cliente ORDER BY data_hora_pedido) AS proximo_pedido
    FROM fato_pedidos)
SELECT
    CASE WHEN sla_estourado = 1 THEN 'SLA Estourado (>45 min)' ELSE 'No Prazo (<=45 min)' END AS status_entrega,
    COUNT(*) AS total_pedidos,
    ROUND(
        AVG(
            CASE
                WHEN proximo_pedido IS NOT NULL
                 AND (julianday(proximo_pedido) - julianday(data_hora_pedido)) <= 30
                THEN 1.0 ELSE 0.0
            END) * 100.0,
        2) AS taxa_recompra_30d_pct
FROM pedidos_ordenados
GROUP BY sla_estourado;