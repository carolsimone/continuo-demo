{{ config(tags=['bench_w4']) }}
-- revision 20
select * from {{ ref('w4_m18') }}
