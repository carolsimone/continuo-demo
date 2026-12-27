{{ config(materialized='table', meta={'timeout_minutes': 1}) }}
{#- Fails on purpose: it declares a one-minute task timeout and sleeps for
    twenty minutes, so Kubernetes stops its Job at the Job's deadline, which is
    the timeout plus the 15 minutes a pod may take to start. It has no tag, so
    it is in no schedule and runs only by hand. A release check builds it
    without running the query, so it never waits for the sleep. The sleep is
    cast to text because a table cannot hold the void pg_sleep returns. -#}
SELECT 1 AS id, pg_sleep(1200)::text AS slept
