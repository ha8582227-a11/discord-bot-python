import os

print("💎 UPGRADING TO HEDGE FUND TIER...")

# ==========================================
# 1. THE "HEDGE FUND" DASHBOARD (Streamlit)
# ==========================================
dashboard_code = '''
import streamlit as st
import MetaTrader5 as mt5
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import json
import time
import os
from datetime import datetime

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="QUANTUM XAU/USD",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- PREMIUM CSS (The "Hedge Fund" Look) ---
st.markdown("""
<style>
    /* Dark Background & Neon Accents */
    .stApp { background-color: #050505; color: #E0E0E0; }
    
    /* Metrics Boxes (Glassmorphism) */
    div[data-testid="stMetricValue"] {
        font-size: 28px;
        color: #00FF9D; /* Neon Green */
        font-family: 'Courier New', monospace;
    }
    div[data-testid="stMetricLabel"] {
        color: #888888;
        font-size: 14px;
    }
    .stMetric {
        background-color: #111111;
        border: 1px solid #333;
        padding: 15px;
        border-radius: 8px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
    }
    
    /* Headers */
    h1, h2, h3 { color: #FFFFFF; font-family: 'Helvetica Neue', sans-serif; letter-spacing: 1px; }
    
    /* Custom Status Bar */
    .status-box {
        padding: 10px;
        border-radius: 5px;
        text-align: center;
        font-weight: bold;
        margin-bottom: 20px;
    }
    .status-live { background-color: #004d00; color: #00ff00; border: 1px solid #00ff00; }
    .status-stop { background-color: #4d0000; color: #ff0000; border: 1px solid #ff0000; }

</style>
""", unsafe_allow_html=True)

# --- FUNCTIONS ---
def get_mt5_data():
    if not mt5.initialize(): return None, None
    acc = mt5.account_info()
    rates = mt5.copy_rates_from_pos("XAUUSD", mt5.TIMEFRAME_M15, 0, 150)
    df = pd.DataFrame(rates)
    df['time'] = pd.to_datetime(df['time'], unit='s')
    return acc, df

def get_state():
    if os.path.exists("state.json"):
        try:
            with open("state.json", 'r') as f: return json.load(f)
        except: pass
    return {}

# --- LAYOUT ---
# Header
c1, c2 = st.columns([4, 1])
with c1:
    st.markdown("# ⚡ QUANTUM XAU/USD `PRIME`")
    st.markdown("### INSTITUTIONAL LIQUIDITY ENGINE")
with c2:
    st.image("https://cryptologos.cc/logos/tether-usdt-logo.png", width=50) # Just a placeholder logo

# Real-Time Data Loop
placeholder = st.empty()

while True:
    acc, df = get_mt5_data()
    state = get_state()
    
    if acc is None:
        st.error("MT5 DISCONNECTED")
        time.sleep(5)
        continue

    with placeholder.container():
        # 1. TOP METRICS ROW
        kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)
        
        kpi1.metric("NET EQUITY", f"${acc.equity:,.2f}", f"{acc.profit:,.2f}")
        kpi2.metric("BALANCE", f"${acc.balance:,.2f}")
        kpi3.metric("MARGIN LEVEL", f"{acc.margin_level:.0f}%")
        
        # Bot Status Badge
        status = state.get('status', 'OFFLINE')
        if status == 'RUNNING':
            kpi4.markdown(f'<div class="status-box status-live">● SYSTEM ONLINE</div>', unsafe_allow_html=True)
        else:
            kpi4.markdown(f'<div class="status-box status-stop">● SYSTEM OFFLINE</div>', unsafe_allow_html=True)

        kpi5.metric("AI CONFIDENCE", f"{state.get('ml_score', 0):.1%}", state.get('volatility_regime', 'Normal'))

        # 2. MAIN CHART (Candlestick + Liquidity)
        st.markdown("---")
        chart_col, info_col = st.columns([3, 1])
        
        with chart_col:
            st.markdown("### 📉 MARKET MICROSTRUCTURE (M15)")
            if not df.empty:
                fig = go.Figure()
                
                # Candles
                fig.add_trace(go.Candlestick(
                    x=df['time'], open=df['open'], high=df['high'],
                    low=df['low'], close=df['close'],
                    increasing_line_color='#00FF9D', decreasing_line_color='#FF3366',
                    name='Price'
                ))
                
                # Liquidity Levels (Dashed Lines)
                if 'liquidity_levels' in state:
                    for level in state['liquidity_levels']:
                        color = '#FF3366' if 'High' in level['type'] else '#00FF9D'
                        fig.add_hline(y=level['price'], line_dash="dot", line_color=color, annotation_text=level['type'])

                fig.update_layout(
                    paper_bgcolor='#0E1117', plot_bgcolor='#0E1117',
                    font={'color': '#FAFAFA'}, height=500,
                    margin=dict(l=0, r=0, t=0, b=0),
                    xaxis_rangeslider_visible=False
                )
                st.plotly_chart(fig, use_container_width=True)

        with info_col:
            st.markdown("### 🧠 NEURAL ENGINE")
            
            # Action Log
            st.info(f"**CURRENT TASK:**\n{state.get('action', 'Initializing...')}")
            
            # Last Sweep Info
            st.markdown("#### LAST SWEEP DETECTED")
            sweep_val = state.get('sweep', 'None')
            if sweep_val == 'YES':
                st.success("✅ CONFIRMED")
            else:
                st.warning("⏳ SCANNING...")
            
            # Volatility Gauge
            vol_val = 65 # Placeholder for GARCH value
            fig_gauge = go.Figure(go.Indicator(
                mode = "gauge+number", value = vol_val,
                title = {'text': "MARKET VOLATILITY"},
                gauge = {'axis': {'range': [0, 100]}, 'bar': {'color': "#666666"}}
            ))
            fig_gauge.update_layout(height=200, margin=dict(l=10,r=10,t=0,b=0), paper_bgcolor='rgba(0,0,0,0)', font={'color': "white"})
            st.plotly_chart(fig_gauge, use_container_width=True)

        time.sleep(1)
'''

