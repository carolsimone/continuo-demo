{{ config(materialized='table', tags=['daily']) }}
SELECT id FROM analytics.table_d

