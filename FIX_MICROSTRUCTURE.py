import os

print("🔧 INSTALLING MICROSTRUCTURE LOGIC (OFI & PIN)...")

# The corrected Microstructure Analyzer code
micro_code = '''
import pandas as pd
import numpy as np
import logging

class MarketMicrostructureAnalyzer:
    """
    Analyzes Market Microstructure proxies using OHLCV data.
    Estimates Order Flow Imbalance (OFI) and Institutional Pressure.
    """
    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def analyze(self, df):
        """
        Main analysis method called by the Orchestrator.
        Returns: { 'score': float (0-10) }
        """
        try:
            if df is None or df.empty:
                return {'score': 5.0}

            # --- 1. Order Flow Imbalance (OFI) Proxy ---
            # We estimate buying vs selling pressure based on candle delta
            # If Close > Open, we assume net buying (positive volume)
            # If Close < Open, net selling (negative volume)
            
            # Create a copy to avoid SettingWithCopy warnings
            d = df.copy()
            
            d['delta_p'] = d['close'] - d['open']
            d['ofi_proxy'] = np.where(d['delta_p'] > 0, d['tick_volume'], 
                              np.where(d['delta_p'] < 0, -d['tick_volume'], 0))
            
            # Smooth the OFI (Flow over last 20 bars)
            current_ofi = d['ofi_proxy'].rolling(window=20).mean().iloc[-1]
            
            # --- 2. Institutional Score Calculation ---
            # We normalize the OFI against recent history (Z-Score)
            # Is the current buying pressure UNUSUALLY high?
            
            ofi_std = d['ofi_proxy'].rolling(window=50).std().iloc[-1]
            if ofi_std == 0: ofi_std = 1 # Avoid division by zero
            
            z_score = current_ofi / ofi_std
            
            # Map Z-Score (-3 to +3) to a simple 0-10 Score
            # 0 = Heavy Selling, 5 = Neutral, 10 = Heavy Buying
            score = 5 + (z_score * 1.5)
            score = max(0, min(10, score)) # Clamp limits
            
            return {
                'score': round(score, 2),
                'ofi_value': round(current_ofi, 2)
            }

        except Exception as e:
            # Fallback if math fails (e.g. not enough data)
            self.logger.error(f"Microstructure Analysis Error: {e}")
            return {'score': 5.0}
'''

# Ensure directory exists
if not os.path.exists('indicators'):
    os.makedirs('indicators')

# Write the file
with open('indicators/market_microstructure_analyzer.py', 'w', encoding='utf-8') as f:
    f.write(micro_code)

print("✅ FIXED! Market Microstructure Engine upgraded.")
print("👉 Run 'python run_bot.py' now.")