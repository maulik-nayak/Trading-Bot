import pandas as pd
import yfinance as yf
import time
from datetime import datetime, timedelta

def calculate_momentum(symbols):
    print(f"Starting Momentum Scan for {len(symbols)} fundamentally strong stocks...")
    
    # We need about 1 year of data to get the 52-week high and 200-day/50-day averages
    end_date = datetime.today().strftime('%Y-%m-%d')
    start_date = (datetime.today() - timedelta(days=365)).strftime('%Y-%m-%d')
    
    momentum_data = []

    for i, symbol in enumerate(symbols):
        # Add .NS back for Yahoo Finance
        yf_symbol = f"{symbol}.NS"
        print(f"[{i+1}/{len(symbols)}] Analyzing price action for {symbol}... ", end="")
        
        try:
            # Download historical data
            df = yf.download(yf_symbol, start=start_date, end=end_date, progress=False)
            
            if len(df) < 130: # Need at least 6 months of trading days
                print("Skipped (Not enough history)")
                continue
                
            # Flatten multi-index columns if yfinance returns them
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)
                
            # Calculate Indicators
            current_price = float(df['Close'].iloc[-1])
            sma_50 = float(df['Close'].rolling(window=50).mean().iloc[-1])
            high_52w = float(df['High'].max())
            
            # 6-Month Momentum (approx 126 trading days)
            price_6m_ago = float(df['Close'].iloc[-126])
            momentum_6m_pct = ((current_price - price_6m_ago) / price_6m_ago) * 100
            
            # Distance from 52-Week High
            dist_from_high_pct = ((high_52w - current_price) / high_52w) * 100

            # --- THE MOMENTUM RULES ---
            # 1. Price must be strictly in an uptrend (above 50 SMA)
            # 2. We don't want stocks that have crashed 30%+ from their highs
            
            if current_price > sma_50 and dist_from_high_pct < 20:
                print("✅ UPTREND DETECTED")
                momentum_data.append({
                    'Symbol': symbol,
                    'Current_Price': round(current_price, 2),
                    '6M_Return_%': round(momentum_6m_pct, 2),
                    'Dist_to_52W_High_%': round(dist_from_high_pct, 2),
                    'SMA_50': round(sma_50, 2)
                })
            else:
                print("❌ FAILED (Weak Trend)")
                
            time.sleep(0.3) # Respect API limits
            
        except Exception as e:
            print(f"⚠️ Error processing {symbol}")

    return pd.DataFrame(momentum_data)

if __name__ == "__main__":
    try:
        # 1. Load the survivors from Phase 1
        fund_df = pd.read_csv('fundamental_universe.csv')
        symbols_to_check = fund_df['Symbol'].tolist()
        
        # 2. Run the momentum calculations
        mom_df = calculate_momentum(symbols_to_check)
        
        if not mom_df.empty:
            # 3. Rank them! Highest 6-month return goes to the top
            mom_df = mom_df.sort_values(by='6M_Return_%', ascending=False)
            
            # We only want the Top 10 absolute best stocks
            top_10 = mom_df.head(10)
            
            print("\n" + "="*60)
            print("🏆 PHASE 2 COMPLETE: THE TOP 10 SWING TARGETS 🏆")
            print("="*60)
            print(top_10.to_string(index=False))
            
            # Save the final targets
            top_10.to_csv('top_10_momentum_targets.csv', index=False)
            print("\nSaved final targets to 'top_10_momentum_targets.csv'")
            print("These are the stocks you will trade on Monday morning.")
        else:
            print("No stocks passed the momentum filter. The market might be in a crash regime.")
            
    except FileNotFoundError:
        print("Error: 'fundamental_universe.csv' not found. Please run Phase 1 first.")