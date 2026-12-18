{{ config(tags=['bench_w4']) }}
-- revision 14
select * from {{ ref('w4_m09') }}
