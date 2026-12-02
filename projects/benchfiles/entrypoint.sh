#!/bin/sh
# Local / manual-test entrypoint only; continuo sets the container command itself.
set -e
: "${TABLE_NAME:?TABLE_NAME must be set}"
exec dbt run --select "${TABLE_NAME}" --profiles-dir /project
