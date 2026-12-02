{{ config(tags=['bench_w4']) }}
-- revision 1
select * from {{ ref('w4_m15') }}
