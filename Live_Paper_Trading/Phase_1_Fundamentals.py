import pandas as pd
import yfinance as yf
import requests
import io
import time

def get_nifty_100_symbols():
    """Fetches the Nifty 100 list from NSE and formats it for Yahoo Finance."""
    print("Fetching Nifty 100 Universe...")
    headers = {'User-Agent': 'Mozilla/5.0'}
    
    n50_url = 'https://archives.nseindia.com/content/indices/ind_nifty50list.csv'
    n_next50_url = 'https://archives.nseindia.com/content/indices/ind_niftynext50list.csv'
    
    try:
        n50 = requests.get(n50_url, headers=headers, timeout=10)
        n_next50 = requests.get(n_next50_url, headers=headers, timeout=10)
        
        df_50 = pd.read_csv(io.StringIO(n50.text))
        df_next50 = pd.read_csv(io.StringIO(n_next50.text))
        
        combined_df = pd.concat([df_50, df_next50])
        # Yahoo Finance requires '.NS' for Indian NSE stocks (e.g., RELIANCE.NS)
        symbols = [f"{sym}.NS" for sym in combined_df['Symbol'].tolist()]
        return symbols
    except Exception as e:
        print(f"Error fetching NSE list: {e}")
        return []

def fundamental_screener(symbols):
    """Filters stocks based on strict fundamental rules."""
    print(f"\nStarting Fundamental Scan for {len(symbols)} stocks...")
    print("This will take a few minutes as we download financial reports...\n")
    
    passed_stocks = []
    
    for i, symbol in enumerate(symbols):
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            
            # --- EXTRACT FINANCIAL METRICS ---
            # yfinance sometimes returns missing data, so we use .get() with defaults
            market_cap = info.get('marketCap', 0)
            roe = info.get('returnOnEquity', 0)
            debt_to_equity = info.get('debtToEquity', 0) / 100 if info.get('debtToEquity') else 0 # YF returns D/E as 150 for 1.5
            pe_ratio = info.get('trailingPE', 0)
            
            # Print progress so you know it hasn't frozen
            print(f"[{i+1}/{len(symbols)}] Scanning {symbol}... ", end="")
            
            # --- THE STRICT "SHIELD" RULES ---
            # 1. Must be a real company (Market Cap > 0)
            # 2. Return on Equity > 15% (0.15) - It generates good profit on its money.
            # 3. Debt to Equity < 1.0 - It owes less than it owns (Safe in a crash).
            # 4. PE Ratio > 0 - It is actually making earnings, not losing money.
            
            if market_cap > 0 and roe is not None and roe > 0.15 and debt_to_equity < 1.0 and pe_ratio > 0:
                print("✅ PASSED")
                passed_stocks.append({
                    'Symbol': symbol.replace('.NS', ''), # Strip the .NS for Angel One later
                    'Market_Cap_Cr': round(market_cap / 10000000, 2),
                    'ROE_%': round(roe * 100, 2),
                    'Debt_to_Equity': round(debt_to_equity, 2),
                    'PE_Ratio': round(pe_ratio, 2)
                })
            else:
                print("❌ FAILED (Weak Fundamentals)")
                
            # Sleep briefly to avoid getting IP-banned by Yahoo Finance
            time.sleep(0.5)
            
        except Exception as e:
            print(f"⚠️ Error reading {symbol}: skipped.")

    return pd.DataFrame(passed_stocks)

if __name__ == "__main__":
    nifty_100 = get_nifty_100_symbols()
    
    if nifty_100:
        # Run the screener
        quality_df = fundamental_screener(nifty_100)
        
        print("\n" + "="*50)
        print(f"🎯 PHASE 1 COMPLETE: {len(quality_df)} Stocks Survived the Shield.")
        print("="*50)
        
        if not quality_df.empty:
            # Sort by highest ROE
            quality_df = quality_df.sort_values(by='ROE_%', ascending=False)
            print(quality_df.head(10).to_string(index=False))
            
            # Save the "Safe List" for Phase 2
            quality_df.to_csv('fundamental_universe.csv', index=False)
            print("\nSaved surviving stocks to 'fundamental_universe.csv'")