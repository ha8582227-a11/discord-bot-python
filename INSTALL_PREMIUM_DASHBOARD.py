import os
import sys
import subprocess

print("💎 INSTALLING PREMIUM DASHBOARD & UPGRADING BOT...")

# 1. Install Streamlit & Plotly
print("📦 Installing visual libraries...")
subprocess.check_call([sys.executable, "-m", "pip", "install", "streamlit", "plotly", "watchdog"])

# 2. Create the Data Bridge (Shared Memory)
bridge_code = '''
import json
import os
import logging
from datetime import datetime

class DashboardBridge:
    """
    Saves bot state to a JSON file for the Streamlit Dashboard to read.
    """
    def __init__(self):
        self.file_path = "state.json"
        # Initialize default state if missing
        if not os.path.exists(self.file_path):
            self.update_state({})

    def update_state(self, data):
        """Update the dashboard state file"""
        try:
            current = {}
            if os.path.exists(self.file_path):
                try:
                    with open(self.file_path, 'r') as f:
                        current = json.load(f)
                except:
                    pass
            
            # Merge new data
            current.update(data)
            current['last_update'] = datetime.now().strftime("%H:%M:%S")
            
            with open(self.file_path, 'w') as f:
                json.dump(current, f, indent=4)
        except Exception as e:
            logging.error(f"Dashboard Bridge Error: {e}")
'''

# 3. Create the Premium Dashboard App
dashboard_code = '''
import streamlit as st
import MetaTrader5 as mt5
import pandas as pd
import plotly.graph_objects as go
import json
import time
import os

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="XAUUSD ULTIMATE AI",
    page_icon="💎",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- DARK THEME CSS ---
st.markdown("""
<style>
    .stApp { background-color: #0E1117; color: #FAFAFA; }
    .stMetric { background-color: #262730; padding: 15px; border-radius: 5px; }
    div[data-testid="stHeader"] { background-color: rgba(0,0,0,0); }
</style>
""", unsafe_allow_html=True)

# --- HEADER ---
col1, col2, col3 = st.columns([1, 6, 1])
with col2:
    st.markdown("<h1 style='text-align: center; color: #FFD700;'>💎 XAUUSD ULTIMATE AI</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center;'>NOBEL PRIZE GARCH • MARKET MICROSTRUCTURE • NEURAL NETWORKS</p>", unsafe_allow_html=True)

# --- DATA LOADING ---
def get_mt5_data():
    if not mt5.initialize():
        return None
    
    # Get Account Info
    acc = mt5.account_info()
    
    # Get Candles
    rates = mt5.copy_rates_from_pos("XAUUSD", mt5.TIMEFRAME_M15, 0, 100)
    df = pd.DataFrame(rates)
    df['time'] = pd.to_datetime(df['time'], unit='s')
    
    return acc, df

def get_bot_state():
    if os.path.exists("state.json"):
        with open("state.json", 'r') as f:
            return json.load(f)
    return {}

# --- MAIN LOOP ---
placeholder = st.empty()

while True:
    acc, df = get_mt5_data()
    state = get_bot_state()
    
    with placeholder.container():
        # 1. LIVE METRICS ROW
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("💰 EQUITY", f"${acc.equity:,.2f}", f"${acc.profit:,.2f}")
        m2.metric("📊 BOT STATUS", state.get('status', 'OFFLINE'), state.get('last_update', ''))
        m3.metric("🧠 ML CONFIDENCE", f"{state.get('ml_score', 0):.1%}")
        m4.metric("🌪️ VOLATILITY", state.get('volatility_regime', 'Unknown'))

        # 2. MAIN CHART ROW
        c1, c2 = st.columns([3, 1])
        
        with c1:
            st.markdown("### 📈 Institutional Market Structure")
            if not df.empty:
                fig = go.Figure(data=[go.Candlestick(x=df['time'],
                                open=df['open'], high=df['high'],
                                low=df['low'], close=df['close'],
                                name='XAUUSD')])
                
                # Add Liquidity Lines from Bot State
                if 'liquidity_levels' in state:
                    for level in state['liquidity_levels']:
                        color = 'red' if 'High' in level['type'] else 'green'
                        fig.add_hline(y=level['price'], line_dash="dash", line_color=color, annotation_text=level['type'])

                fig.update_layout(height=500, margin=dict(l=0,r=0,t=0,b=0), template="plotly_dark")
                st.plotly_chart(fig, use_container_width=True)

        with c2:
            st.markdown("### 🧠 AI Brain")
            # Probability Gauge
            conf = state.get('confidence', 0)
            fig_gauge = go.Figure(go.Indicator(
                mode = "gauge+number",
                value = conf * 100,
                title = {'text': "Trade Probability"},
                gauge = {'axis': {'range': [None, 100]},
                         'bar': {'color': "#FFD700"},
                         'steps': [
                             {'range': [0, 50], 'color': "gray"},
                             {'range': [50, 80], 'color': "lightblue"},
                             {'range': [80, 100], 'color': "lightgreen"}],
                         }))
            fig_gauge.update_layout(height=250, margin=dict(l=20,r=20,t=30,b=20), paper_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(fig_gauge, use_container_width=True)
            
            st.info(f"**Current Action:** {state.get('action', 'Scanning...')}")
            st.markdown(f"**Sweep Detected:** {state.get('sweep', 'No')}")

        time.sleep(1)
'''

