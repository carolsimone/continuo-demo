{{ config(tags=['bench_w4']) }}
-- revision 7
select * from {{ ref('w4_m43') }}
