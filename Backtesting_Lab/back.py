import pandas as pd
import numpy as np

def run_portfolio_backtest():
    print("🚀 Loading Local Database for Portfolio Backtest...")
    
    # 1. Load your local CSV (Ensure 1_Data_Engine.py was run before this)
    try:
        # Handling the Multi-Index CSV structure
        df = pd.read_csv('historical_price_database.csv', header=[0, 1], index_col=0, parse_dates=True)
        close_prices = df['Close']
    except Exception as e:
        print(f"❌ Error: {e}. Make sure 'historical_price_database.csv' exists.")
        return

    # 2. Strategy Parameters
    initial_capital = 100000
    current_cash = initial_capital
    portfolio = {} # {Symbol: {'shares': x, 'buy_price': y}}
    max_stocks = 5 # Diversification: Buy top 5 momentum stocks
    capital_per_stock = initial_capital / max_stocks
    
    # Dates to simulate (Monthly rebalancing)
    test_dates = pd.date_range(start='2023-01-01', end='2026-03-01', freq='MS')
    
    print(f"📈 Testing logic on {len(close_prices.columns)} stocks over {len(test_dates)} months...")

    for current_date in test_dates:
        # --- SELL LOGIC ---
        # We sell everything at the end of the month and re-rank (Monthly Rotation)
        if portfolio:
            for symbol in list(portfolio.keys()):
                sell_price = close_prices.loc[:current_date, symbol].iloc[-1]
                if np.isnan(sell_price): continue
                
                received_cash = portfolio[symbol]['shares'] * sell_price
                current_cash += received_cash
                del portfolio[symbol]

        # --- RANKING LOGIC (The Spear) ---
        six_months_ago = current_date - pd.DateOffset(months=6)
        
        try:
            price_now = close_prices.loc[:current_date].iloc[-1]
            price_then = close_prices.loc[:six_months_ago].iloc[-1]
            
            # Momentum = Current Price / 6-Month Ago Price
            momentum = (price_now / price_then)
            
            # Filter: Price > 50-day SMA and Momentum > 20%
            sma_50 = close_prices.loc[:current_date].tail(50).mean()
            eligible = momentum[(price_now > sma_50) & (momentum > 1.2)].dropna()
            
            # Pick Top 5
            top_picks = eligible.nlargest(max_stocks).index.tolist()
            
            # --- BUY LOGIC ---
            if top_picks:
                buy_cash = current_cash / len(top_picks)
                for symbol in top_picks:
                    buy_price = price_now[symbol]
                    shares = buy_cash // buy_price
                    portfolio[symbol] = {'shares': shares, 'buy_price': buy_price}
                    current_cash -= (shares * buy_price)
                    
        except Exception:
            continue

        print(f"📅 {current_date.date()} | Portfolio Value: ₹{current_cash + sum([portfolio[s]['shares']*close_prices.loc[:current_date, s].iloc[-1] for s in portfolio]):,.2f}")

    final_val = current_cash + sum([portfolio[s]['shares']*close_prices.loc[:test_dates[-1], s].iloc[-1] for s in portfolio])
    print("\n" + "="*40)
    print(f"🏁 FINAL PORTFOLIO VALUE: ₹{final_val:,.2f}")
    print(f"📈 TOTAL ROI: {((final_val/initial_capital)-1)*100:.2f}%")
    print("="*40)

if __name__ == "__main__":
    run_portfolio_backtest()