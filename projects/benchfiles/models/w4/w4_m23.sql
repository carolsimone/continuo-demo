{{ config(tags=['bench_w4']) }}
-- revision 21
select * from {{ ref('w4_m22') }}
