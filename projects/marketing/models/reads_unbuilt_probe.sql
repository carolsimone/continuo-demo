{{ config(materialized='table') }}

SELECT
    channel,
    campaign_count
FROM {{ ref('unbuilt_probe') }}
WHERE campaign_count > 1
