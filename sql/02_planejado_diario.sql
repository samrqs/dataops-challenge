CREATE OR REPLACE VIEW
`{dataset_ref}.vw_planejado_diario` AS

WITH planejamento AS (
    SELECT
        origem,
        formato,
        objetivo,

        PARSE_DATE('%Y-%m-%d', periodo_inicio) AS periodo_inicio,
        PARSE_DATE('%Y-%m-%d', periodo_fim) AS periodo_fim,

        clicks_planejado,
        receita_planejado

    FROM `{dataset_ref}.planejado`
),

planejamento_com_dias AS (
    SELECT
        *,
        DATE_DIFF(
            periodo_fim,
            periodo_inicio,
            DAY
        ) + 1 AS dias_periodo

    FROM planejamento
)

SELECT
    origem,
    formato,
    objetivo,
    data,

    SAFE_DIVIDE(
        clicks_planejado,
        dias_periodo
    ) AS clicks_planejado,

    SAFE_DIVIDE(
        receita_planejado,
        dias_periodo
    ) AS receita_planejado

FROM planejamento_com_dias

CROSS JOIN UNNEST(
    GENERATE_DATE_ARRAY(
        periodo_inicio,
        periodo_fim
    )
) AS data