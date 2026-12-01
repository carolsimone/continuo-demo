{{ config(tags=['bench_w4']) }}
-- revision 0
select * from {{ ref('w4_m08') }}
