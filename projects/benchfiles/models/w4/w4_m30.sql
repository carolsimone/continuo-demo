{{ config(tags=['bench_w4']) }}
-- revision 13
select * from {{ ref('w4_m29') }}
