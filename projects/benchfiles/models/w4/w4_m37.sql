{{ config(tags=['bench_w4']) }}
-- revision 23
select * from {{ ref('w4_m36') }}
