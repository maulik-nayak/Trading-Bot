import pandas as pd
import numpy as np
from datetime import datetime
from dateutil.relativedelta import relativedelta

def run_historical_bot(capital=100000):
    print("⚙️ Loading Historical Database...")
    try:
        # Load the massive database we created in Script 1
        df = pd.read_csv('historical_price_database.csv', header=[0, 1], index_col=0, parse_dates=True)
    except FileNotFoundError:
        print("❌ Error: 'historical_price_database.csv' not found. Run '1_Data_Engine.py' first.")
        return

    # Extract just the 'Close' prices for our momentum calculations
    close_prices = df['Close']
    
    current_sim_date = datetime(2023, 1, 1)
    end_sim_date = datetime(2026, 2, 1)
    
    portfolio_cash = capital
    trade_log = []

    print(f"\n🚀 RUNNING BACKTEST (Starting Capital: ₹{capital:,.2f})")
    
    while current_sim_date < end_sim_date:
        six_months_ago = current_sim_date - relativedelta(months=6)
        
        # Get the closest available trading days
        try:
            price_now = close_prices.loc[:current_sim_date].iloc[-1].dropna()
            price_then = close_prices.loc[:six_months_ago].iloc[-1].dropna()
        except IndexError:
            current_sim_date += relativedelta(months=1)
            continue
            
        # --- PHASE 2 SIMULATION (Momentum Spear) ---
        # Find stocks that exist in both periods
        common_stocks = price_now.index.intersection(price_then.index)
        
        if len(common_stocks) == 0:
            current_sim_date += relativedelta(months=1)
            continue
            
        # Calculate 6-month momentum
        momentum = ((price_now[common_stocks] - price_then[common_stocks]) / price_then[common_stocks]) * 100
        
        # Filter: Must be in uptrend (Positive 6M return)
        uptrend = momentum[momentum > 0]
        
        if uptrend.empty:
            print(f"📅 {current_sim_date.strftime('%Y-%m')}: Market Crash Detected. Holding Cash.")
            current_sim_date += relativedelta(months=1)
            continue
            
        # Rank and pick Top 5 stocks
        top_5 = uptrend.nlargest(5).index.tolist()
        
        # --- PHASE 3 & 5 SIMULATION (Hold for 1 Month & Track P&L) ---
        next_month = current_sim_date + relativedelta(months=1)
        try:
            price_next = close_prices.loc[:next_month].iloc[-1]
        except IndexError:
            break
            
        # Calculate exactly how much the Top 5 basket made us
        basket_return = 0
        for stock in top_5:
            if stock in price_next:
                ret = (price_next[stock] - price_now[stock]) / price_now[stock]
                basket_return += ret
                
        avg_return = basket_return / len(top_5)
        
        # Deduct 0.2% for Brokerage/Taxes (Friction)
        net_return = avg_return - 0.002 
        
        portfolio_cash = portfolio_cash * (1 + net_return)
        trade_log.append({'Date': current_sim_date.strftime('%Y-%m'), 'Capital': portfolio_cash})
        
        print(f"📅 {current_sim_date.strftime('%Y-%m')} | Return: {net_return*100:+.2f}% | Capital: ₹{portfolio_cash:,.2f}")
        
        current_sim_date = next_month

    # --- FINAL DASHBOARD ---
    print("\n" + "="*50)
    print("📊 FINAL BACKTEST RESULTS (Jan 2023 - Feb 2026)")
    print("="*50)
    profit = portfolio_cash - capital
    roi = (profit / capital) * 100
    print(f"Initial Capital : ₹{capital:,.2f}")
    print(f"Final Capital   : ₹{portfolio_cash:,.2f}")
    print(f"Net Profit      : ₹{profit:,.2f}")
    print(f"Total ROI       : {roi:.2f}%")
    print("="*50)

if __name__ == "__main__":
    run_historical_bot()
