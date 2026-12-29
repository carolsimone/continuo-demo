{{ config(materialized='table', alias='table_k', tags=['daily']) }}
SELECT id FROM analytics.table_d
