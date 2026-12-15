{{ config(materialized='table') }}

SELECT
    channel,
    COUNT(*) AS campaign_count
FROM {{ ref('seed_marketing_spend') }}
GROUP BY 1
