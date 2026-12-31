{{ config(materialized='view') }}

SELECT
    analytics.demo_orders_csv.customer,
    COUNT(*)                                 AS order_count,
    SUM(analytics.demo_orders_csv.amount)    AS total_amount,
    MAX(analytics.demo_orders_csv.amount)    AS largest_amount
FROM analytics.demo_orders_csv
GROUP BY analytics.demo_orders_csv.customer
