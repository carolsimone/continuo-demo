{{ config(tags=['bench_w2']) }}
select id from {{ ref('w2_c0_081') }}
