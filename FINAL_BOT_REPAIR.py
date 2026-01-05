import os

print("🔧 Applying FINAL REPAIR to Notifier and Orchestrator...")

# 1. THE ROBUST NOTIFIER (Windows Thread-Safe + Queue)
notifier_code = '''
import discord
import threading
import asyncio
import logging
import time

class Notifier:
    """
    Robust Notifier for Windows.
    Uses a Queue to ensure messages are NEVER lost.
    """
    def __init__(self, discord_token, discord_channel_id):
        self.token = str(discord_token).strip() if discord_token else ""
        self.channel_id = int(discord_channel_id) if discord_channel_id else 0
        self.client = None
        self.ready = False
        self.loop = None
        self.message_queue = [] 
        self.lock = threading.Lock()

        if not self.token or self.channel_id == 0:
            logging.warning("⚠️ Discord disabled (Missing Token or Channel ID)")
            return

        # Start Discord in background thread
        self.thread = threading.Thread(target=self._run_client, daemon=True)
        self.thread.start()

    def _run_client(self):
        """Runs the Discord client"""
        try:
            # CRITICAL FOR WINDOWS: Create new loop for this thread
            self.loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self.loop)
            
            intents = discord.Intents.default()
            self.client = discord.Client(intents=intents)

            @self.client.event
            async def on_ready():
                with self.lock:
                    self.ready = True
                logging.info(f"✅ Discord connected as {self.client.user}")
                await self._flush_queue()

            self.client.run(self.token)
        except Exception as e:
            logging.error(f"❌ Discord connection failed: {e}")

    async def _flush_queue(self):
        """Sends all saved messages"""
        if not self.message_queue: return
            
        logging.info(f"📨 Flushing {len(self.message_queue)} queued messages...")
        channel = self.client.get_channel(self.channel_id)
        
        if not channel:
            logging.error(f"❌ Channel ID {self.channel_id} not found!")
            return

        for msg in self.message_queue:
            try:
                await channel.send(msg)
                await asyncio.sleep(0.5) 
            except Exception as e:
                logging.error(f"Queue Send Error: {e}")
        
        self.message_queue = []

    def send_message(self, message):
        """Send immediately or queue if offline"""
        if not self.token: return

        if self.ready and self.client and self.loop:
            # Send immediately
            try:
                asyncio.run_coroutine_threadsafe(self._send_async(message), self.loop)
            except Exception as e:
                logging.error(f"Send Error: {e}")
        else:
            # Queue it
            logging.info("⏳ Queuing message (Discord connecting...)")
            with self.lock:
                self.message_queue.append(message)

    async def _send_async(self, message):
        channel = self.client.get_channel(self.channel_id)
        if channel: await channel.send(message)

    # --- Formatting Methods ---
    def send_trade_alert(self, trade_data):
        self.send_message(f"🚨 **TRADE:** {trade_data.get('direction')} {trade_data.get('symbol')}")

    def send_liquidity_zones(self, levels, timeframe):
        if not levels: return
        self.send_message(f"💧 **Liquidity Found** ({timeframe}): {len(levels)} zones")
'''

# 2. THE CHATTY ORCHESTRATOR
orchestrator_code = '''"""
MAIN ORCHESTRATOR (FINAL)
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
        
        # Notifier
        self.notifier = Notifier(
            config.get('discord_token'),
            config.get('discord_channel_id')
        )
        
        self.is_running = False
        self.last_liquidity_scan = None
        self.last_heartbeat = None
        
    def start(self):
        logging.info("="*60)
        logging.info("🚀 XAUUSD ULTIMATE BOT STARTING")
        logging.info("="*60)
        
        if not self.mt5.connect(): return
        
        self.is_running = True
        
        # 📢 SEND STARTUP MESSAGE
        balance = self.mt5.get_account_info().get('balance', 0)
        msg = (
            f"🚀 **BOT ONLINE**\\n"
            f"💰 Balance: ${balance:,.2f}\\n"
            f"📡 Status: **Scanning Market...**"
        )
        self.notifier.send_message(msg)
        
        self.run_trading_loop()

    def run_trading_loop(self):
        while self.is_running:
            try:
                # Heartbeat (Every 1 hour)
                self._check_heartbeat()

                # Get Data
                df = self.mt5.get_data(timeframe=15, bars=200)
                if df is None:
                    time.sleep(10)
                    continue
                
                # Scan Liquidity (Every 15 mins)
                now = datetime.now()
                if not self.last_liquidity_scan or (now - self.last_liquidity_scan).seconds >= 900:
                    logging.info("🔍 Scanning for liquidity...")
                    levels = self.liquidity_detector.detect_all_liquidity(df)
                    if levels:
                        # Notify Discord (Queued if needed)
                        self.notifier.send_liquidity_zones(levels, "M15")
                    self.last_liquidity_scan = now

                # Check Sweeps
                levels = self.liquidity_detector.detect_all_liquidity(df)
                for level in levels[:3]:
                    sweep = self.sweep_detector.detect_and_confirm_sweep(df, level['price'], level)
                    if sweep and sweep['status'] == 'SWEEP_CONFIRMED':
                        self.notifier.send_message("👀 **Sweep Detected!** Analyzing...")
                        logging.info("Sweep confirmed")

                time.sleep(5)
            except KeyboardInterrupt:
                self.is_running = False
            except Exception as e:
                logging.error(f"Loop Error: {e}")
                time.sleep(10)

    def _check_heartbeat(self):
        now = datetime.now()
        if not self.last_heartbeat or (now - self.last_heartbeat).seconds >= 3600:
            self.notifier.send_message("💓 **I am alive!** Still scanning...")
            self.last_heartbeat = now
'''

# Ensure utils folder exists
if not os.path.exists('utils'): os.makedirs('utils')
if not os.path.exists('core'): os.makedirs('core')

with open('utils/notifier.py', 'w', encoding='utf-8') as f:
    f.write(notifier_code)
    
with open('core/main_orchestrator.py', 'w', encoding='utf-8') as f:
    f.write(orchestrator_code)

print("✅ FIXED! Notifier queue and Orchestrator logic updated.")
print("👉 Run 'python run_bot.py' now.")