import pandas as pd
import math

def build_portfolio(capital):
    print(f"Building Portfolio for Total Capital: ₹{capital:,.2f}")
    
    try:
        # Load the Top 10 from Phase 2
        df = pd.read_csv('top_10_momentum_targets.csv')
    except FileNotFoundError:
        print("❌ Error: 'top_10_momentum_targets.csv' not found. Run Phase 2 first.")
        return

    if df.empty:
        print("No stocks available to build portfolio. The market is too risky right now.")
        return

    # 1. Equal Weight Allocation
    num_stocks = len(df)
    capital_per_stock = capital / num_stocks
    print(f"Allocating exactly ₹{capital_per_stock:,.2f} per stock...\n")
    
    orders = []
    total_allocated = 0

    for index, row in df.iterrows():
        symbol = row['Symbol']
        price = row['Current_Price']
        
        # 2. Position Sizing Math
        # We use math.floor to ensure we only buy whole shares and don't over-leverage
        shares_to_buy = math.floor(capital_per_stock / price)
        
        # Skip if the stock price is higher than our allocated capital
        if shares_to_buy == 0:
            print(f"⚠️ Skipping {symbol}: Price (₹{price}) is higher than allocation (₹{capital_per_stock})")
            continue
            
        # Amount of money actually used for this stock
        amount_used = shares_to_buy * price
        total_allocated += amount_used
        
        orders.append({
            'Symbol': symbol,
            'Price_per_Share': price,
            'Shares_to_Buy': shares_to_buy,
            'Capital_Deployed': round(amount_used, 2)
        })

    orders_df = pd.DataFrame(orders)
    
    # --- FINAL OUTPUT ---
    print("="*60)
    print("🎯 PHASE 3 COMPLETE: YOUR EXECUTION PLAN 🎯")
    print("="*60)
    print(orders_df.to_string(index=False))
    
    cash_remaining = capital - total_allocated
    print("-" * 60)
    print(f"Total Capital Deployed : ₹{total_allocated:,.2f}")
    print(f"Idle Cash Remaining    : ₹{cash_remaining:,.2f}")
    print("-" * 60)
    
    # Save the final orders
    orders_df.to_csv('Final_Orders.csv', index=False)
    print("\n✅ Saved to 'Final_Orders.csv'.")

if __name__ == "__main__":
    # --- SET YOUR CAPITAL HERE ---
    # Example: 1 Lakh Rupees (₹1,00,000)
    ACCOUNT_CAPITAL = 10000  
    
    build_portfolio(ACCOUNT_CAPITAL)