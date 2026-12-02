{{ config(tags=['bench_w3'], pre_hook="{{ bench_shout(10) }}") }}
select id from {{ ref('w3_c0_000') }}
