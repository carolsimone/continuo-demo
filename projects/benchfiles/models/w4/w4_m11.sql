{{ config(tags=['bench_w4']) }}
-- revision 5
select * from {{ ref('w4_m10') }}
