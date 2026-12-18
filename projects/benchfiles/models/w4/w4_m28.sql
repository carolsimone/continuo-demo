{{ config(tags=['bench_w4']) }}
-- revision 18
select * from {{ ref('w4_m27') }}
