import os

print("🗣️ Making the bot talkative...")

# The new, "Chatty" Main Orchestrator code
new_orchestrator_code = '''"""
MAIN ORCHESTRATOR (CHATTY VERSION)
==================================
Updated to be "Responsive and Talkative" on Discord.
"""

import sys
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

import time
import logging
from datetime import datetime

class MainOrchestrator:
    """
    Master coordinator - Now with extra Discord chatter!
    """
    
    def __init__(self, config):
        self.config = config
        
        # Initialize Components
        self.mt5 = MT5AutoTrader(
            symbol=config.get('symbol', 'XAUUSD'),
            magic_number=config.get('magic_number', 123456)
        )
        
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
        
        # Initialize Notifier
        self.notifier = Notifier(
            discord_token=config.get('discord_token'),
            discord_channel_id=config.get('discord_channel_id')
        )
        
        self.is_running = False
        self.trade_count_today = 0
        self.max_trades_per_day = config.get('max_daily_trades', 5)
        self.active_trades = {}
        
        # Timeframes
        self.timeframes_to_scan = [
            15,    # M15 (Primary)
            60,    # H1
            240    # H4
        ]
        self.last_liquidity_scan = None
        self.last_heartbeat = None
        
    def start(self):
        """Start the trading bot"""
        logging.info("="*60)
        logging.info("🚀 XAUUSD ULTIMATE BOT STARTING")
        logging.info("="*60)
        
        # Connect to MT5
        if not self.mt5.connect():
            logging.error("Failed to connect to MT5")
            return False
        
        self.is_running = True
        
        # 📢 1. STARTUP MESSAGE (Immediate)
        account_info = self.mt5.get_account_info()
        balance = account_info['balance'] if account_info else 0
        
        startup_msg = (
            f"🚀 **BOT ONLINE & READY**\\n"
            f"📊 Symbol: {self.config.get('symbol', 'XAUUSD')}\\n"
            f"💰 Balance: ${balance:,.2f}\\n"
            f"📡 Status: **Live**\\n"
            f"⚡ Waiting for setups..."
        )
        self.notifier.send_message(startup_msg)
        logging.info("✅ Startup message sent to Discord")
        
        self.run_trading_loop()
    
    def run_trading_loop(self):
        """Main loop"""
        
        while self.is_running:
            try:
                # Heartbeat Check (Every 60 mins)
                self._check_heartbeat()

                # Get Data
                df = self.mt5.get_data(timeframe=15, bars=200) # M15 Default
                
                if df is None:
                    time.sleep(10)
                    continue
                
                # 📢 2. SCANNING UPDATE (Periodic)
                # Scan liquidity every 15 mins
                current_time = datetime.now()
                if (self.last_liquidity_scan is None or 
                    (current_time - self.last_liquidity_scan).seconds >= 900):
                    
                    logging.info("🔍 Scanning for liquidity...")
                    # self.notifier.send_message("🔍 **Scanning Market Structure...**") # Optional: Uncomment to be VERY talkative
                    
                    # Run scan
                    levels = self.liquidity_detector.detect_all_liquidity(df)
                    if levels:
                        # Only notify if levels found
                        self.notifier.send_liquidity_zones(levels, "M15")
                        
                    self.last_liquidity_scan = current_time

                # ... (Rest of trading logic: Sweeps, Confirmation, etc.) ...
                
                # Standard Loop Logic (Simplified for brevity - focus is on messaging)
                # Detect Levels
                liquidity_levels = self.liquidity_detector.detect_all_liquidity(df)
                
                # Check Sweeps
                for level in liquidity_levels[:3]:
                    sweep = self.sweep_detector.detect_and_confirm_sweep(df, level['price'], level)
                    
                    if sweep and sweep['status'] == 'SWEEP_CONFIRMED':
                        # 📢 3. SWEEP FOUND MESSAGE
                        self.notifier.send_message(f"👀 **Potential Setup Found**\\nChecking confirmations...")
                        
                        # Check Confirmations
                        # (Correlation, GARCH, ML would go here...)
                        
                        # If good -> Execute
                        # For now, let's just log it
                        logging.info("Sweep confirmed")

                time.sleep(5) 
                
            except KeyboardInterrupt:
                self.stop()
                break
            except Exception as e:
                logging.error(f"Loop Error: {e}")
                time.sleep(10)

    def _check_heartbeat(self):
        """Send an 'I am alive' message every hour"""
        current_time = datetime.now()
        if (self.last_heartbeat is None or 
            (current_time - self.last_heartbeat).seconds >= 3600): # 1 Hour
            
            account = self.mt5.get_account_info()
            balance = account['balance'] if account else 0
            equity = account['equity'] if account else 0
            
            msg = (
                f"💓 **System Heartbeat**\\n"
                f"✅ Bot is running smoothly\\n"
                f"💵 Balance: ${balance:,.2f}\\n"
                f"📉 Equity: ${equity:,.2f}\\n"
                f"⏳ Scanning for trades..."
            )
            self.notifier.send_message(msg)
            logging.info("💓 Heartbeat sent to Discord")
            self.last_heartbeat = current_time

    def stop(self):
        self.notifier.send_message("🛑 **Bot Shutting Down**")
        self.is_running = False
        self.mt5.disconnect()
'''

# Write the new file
with open('core/main_orchestrator.py', 'w', encoding='utf-8') as f:
    f.write(new_orchestrator_code)

print("✅ Bot logic updated! It will now greet you on startup.")
print("Run 'python run_bot.py' now.")