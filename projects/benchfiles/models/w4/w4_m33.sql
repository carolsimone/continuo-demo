{{ config(tags=['bench_w4']) }}
-- revision 19
select * from {{ ref('w4_m32') }}
