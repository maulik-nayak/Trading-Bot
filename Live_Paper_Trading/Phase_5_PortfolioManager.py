import pandas as pd
import yfinance as yf
import os

def check_portfolio_performance():
    print("📊 Fetching Live Prices for Virtual Portfolio...\n")
    
    ledger_file = 'Virtual_Ledger.csv'
    if not os.path.exists(ledger_file):
        print("❌ No virtual ledger found. You haven't taken any trades yet!")
        return

    # Load the ledger
    ledger = pd.read_csv(ledger_file)
    
    # Filter only the trades that are currently OPEN
    open_trades = ledger[ledger['Status'] == 'OPEN'].copy()
    
    if open_trades.empty:
        print("⚠️ You have no open trades in your ledger. Time to run the screener!")
        return

    total_invested = 0
    total_current_value = 0
    results = []

    for index, row in open_trades.iterrows():
        symbol = row['Symbol']
        buy_price = row['Price_per_Share']
        shares = row['Shares_to_Buy']
        invested = row['Capital_Deployed']
        
        try:
            # Fetch the live, real-time price from Yahoo Finance
            ticker = yf.Ticker(f"{symbol}.NS")
            # Get the last available closing price (or live price if market is open)
            live_price = float(ticker.history(period="1d")['Close'].iloc[-1])
            
            # The Math: How much money are we making/losing?
            current_value = live_price * shares
            pnl_amount = current_value - invested
            pnl_pct = (pnl_amount / invested) * 100
            
            total_invested += invested
            total_current_value += current_value
            
            results.append({
                'Symbol': symbol,
                'Buy_Price': buy_price,
                'Live_Price': round(live_price, 2),
                'Shares': shares,
                'Invested_₹': invested,
                'Current_Value_₹': round(current_value, 2),
                'P&L_₹': round(pnl_amount, 2),
                'P&L_%': round(pnl_pct, 2)
            })
            
            # Print a quick status line for each stock as it loads
            status_icon = "🟢" if pnl_amount >= 0 else "🔴"
            print(f"{status_icon} Fetched {symbol}: ₹{live_price:.2f} ({pnl_pct:+.2f}%)")
            
        except Exception as e:
            print(f"⚠️ Could not fetch price for {symbol}: {e}")

    if not results:
        return

    # Create a clean DataFrame for the final output
    results_df = pd.DataFrame(results)
    
    # Calculate Total Portfolio Performance
    total_pnl = total_current_value - total_invested
    total_pnl_pct = (total_pnl / total_invested) * 100

    # Display Final Dashboard
    print("\n" + "="*85)
    print("📈 YOUR LIVE VIRTUAL PORTFOLIO DASHBOARD 📈")
    print("="*85)
    print(results_df.to_string(index=False))
    print("-" * 85)
    print(f"Total Capital Invested : ₹{total_invested:,.2f}")
    print(f"Total Current Value    : ₹{total_current_value:,.2f}")
    
    # Format the final total string based on profit/loss
    if total_pnl >= 0:
        print(f"Total Net P&L          : 🟢 +₹{total_pnl:,.2f} (+{total_pnl_pct:.2f}%)")
    else:
        print(f"Total Net P&L          : 🔴 -₹{abs(total_pnl):,.2f} ({total_pnl_pct:.2f}%)")
    print("="*85)

if __name__ == "__main__":
    check_portfolio_performance()