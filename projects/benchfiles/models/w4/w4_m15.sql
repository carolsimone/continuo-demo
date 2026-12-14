{{ config(tags=['bench_w4']) }}
-- revision 10
select * from {{ ref('w4_m14') }}