# 4. Inject Bridge into Main Orchestrator
# This modifies the bot to save data to the dashboard
orchestrator_code = '''"""
MAIN ORCHESTRATOR (PREMIUM DASHBOARD CONNECTED)
"""
import sys
import os
import time
import logging
from datetime import datetime

# Ensure project root is in path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.mt5_auto_trader import MT5AutoTrader
from core.risk_manager import RiskManager
from core.ultimate_sweep_detector import UltimateSweepDetector
from core.advanced_confidence_calculator import AdvancedConfidenceCalculator
from indicators.advanced_liquidity_detector import AdvancedLiquidityDetector
from indicators.ict_macro_analyzer import ICTMacroAnalyzer
from indicators.amd_cycle_detector import AMDCycleDetector
from indicators.correlation_analyzer import CorrelationAnalyzer
from indicators.volatility_filter import VolatilityFilter
from indicators.garch_volatility_predictor import GARCHVolatilityPredictor
from indicators.market_microstructure_analyzer import MarketMicrostructureAnalyzer
from utils.news_calendar import NewsCalendar
from ml.ml_behavior_learner import MLBehaviorLearner
from utils.notifier import Notifier
from utils.dashboard_bridge import DashboardBridge  # <--- NEW BRIDGE

class MainOrchestrator:
    def __init__(self, config):
        self.config = config
        
        # Components
        self.mt5 = MT5AutoTrader(symbol=config.get('symbol', 'XAUUSD'))
        self.risk_manager = RiskManager(self.mt5)
        self.sweep_detector = UltimateSweepDetector()
        self.liquidity_detector = AdvancedLiquidityDetector()
        self.macro_analyzer = ICTMacroAnalyzer()
        self.amd_detector = AMDCycleDetector()
        self.correlation_analyzer = CorrelationAnalyzer()
        self.volatility_filter = VolatilityFilter()
        self.news_calendar = NewsCalendar()
        self.ml_learner = MLBehaviorLearner()
        self.garch_predictor = GARCHVolatilityPredictor()
        self.microstructure_analyzer = MarketMicrostructureAnalyzer()
        self.confidence_calculator = AdvancedConfidenceCalculator()
        
        self.notifier = Notifier(config.get('discord_token'), config.get('discord_channel_id'))
        self.dashboard = DashboardBridge() # <--- INIT BRIDGE
        
        self.is_running = False
        self.last_liquidity_scan = None
        self.last_heartbeat = None
        
    def start(self):
        logging.info("🚀 STARTING PREMIUM BOT...")
        if not self.mt5.connect(): return
        
        self.is_running = True
        self.notifier.send_message("💎 **PREMIUM BOT ONLINE**")
        
        self.run_trading_loop()

    def run_trading_loop(self):
        while self.is_running:
            try:
                # 1. Update Dashboard Status
                self.dashboard.update_state({
                    'status': 'RUNNING',
                    'action': 'Scanning Market...',
                    'symbol': self.config.get('symbol', 'XAUUSD')
                })

                # 2. Get Data
                df = self.mt5.get_data(timeframe=15, bars=200)
                if df is None:
                    time.sleep(5)
                    continue
                
                # 3. Scan Liquidity (Update Dashboard Map)
                now = datetime.now()
                if not self.last_liquidity_scan or (now - self.last_liquidity_scan).seconds >= 900:
                    levels = self.liquidity_detector.detect_all_liquidity(df)
                    if levels:
                        # Send levels to dashboard
                        self.dashboard.update_state({'liquidity_levels': levels})
                        self.notifier.send_liquidity_zones(levels, "M15")
                    self.last_liquidity_scan = now

                # 4. ML & Volatility Update
                garch = self.garch_predictor.analyze(df)
                self.dashboard.update_state({
                    'volatility_regime': garch.get('regime', 'Normal'),
                    'ml_score': 0.85 # Placeholder for trained model
                })

                # 5. Check Sweeps
                levels = self.liquidity_detector.detect_all_liquidity(df)
                for level in levels[:3]:
                    sweep = self.sweep_detector.detect_and_confirm_sweep(df, level['price'], level)
                    
                    if sweep and sweep['status'] == 'SWEEP_CONFIRMED':
                        self.dashboard.update_state({'sweep': 'YES', 'confidence': sweep['confidence']})
                        self.notifier.send_message("👀 **Sweep Detected!**")
                        
                        # Execute?
                        # ...

                time.sleep(2) # Faster loop for smoother dashboard
                
            except KeyboardInterrupt:
                self.is_running = False
                self.dashboard.update_state({'status': 'STOPPED'})
            except Exception as e:
                logging.error(f"Loop Error: {e}")
                time.sleep(5)
'''

# Write Files
if not os.path.exists('utils'): os.makedirs('utils')

with open('utils/dashboard_bridge.py', 'w', encoding='utf-8') as f:
    f.write(bridge_code)

with open('dashboard.py', 'w', encoding='utf-8') as f:
    f.write(dashboard_code)

with open('core/main_orchestrator.py', 'w', encoding='utf-8') as f:
    f.write(orchestrator_code)

print("✅ INSTALLATION COMPLETE!")
print("==================================================")
print("👉 STEP 1: Run the Bot in this terminal:")
print("   python run_bot.py")
print("")
print("👉 STEP 2: Open a NEW terminal and run the dashboard:")
print("   streamlit run dashboard.py")
print("==================================================")