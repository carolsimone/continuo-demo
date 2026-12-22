{{ config(tags=['bench_w4']) }}
-- revision 22
select * from {{ ref('w4_m08') }}
