{{ config(tags=['bench_w4']) }}
-- revision 12
select * from {{ ref('w4_m26') }}
