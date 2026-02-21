# 1. Standard Library Imports
import logging
from io import StringIO

# 2. Third-Party Imports
import duckdb
import pandas as pd
import requests
import yfinance as yf

# Set up logging to track the pipeline's progress
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def get_sp500_tickers() -> list:
    """Scrapes the current S&P 500 constituents from Wikipedia."""
    logging.info("Scraping S&P 500 tickers from Wikipedia...")
    url = 'https://en.wikipedia.org/wiki/List_of_S%26P_500_companies'
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; ARM Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    
    response = requests.get(url, headers=headers)
    html_data = StringIO(response.text)
    sp500_df = pd.read_html(html_data)[0]
    
    tickers = sp500_df['Symbol'].tolist()
    clean_tickers = [ticker.replace('.', '-') for ticker in tickers]
    
    logging.info(f"Successfully extracted {len(clean_tickers)} tickers.")
    return clean_tickers

def fetch_market_data(tickers: list) -> pd.DataFrame:
    """Fetches the past 7 days of daily market data for provided tickers."""
    logging.info("Fetching market data from Yahoo Finance...")
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Macintosh; ARM Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    })
    
    # Download data politely to avoid rate limits
    raw_data = yf.download(
        tickers=tickers,
        period="7d",
        interval="1d",
        group_by='ticker',
        session=session,
        threads=False
    )
    
    # Flatten the DataFrame for the database
    logging.info("Flattening data for database ingestion...")
    flat_data = raw_data.stack(level=0).rename_axis(['Date', 'Ticker']).reset_index()
    
    return flat_data.dropna()

def load_to_duckdb(df: pd.DataFrame, db_path: str = 'db/sp500_market_data.db'):
    """Loads a pandas DataFrame into a DuckDB database."""
    logging.info(f"Connecting to DuckDB at {db_path}...")
    conn = duckdb.connect(db_path)
    
    logging.info("Loading data into the bronze_stock_prices table...")
    conn.execute("CREATE OR REPLACE TABLE bronze_stock_prices AS SELECT * FROM df")
    
    # Verify the load
    count = conn.execute("SELECT COUNT(DISTINCT Ticker) FROM bronze_stock_prices").fetchone()[0]
    logging.info(f"Load complete. {count} unique tickers now in the database.")
    conn.close()

def main():
    """The main orchestration function that runs the pipeline."""
    logging.info("--- Starting S&P 500 ELT Pipeline ---")
    
    # 1. Extract List
    tickers = get_sp500_tickers()
    
    # 2. Extract Data
    market_data = fetch_market_data(tickers)
    
    # 3. Load Data
    load_to_duckdb(market_data)
    
    logging.info("--- Pipeline Execution Complete ---")

# This ensures the script only runs if executed directly from the terminal
if __name__ == "__main__":
    main()