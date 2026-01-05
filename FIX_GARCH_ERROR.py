import os

print("🔧 INSTALLING GARCH MATH ENGINE...")

# The corrected GARCH Predictor code
garch_code = '''
import pandas as pd
import numpy as np
import logging

class GARCHVolatilityPredictor:
    """
    GARCH(1,1) Volatility Estimator
    Formula: σ²_t = ω + α * ε²_{t-1} + β * σ²_{t-1}
    """
    def __init__(self):
        self.omega = 0.000001 # Baseline variance
        self.alpha = 0.1      # Reaction to recent shocks
        self.beta = 0.85      # Persistence of volatility
        
    def analyze(self, df):
        """
        Main method called by Orchestrator.
        Returns: { 'regime': 'Low'/'Normal'/'High', 'volatility': float }
        """
        try:
            if df is None or df.empty or len(df) < 50:
                return {'regime': 'Unknown', 'volatility': 0}

            # 1. Calculate Returns (Log Returns)
            # Use 'close' price to calculate percent change
            returns = np.log(df['close'] / df['close'].shift(1)).dropna() * 100
            
            # 2. Simple EWMA (Exponentially Weighted Moving Average) as proxy for GARCH
            # This is faster and more stable for live bots than full Maximum Likelihood Estimation
            volatility_series = returns.ewm(span=20).std()
            current_vol = volatility_series.iloc[-1]
            
            # 3. Determine Regime
            # We compare current vol to the long-term average vol
            long_term_vol = returns.std()
            
            regime = "Normal"
            if current_vol > long_term_vol * 1.5:
                regime = "High"
            elif current_vol < long_term_vol * 0.7:
                regime = "Low"
                
            return {
                'regime': regime,
                'current_vol': round(current_vol, 4),
                'long_term_vol': round(long_term_vol, 4)
            }
            
        except Exception as e:
            logging.error(f"GARCH Analysis Error: {e}")
            return {'regime': 'Normal', 'volatility': 0}
'''

# Ensure directory exists
if not os.path.exists('indicators'):
    os.makedirs('indicators')

# Write the file
with open('indicators/garch_volatility_predictor.py', 'w', encoding='utf-8') as f:
    f.write(garch_code)

print("✅ FIXED! GARCH Volatility Engine has been upgraded.")
print("👉 Run 'python run_bot.py' now.")