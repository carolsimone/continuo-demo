{{ config(materialized='table', alias='table_k_v2', tags=['daily']) }}
SELECT id FROM analytics.table_d

