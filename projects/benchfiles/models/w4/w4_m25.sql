{{ config(tags=['bench_w4']) }}
-- revision 15
select * from {{ ref('w4_m24') }}
