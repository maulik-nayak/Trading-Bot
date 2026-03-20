import pandas as pd
import yfinance as yf
import requests
import io
import os

def fetch_historical_database():
    print("📥 STEP 1: Fetching Nifty 100 Universe from NSE...")
    headers = {'User-Agent': 'Mozilla/5.0'}
    
    try:
        n50 = requests.get('https://archives.nseindia.com/content/indices/ind_nifty50list.csv', headers=headers)
        n_next50 = requests.get('https://archives.nseindia.com/content/indices/ind_niftynext50list.csv', headers=headers)
        
        df_50 = pd.read_csv(io.StringIO(n50.text))
        df_next50 = pd.read_csv(io.StringIO(n_next50.text))
        
        universe = pd.concat([df_50, df_next50])
        symbols = [f"{sym}.NS" for sym in universe['Symbol'].tolist()]
        print(f"✅ Found {len(symbols)} stocks.")
    except Exception as e:
        print(f"❌ NSE Error: {e}. Using fallback top 20 list.")
        symbols = ['RELIANCE.NS', 'TCS.NS', 'HDFCBANK.NS', 'ICICIBANK.NS', 'INFY.NS', 'ITC.NS', 'SBIN.NS', 'BHARTIARTL.NS', 'L&T.NS', 'BAJFINANCE.NS', 'MARUTI.NS', 'SUNPHARMA.NS', 'TITAN.NS', 'TATAMOTORS.NS', 'DRREDDY.NS', 'CANBK.NS', 'COALINDIA.NS', 'HINDALCO.NS', 'ONGC.NS', 'POWERGRID.NS']

    print("\n📥 STEP 2: Downloading 3 Years of Price Data (This takes 1-2 minutes)...")
    # Download all data into one massive dataframe
    data = yf.download(symbols, start="2022-01-01", end="2026-03-01", progress=True)
    
    # Save to local CSV so we never have to download it again
    data.to_csv('historical_price_database.csv')
    print("\n✅ SUCCESS: 'historical_price_database.csv' created.")
    print("➡️ Next Step: Run '2_True_Backtester.py'")

if __name__ == "__main__":
    fetch_historical_database()
