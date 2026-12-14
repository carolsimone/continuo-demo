{{ config(tags=['bench_w4']) }}
-- revision 11
select * from {{ ref('w4_m09') }}
