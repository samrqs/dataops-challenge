CREATE OR REPLACE VIEW
`{dataset_ref}.vw_planejado_realizado` AS

WITH realizado AS (
    SELECT
        origem,
        formato,
        objetivo,
        data,

        SUM(clicks) AS clicks_realizado,
        SUM(impressions) AS impressions_realizadas,
        SUM(cost) AS custo_realizado

    FROM `{dataset_ref}.vw_media_performance`

    GROUP BY
        origem,
        formato,
        objetivo,
        data
)

SELECT
    COALESCE(p.origem, r.origem) AS origem,
    COALESCE(p.formato, r.formato) AS formato,
    COALESCE(p.objetivo, r.objetivo) AS objetivo,
    COALESCE(p.data, r.data) AS data,

    p.clicks_planejado,
    p.receita_planejado,

    r.clicks_realizado,
    r.impressions_realizadas,
    r.custo_realizado

FROM `{dataset_ref}.vw_planejado_diario` p

FULL OUTER JOIN realizado r
    ON p.origem = r.origem
    AND p.formato = r.formato
    AND p.objetivo = r.objetivo
    AND p.data = r.data