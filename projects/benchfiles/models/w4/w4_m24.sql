{{ config(tags=['bench_w4']) }}
-- revision 4
select * from {{ ref('w4_m23') }}
