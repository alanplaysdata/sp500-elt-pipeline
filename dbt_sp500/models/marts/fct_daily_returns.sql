{{ config(materialized='table') }}

WITH staged_data AS (
    SELECT * FROM {{ ref('stg_stock_prices') }}
)

SELECT 
    market_date,
    ticker,
    close_price,
    volume,
    -- Calculate the day-over-day percentage return using a SQL Window Function
    (close_price - LAG(close_price) OVER (PARTITION BY ticker ORDER BY market_date)) 
    / LAG(close_price) OVER (PARTITION BY ticker ORDER BY market_date) AS daily_return_pct
FROM staged_data