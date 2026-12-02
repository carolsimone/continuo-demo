{{ config(tags=['bench_w4']) }}
-- revision 3
select * from {{ ref('w4_m35') }}
