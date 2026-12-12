{{ config(materialized='table', tags=['probe_external_source']) }}
-- raw.ingest_probe is a table no continuo node builds: the project reads it as written.
SELECT *, ingest_probe_missing_column FROM raw.ingest_probe
