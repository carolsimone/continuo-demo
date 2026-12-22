{{ config(tags=['bench_w4']) }}
-- revision 24
select * from {{ ref('w4_m24') }}
