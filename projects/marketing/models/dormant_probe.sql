{{ config(materialized='table') }}

SELECT
    channel::varchar(40)                                   AS channel,
    COUNT(*)                                               AS campaign_count,
    ROUND(SUM(amount::numeric), 2)::numeric(14,2)          AS spend_eur,
    SUM(amount::numeric)::numeric(14,4)                    AS spend_exact,
    SUM(amount::double precision)                          AS spend_float,
    COUNT(DISTINCT DATE_TRUNC('month', spend_date::timestamp))::integer AS months,
    MIN(campaign)::varchar(40)                             AS label_same,
    MIN(campaign)::varchar(10)                             AS label_shorter,
    SUM(amount::numeric)                                   AS spend_largest
FROM {{ ref('seed_marketing_spend') }}
GROUP BY 1
