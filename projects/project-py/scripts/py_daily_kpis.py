"""Daily rollup of core's daily_transactions table.

The declared read (`daily`) stays a plain, unaggregated row selection —
per-transaction timestamp and EUR amount. The aggregation into one row per
day happens here, in pyarrow, rather than in the read's SQL.
"""
import pyarrow as pa
import pyarrow.compute as pc


def run(ctx):
    rows = ctx.read("daily")

    # created_at is a timestamp; its date is the day the row counts in.
    day = pc.cast(rows["created_at"], pa.date32())
    rows = rows.append_column("day", day)

    # One row per day: how many transactions it holds and their EUR total.
    # The EUR amounts come converted from core's daily_transactions.
    grouped = rows.group_by("day").aggregate(
        [("created_at", "count"), ("amount_eur", "sum")]
    )

    # The columns are named as py_daily_kpis' contract declares them.
    return pa.table(
        {
            "day": grouped.column("day"),
            "tx_count": grouped.column("created_at_count"),
            "total_amount": grouped.column("amount_eur_sum"),
        }
    )
