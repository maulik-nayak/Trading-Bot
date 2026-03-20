import pandas as pd
from datetime import datetime
import os

def execute_virtual_trades():
    print("🏦 Initiating Virtual Broker (Paper Trading Mode)...")
    
    # 1. Check if we have pending orders
    if not os.path.exists('Final_Orders.csv'):
        print("❌ No orders found. Run Phase 3 Portfolio Builder first.")
        return
        
    try:
        new_orders = pd.read_csv('Final_Orders.csv')
    except Exception as e:
        print(f"❌ Error reading orders: {e}")
        return

    if new_orders.empty:
        print("⚠️ No valid orders to execute this week.")
        return

    # 2. Add the "Virtual Broker" tracking columns
    today_date = datetime.now().strftime('%Y-%m-%d')
    new_orders['Date_Bought'] = today_date
    new_orders['Status'] = 'OPEN'
    
    # 3. Open the Master Ledger (or create it if it's your first time)
    ledger_file = 'Virtual_Ledger.csv'
    
    if os.path.exists(ledger_file):
        ledger = pd.read_csv(ledger_file)
        # Combine old trades with new trades
        updated_ledger = pd.concat([ledger, new_orders], ignore_index=True)
        print("📂 Existing ledger found. Appending new trades...")
    else:
        updated_ledger = new_orders
        print("📝 Creating new Virtual Ledger for the first time...")
        
    # 4. Save the ledger
    updated_ledger.to_csv(ledger_file, index=False)
    
    # Clean up the pending orders so we don't buy them twice accidentally
    os.remove('Final_Orders.csv')
    
    print("\n" + "="*50)
    print(f"✅ Executed {len(new_orders)} virtual trades.")
    print("✅ Orders saved to 'Virtual_Ledger.csv'.")
    print("✅ Pending orders cleared.")
    print("="*50)

if __name__ == "__main__":
    execute_virtual_trades()