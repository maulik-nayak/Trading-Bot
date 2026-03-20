import pandas as pd
import numpy as np

def run_transparent_backtest():
    print("🚀 Loading Local Database and Initializing Trade Logger...")
    
    try:
        df = pd.read_csv('historical_price_database.csv', header=[0, 1], index_col=0, parse_dates=True)
        close_prices = df['Close']
    except Exception as e:
        print(f"❌ Error: {e}. Ensure 'historical_price_database.csv' exists.")
        return

    initial_capital = 100000
    current_cash = initial_capital
    portfolio = {} 
    max_stocks = 5 
    
    test_dates = pd.date_range(start='2023-01-01', end='2026-03-01', freq='MS')
    
    print("-" * 80)
    print(f"{'DATE':<12} | {'ACTION':<6} | {'SYMBOL':<12} | {'PRICE':<10} | {'SHARES':<8} | {'VALUE':<12}")
    print("-" * 80)

    for current_date in test_dates:
        # --- 1. SELL LOGIC (End of Month Rebalancing) ---
        if portfolio:
            for symbol in list(portfolio.keys()):
                sell_price = close_prices.loc[:current_date, symbol].iloc[-1]
                if np.isnan(sell_price): continue
                
                shares = portfolio[symbol]['shares']
                sale_value = shares * sell_price
                current_cash += sale_value
                
                print(f"{current_date.date()} | SELL   | {symbol:<12} | ₹{sell_price:<9.2f} | {int(shares):<8} | ₹{sale_value:<11.2f}")
                del portfolio[symbol]

        # --- 2. RANKING LOGIC (The Spear) ---
        six_months_ago = current_date - pd.DateOffset(months=6)
        try:
            price_now = close_prices.loc[:current_date].iloc[-1]
            price_then = close_prices.loc[:six_months_ago].iloc[-1]
            momentum = (price_now / price_then)
            
            sma_50 = close_prices.loc[:current_date].tail(50).mean()
            eligible = momentum[(price_now > sma_50) & (momentum > 1.2)].dropna()
            top_picks = eligible.nlargest(max_stocks).index.tolist()
            
            # --- 3. BUY LOGIC ---
            if top_picks:
                cash_per_stock = current_cash / len(top_picks)
                for symbol in top_picks:
                    buy_price = price_now[symbol]
                    shares = cash_per_stock // buy_price
                    if shares == 0: continue
                    
                    buy_value = shares * buy_price
                    portfolio[symbol] = {'shares': shares, 'buy_price': buy_price}
                    current_cash -= buy_value
                    print(f"{current_date.date()} | BUY    | {symbol:<12} | ₹{buy_price:<9.2f} | {int(shares):<8} | ₹{buy_value:<11.2f}")
                    
        except Exception:
            continue
            
        total_val = current_cash + sum([portfolio[s]['shares'] * close_prices.loc[:current_date, s].iloc[-1] for s in portfolio])
        print(f"{' ' * 60} >> PORTFOLIO: ₹{total_val:,.2f}")
        print("-" * 80)

    final_val = current_cash + sum([portfolio[s]['shares'] * close_prices.loc[:test_dates[-1], s].iloc[-1] for s in portfolio])
    print("\n" + "="*40)
    print(f"🏁 FINAL PORTFOLIO VALUE: ₹{final_val:,.2f}")
    print(f"📈 TOTAL ROI: {((final_val/initial_capital)-1)*100:.2f}%")
    print("="*40)

if __name__ == "__main__":
    run_transparent_backtest()