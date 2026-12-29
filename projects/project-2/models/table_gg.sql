{{ config(materialized='table', tags=['daily']) }}
SELECT * FROM table_d WHERE 1 = 1
