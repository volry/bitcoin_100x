import yfinance as yf
import pandas as pd
import os

def get_bitcoin_data(period="max", interval="1d"):
    """
    Fetches BTC-USD data from yfinance.
    """
    ticker = "BTC-USD"
    data = yf.download(ticker, period=period, interval=interval, progress=False)
    
    # yfinance returns a MultiIndex columns if not flattened in some versions, 
    # but usually for single ticker it's fine. 
    # Ensure standard columns for backtesting.py: Open, High, Low, Close, Volume
    
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.droplevel(1)
        
    # backtesting.py expects 'Close', 'High', 'Low', 'Open', 'Volume'
    # yfinance provides these.
    
    # Drop rows with missing values
    data.dropna(inplace=True)
    
    return data
