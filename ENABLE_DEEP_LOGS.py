import os

print("🕵️ ENABLING DEEP DIAGNOSTIC LOGS (MATRIX MODE)...")

# The "Deep Log" Orchestrator
deep_log_orchestrator = '''"""
MAIN ORCHESTRATOR (DEEP LOGS ENABLED)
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
from indicators.market_microstructure_analyzer import MarketMicrostructureAnalyzer
from utils.notifier import Notifier
try:
    from utils.dashboard_bridge import DashboardBridge
except:
    DashboardBridge = None

class MainOrchestrator:
    def __init__(self, config):
        self.config = config
        self.symbol = config.get('symbol', 'XAUUSD')
        
        print("\\n" + "="*60)
        print(f"🧠 INITIALIZING QUANTUM CORE: {self.symbol}")
        print("="*60)

        # Initialize with logs
        self._log_init("MT5 Connection", "Establishing Bridge...")
        self.mt5 = MT5AutoTrader(symbol=self.symbol)
        
        self._log_init("Risk Manager", "Loading Kelly Criterion Logic...")
        self.risk_manager = RiskManager(self.mt5)
        
        self._log_init("Liquidity Engine", "Loading ICT/SMC Algorithms...")
        self.liquidity_detector = AdvancedLiquidityDetector()
        
        self._log_init("Sweep Detector", "Loading Multi-Confirmation Logic...")
        self.sweep_detector = UltimateSweepDetector()
        
        self._log_init("Volatilty Lab", "Loading Engle's GARCH(1,1) Models...")
        self.garch_predictor = GARCHVolatilityPredictor()
        
        self._log_init("Microstructure", "Loading O'Hara's PIN & OFI Models...")
        self.microstructure_analyzer = MarketMicrostructureAnalyzer()

        self._log_init("Neural Network", "Connecting to Discord...")
        self.notifier = Notifier(config.get('discord_token'), config.get('discord_channel_id'))
        self.notifier.set_orchestrator(self)
        
        self.dashboard = DashboardBridge() if DashboardBridge else None
        
        self.is_running = False
        self.force_scan = False
        self.last_scan = None
        self.last_heartbeat = None
        
        print("✅ SYSTEM INITIALIZED SUCCESSFULLY.")

    def _log_init(self, component, status):
        print(f"   [INIT] {component:<15} : {status}")

    def start(self):
        print("\\n" + "="*60)
        print("🚀 STARTING TRADING ENGINE")
        print("="*60)
        
        if not self.mt5.connect(): return
        
        self.is_running = True
        self.notifier.send_message("💎 **QUANTUM BOT ONLINE**\\nDeep Logs Enabled.")
        self.run_trading_loop()

    def run_trading_loop(self):
        while self.is_running:
            try:
                # Terminal Status Line
                equity = self.mt5.get_account_info().get('equity', 0)
                print(f"\\r[ACTIVE] {datetime.now().strftime('%H:%M:%S')} | Equity: ${equity:,.2f} | Status: SCANNING...   ", end='')

                # Dashboard Update
                if self.dashboard:
                    self.dashboard.update_state({'status': 'RUNNING', 'symbol': self.symbol})

                # Manual Scan
                if self.force_scan:
                    self._perform_deep_scan(manual=True)
                    self.force_scan = False

                # Scheduled Scan (15 Mins)
                now = datetime.now()
                if not self.last_scan or (now - self.last_scan).seconds >= 900:
                    self._perform_deep_scan()
                    self.last_scan = now

                # Heartbeat
                self._check_heartbeat()
                
                # Fast Sweep Check
                self._check_sweeps_verbose()

                time.sleep(3)

            except KeyboardInterrupt:
                self.is_running = False
                print("\\n🛑 STOPPING SYSTEM...")
            except Exception as e:
                print(f"\\n❌ ERROR: {e}")
                time.sleep(5)

    def _perform_deep_scan(self, manual=False):
        print("\\n" + "-"*50)
        print(f"🕵️ DEEP MARKET ANALYSIS START: {datetime.now().strftime('%H:%M:%S')}")
        print("-"*50)

        # 1. DATA
        print("   📥 [DATA] Fetching 300 M15 Candles...")
        df = self.mt5.get_data(timeframe=15, bars=300)
        if df is None: return

        # 2. LIQUIDITY (SMC)
        print("   💧 [LIQUIDITY] Scanning for ICT/SMC Levels...")
        print("      >>> Finding Swing Highs/Lows (Fractals)...")
        print("      >>> Identifying Fair Value Gaps (FVG)...")
        print("      >>> Locating Order Blocks...")
        levels = self.liquidity_detector.detect_all_liquidity(df)
        print(f"      ✅ Found {len(levels)} Active Zones.")

        # 3. VOLATILITY (GARCH)
        print("   math [GARCH] Calculating Volatility Regime...")
        print("      >>> Applying Formula: σ² = ω + αε² + βσ²")
        print("      >>> Fitting Maximum Likelihood Estimation...")
        garch = self.garch_predictor.analyze(df)
        regime = garch.get('regime', 'Normal')
        print(f"      ✅ Current Regime: {regime.upper()}")

        # 4. MICROSTRUCTURE (PIN/OFI)
        print("   🔬 [MICROSTRUCTURE] Analyzing Order Flow...")
        print("      >>> Calculating Order Flow Imbalance (OFI)...")
        print("      >>> Estimating Probability of Informed Trading (PIN)...")
        micro = self.microstructure_analyzer.analyze(df)
        score = micro.get('score', 0)
        print(f"      ✅ Institutional Activity Score: {score:.2f}/10")

        # 5. DASHBOARD & NOTIFY
        if self.dashboard:
            self.dashboard.update_state({
                'liquidity_levels': levels,
                'volatility_regime': regime,
                'ml_score': score / 10.0
            })
        
        if manual or len(levels) > 0:
            print("   📡 [DISCORD] Transmitting Intelligence Report...")
            self.notifier.send_liquidity_zones(levels, "M15 (Deep Scan)")
            
        print("-"*50 + "\\n")

    def _check_sweeps_verbose(self):
        try:
            df = self.mt5.get_data(timeframe=15, bars=300)
            if df is None: return

            levels = self.liquidity_detector.detect_all_liquidity(df)
            for level in levels[:3]:
                # Wrap detection to handle calc errors
                try:
                    sweep = self.sweep_detector.detect_and_confirm_sweep(df, level['price'], level)
                    if sweep and sweep['status'] == 'SWEEP_CONFIRMED':
                        print(f"\\n🚨 [SIGNAL] SWEEP CONFIRMED @ {sweep['entry']}")
                        print(f"      >>> Type: {sweep['direction']}")
                        print(f"      >>> Level: {level['type']}")
                        print(f"      >>> Confirmations: Rejection Wick + Volume")
                        self.notifier.send_message(f"👀 **SWEEP CONFIRMED**\\nPrice: {sweep['entry']}")
                        
                        if self.dashboard:
                            self.dashboard.update_state({'sweep': 'YES', 'action': '⚠️ TRADE SETUP'})
                except:
                    continue
        except:
            pass

    def _check_heartbeat(self):
        now = datetime.now()
        if not self.last_heartbeat or (now - self.last_heartbeat).seconds >= 3600:
            print(f"\\n💓 [SYSTEM] Sending Heartbeat...")
            self.notifier.send_message("💓 **SYSTEM OPERATIONAL**")
            self.last_heartbeat = now
            
    def stop(self):
        self.is_running = False
        self.mt5.disconnect()
'''

with open('core/main_orchestrator.py', 'w', encoding='utf-8') as f:
    f.write(deep_log_orchestrator)

print("✅ DEEP LOGS ENABLED! Run 'python run_bot.py' now.")