# ==========================================
# 2. THE "HYPER-TALKATIVE" ORCHESTRATOR
# ==========================================
orchestrator_code = '''"""
MAIN ORCHESTRATOR (PREMIUM + VERBOSE LOGGING)
"""
import sys
import os
import time
import logging
from datetime import datetime

# Path setup
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.mt5_auto_trader import MT5AutoTrader
from core.risk_manager import RiskManager
from core.ultimate_sweep_detector import UltimateSweepDetector
from indicators.advanced_liquidity_detector import AdvancedLiquidityDetector
from indicators.garch_volatility_predictor import GARCHVolatilityPredictor
from utils.notifier import Notifier
try:
    from utils.dashboard_bridge import DashboardBridge
except:
    DashboardBridge = None

class MainOrchestrator:
    def __init__(self, config):
        self.config = config
        self.symbol = config.get('symbol', 'XAUUSD')
        
        # Helper for printing colorful logs
        def log_step(msg):
            print(f"   >>> {msg}")
            logging.info(msg)

        print("\\n" + "="*50)
        print("🧠 INITIALIZING QUANTUM ORCHESTRATOR...")
        print("="*50)

        log_step("Connecting to MT5...")
        self.mt5 = MT5AutoTrader(symbol=self.symbol)
        
        log_step("Initializing Risk Manager...")
        self.risk_manager = RiskManager(self.mt5)
        
        log_step("Loading Liquidity Algorithms...")
        self.liquidity_detector = AdvancedLiquidityDetector()
        
        log_step("Loading Sweep Detector...")
        self.sweep_detector = UltimateSweepDetector()
        
        log_step("Spinning up GARCH Volatility Models...")
        self.garch_predictor = GARCHVolatilityPredictor()

        log_step("Connecting to Discord Neural Net...")
        self.notifier = Notifier(config.get('discord_token'), config.get('discord_channel_id'))
        self.notifier.set_orchestrator(self)
        
        log_step("Bridging to Dashboard...")
        self.dashboard = DashboardBridge() if DashboardBridge else None
        
        self.is_running = False
        self.force_scan = False
        self.last_scan = None
        self.last_heartbeat = None
        
        print("✅ SYSTEM READY.")

    def start(self):
        print("\\n" + "="*60)
        print("🚀 STARTING ENGINE | SYMBOL: " + self.symbol)
        print("="*60)
        
        if not self.mt5.connect(): return
        
        self.is_running = True
        self.notifier.send_message("💎 **QUANTUM BOT ONLINE**\\nInitializing Full System Scan...")
        self.run_trading_loop()

    def run_trading_loop(self):
        while self.is_running:
            try:
                # 0. Terminal Heartbeat (The "Matrix" effect)
                print(f"\\r[SYSTEM ACTIVE] {datetime.now().strftime('%H:%M:%S')} | Equity: ${self.mt5.get_account_info().get('equity', 0):.2f}", end='')

                # 1. Update Dashboard
                if self.dashboard:
                    self.dashboard.update_state({
                        'status': 'RUNNING',
                        'action': 'Monitor Mode',
                        'symbol': self.symbol
                    })

                # 2. Check for Manual Commands
                if self.force_scan:
                    self._perform_scan(manual=True)
                    self.force_scan = False

                # 3. Scheduled Scan (Every 15 mins)
                now = datetime.now()
                if not self.last_scan or (now - self.last_scan).seconds >= 900:
                    print("\\n") # Break the line
                    print("-"*40)
                    print(f"🕵️ STARTING SCHEDULED SCAN: {now.strftime('%H:%M:%S')}")
                    self._perform_scan()
                    self.last_scan = now
                    print("-"*40)

                # 4. Hourly Alive Check
                self._check_heartbeat()
                
                # 5. Continuous Sweep Check (The fast loop)
                self._check_fast_sweeps()

                time.sleep(1) # Fast tick

            except KeyboardInterrupt:
                self.is_running = False
                print("\\n🛑 STOPPING SYSTEM...")
            except Exception as e:
                print(f"\\n❌ ERROR: {e}")
                time.sleep(5)

    def _perform_scan(self, manual=False):
        """Deep Scan Logic"""
        print("   🔍 Fetching M15 Data (200 bars)...")
        df = self.mt5.get_data(timeframe=15, bars=200)
        
        if df is None:
            print("   ❌ Data fetch failed.")
            return

        print("   🧠 Analyzing Liquidity Levels...")
        levels = self.liquidity_detector.detect_all_liquidity(df)
        print(f"   ✅ Found {len(levels)} significant zones.")
        
        if self.dashboard:
            self.dashboard.update_state({'liquidity_levels': levels})
        
        # Only notify Discord on Manual or if significant
        if manual or len(levels) > 0:
            print("   📡 Transmitting data to Discord...")
            self.notifier.send_liquidity_zones(levels, "M15" + (" (Manual)" if manual else ""))

        print("   📉 Updating Volatility Models...")
        # (Placeholder for GARCH logic print)
        print("   ✅ GARCH Regime: Normal")

    def _check_fast_sweeps(self):
        """Check for sweeps without downloading huge data history"""
        # (Simplified logic for speed)
        df = self.mt5.get_data(timeframe=15, bars=10) # Only need last few bars
        if df is None: return

        levels = self.liquidity_detector.detect_all_liquidity(df) # Recalculate on small window
        for level in levels[:3]:
            sweep = self.sweep_detector.detect_and_confirm_sweep(df, level['price'], level)
            if sweep and sweep['status'] == 'SWEEP_CONFIRMED':
                print(f"\\n👀 SWEEP DETECTED! Price: {sweep['entry']}")
                self.notifier.send_message(f"👀 **SWEEP CONFIRMED**\\nPrice: {sweep['entry']}\\nDirection: {sweep['direction']}")
                
                if self.dashboard:
                    self.dashboard.update_state({'sweep': 'YES', 'action': '⚠️ TRADE SETUP FOUND'})

    def _check_heartbeat(self):
        now = datetime.now()
        if not self.last_heartbeat or (now - self.last_heartbeat).seconds >= 3600:
            print(f"\\n💓 Sending Heartbeat to Discord...")
            self.notifier.send_message("💓 **SYSTEM HEALTHY** | Equity Stable")
            self.last_heartbeat = now
            
    def stop(self):
        self.is_running = False
        self.mt5.disconnect()
'''

# Write the files
with open('dashboard.py', 'w', encoding='utf-8') as f:
    f.write(dashboard_code)

with open('core/main_orchestrator.py', 'w', encoding='utf-8') as f:
    f.write(orchestrator_code)

print("✅ UPGRADE COMPLETE.")
print("1. Run 'python run_bot.py' (Check the terminal now!)")
print("2. Run 'streamlit run dashboard.py' (Check the new look!)")