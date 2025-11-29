from backtesting import Strategy
import pandas as pd
import numpy as np

class BitcoinStrategy(Strategy):
    ath_drop_pct = 0.50          # Buy when price is 50% below ATH
    stop_loss_pct = 0.01         # 1% stop loss
    reentry_drop_pct = 0.01      # Re-enter if price drops another 1% after stop
    risk_per_trade_pct = 0.01    # 1% of equity per trade

    def init(self):
        # Calculate Rolling Max (ATH)
        def get_ath(close_array):
            return pd.Series(close_array).cummax().values

        self.ath = self.I(get_ath, self.data.Close)
        
        # State variables
        self.last_stop_price = None
        self.was_in_position = False
        self.current_sl = None

    def next(self):
        # 1. Detect if we were just stopped out
        if self.was_in_position and not self.position:
            # Position closed. Assume it was our Stop Loss.
            # (Since we don't have Take Profit, any exit is an SL in this logic, 
            # unless we manually closed, which we don't).
            self.last_stop_price = self.current_sl
        
        # 2. Update state for next bar
        self.was_in_position = bool(self.position)
        
        # 3. Core Logic
        price = self.data.Close[-1]
        ath = self.ath[-1]
        
        if not self.position:
            buy_signal = False
            
            # Condition A: Price is < ATH * (1 - drop%)
            if price < ath * (1 - self.ath_drop_pct):
                buy_signal = True
            
            # Condition B: Re-entry logic
            # If we were stopped out, and price dropped another X% below that stop price
            if self.last_stop_price is not None:
                if price < self.last_stop_price * (1 - self.reentry_drop_pct):
                    buy_signal = True
            
            if buy_signal:
                # Calculate Stop Loss Price
                sl_price = price * (1 - self.stop_loss_pct)
                
                # Execute Buy
                # size is fraction of equity
                self.buy(size=self.risk_per_trade_pct, sl=sl_price)
                
                # Record SL for tracking
                self.current_sl = sl_price
                
                # Reset last_stop_price because we are re-entering
                self.last_stop_price = None
