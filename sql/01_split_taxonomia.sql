
CREATE OR REPLACE VIEW
`{dataset_ref}.vw_media_performance` AS

SELECT
    PARSE_DATE('%Y-%m-%d', CAST(date AS STRING)) AS data,
    campaign_name,

    SPLIT(campaign_name, '_')[SAFE_OFFSET(0)] AS origem,
    SPLIT(campaign_name, '_')[SAFE_OFFSET(1)] AS formato,
    SPLIT(campaign_name, '_')[SAFE_OFFSET(2)] AS objetivo,
    SPLIT(campaign_name, '_')[SAFE_OFFSET(3)] AS audiencia,
    SPLIT(campaign_name, '_')[SAFE_OFFSET(4)] AS regiao,

    clicks,
    impressions,
    cost

FROM `{dataset_ref}.media_performance`