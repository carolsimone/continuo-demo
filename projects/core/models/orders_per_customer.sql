{{ config(materialized='view') }}

SELECT
    customer,
    COUNT(*)    AS order_count,
    SUM(amount) AS total_amount,
    MAX(amount) AS largest_amount
FROM analytics.demo_orders_csv
GROUP BY customer
