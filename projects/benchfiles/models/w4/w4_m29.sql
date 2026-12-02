{{ config(tags=['bench_w4']) }}
-- revision 2
select * from {{ ref('w4_m28') }}
