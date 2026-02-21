# S&P 500 End-to-End ELT Pipeline

A modern data engineering pipeline that extracts S&P 500 market data and transforms it for financial analysis using Python, DuckDB, and dbt.

## Architecture
- **Extract & Load:** A Python script scrapes Wikipedia for S&P 500 constituents and fetches historical price data via the Yahoo Finance API, loading raw data into a local **DuckDB** database.
- **Transform:** Using **dbt**, the raw "bronze" data is cleaned (staging) and transformed into a "gold" layer featuring daily percentage returns.
- **Visualize:** Interactive analysis is performed via Plotly in Jupyter Notebooks.



## Getting Started
1. **Clone the repo:** `git clone <your-repo-link>`
2. **Install dependencies:** `pip install -r requirements.txt`
3. **Run the pipeline:** - Extract data: `python src/extract.py`
   - Transform data: `cd dbt_sp500 && dbt run`

## Tech Stack
- **Language:** Python 3.11
- **Database:** DuckDB (In-process OLAP)
- **Transformation:** dbt (Data Build Tool)
- **API Handling:** Requests, YFinance