{{ config(materialized='table', tags=['daily']) }}
SELECT * FROM {{ ref('table_a') }} JOIN {{ ref('table_b') }} USING (id)
