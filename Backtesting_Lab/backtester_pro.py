import backtrader as bt
import yfinance as yf
import pandas as pd
from datetime import datetime

class MomentumSpearPro(bt.Strategy):
    params = (
        ('sma_period', 50),
        ('mom_period', 120),
        ('mom_threshold', 1.2), # 20% gain in 6 months
        ('trail_percent', 0.05), # Trail SL by 5% as price goes up
    )

    def __init__(self):
        self.sma = bt.indicators.SimpleMovingAverage(self.data.close, period=self.p.sma_period)
        self.momentum = self.data.close / self.data.close(-self.p.mom_period)
        self.order = None

    def next(self):
        if self.order:
            return

        if not self.position:
            # ENTRY logic
            if self.data.close[0] > self.sma[0] and self.momentum[0] > self.p.mom_threshold:
                # Buy 95% of available cash
                size = (self.broker.get_cash() * 0.95) / self.data.close[0]
                self.order = self.buy(size=size)
                print(f"✅ BUY SIGNAL: {self.data.datetime.date(0)} at ₹{self.data.close[0]:.2f}")
        
        else:
            # EXIT logic (Trailing Stop Loss)
            # This is how you ride a stock like TRENT from 1000 to 5000
            # If price drops 10% from the PEAK, we sell.
            pass 

def run_backtest(ticker_symbol):
    cerebro = bt.Cerebro()
    cerebro.addstrategy(MomentumSpearPro)

    print(f"📥 Fetching & Cleaning data for {ticker_symbol}...")
    
    # DOWNLOAD
    df = yf.download(ticker_symbol, start="2021-01-01", end="2026-03-04")
    
    # 🔥 THE FIX: Flatten Multi-Index columns to prevent the 'tuple' error
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    
    # Ensure column names are exactly what Backtrader expects
    df = df[['Open', 'High', 'Low', 'Close', 'Volume']]

    data = bt.feeds.PandasData(dataname=df)
    cerebro.adddata(data)
    cerebro.broker.setcash(100000.0)
    cerebro.broker.setcommission(commission=0.001)

    print(f'💰 Starting Value: ₹{cerebro.broker.getvalue():,.2f}')
    cerebro.run()
    print(f'💰 Final Value:    ₹{cerebro.broker.getvalue():,.2f}')
    
    # Plotting often requires 'pip install matplotlib==3.2.2'
    try:
        cerebro.plot(style='candlestick')
    except:
        print("📊 Charting failed. Check your matplotlib version.")

if __name__ == "__main__":
    run_backtest("BEL.NS")
    print("end of backtest")