{{ config(tags=['bench_w4']) }}
-- revision 17
select * from {{ ref('w4_m31') }}
