{{ config(tags=['bench_w4']) }}
-- revision 16
select * from {{ ref('w4_m06') }}
