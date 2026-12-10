{{ config(tags=['bench_w4']) }}
-- revision 9
select * from {{ ref('w4_m01') }}
