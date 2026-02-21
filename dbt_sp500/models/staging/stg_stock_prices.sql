{{ config(materialized='table') }}

WITH raw_data AS (
    SELECT * FROM bronze_stock_prices
)

SELECT
    "Date"::DATE AS market_date,
    Ticker AS ticker,
    Open AS open_price,
    High AS high_price,
    Low AS low_price,
    Close AS close_price,
    Volume AS volume
FROM raw_data
WHERE "Date" IS NOT NULL