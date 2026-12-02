{{ config(tags=['bench_w5']) }}
select 1 as id from (select pg_sleep(180)) as s
