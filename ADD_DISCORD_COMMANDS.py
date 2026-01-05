import os

print("🎮 Installing Discord Command Center...")

# 1. UPGRADE NOTIFIER (To Listen)
notifier_code = '''
import discord
import threading
import asyncio
import logging
import time

class Notifier:
    """
    Interactive Notifier. Listens for commands like !status, !balance
    """
    def __init__(self, discord_token, discord_channel_id):
        self.token = str(discord_token).strip() if discord_token else ""
        self.channel_id = int(discord_channel_id) if discord_channel_id else 0
        self.client = None
        self.ready = False
        self.loop = None
        self.message_queue = [] 
        self.lock = threading.Lock()
        self.orchestrator = None # Reference to the brain

        if not self.token or self.channel_id == 0:
            logging.warning("⚠️ Discord disabled (Missing Token or Channel ID)")
            return

        self.thread = threading.Thread(target=self._run_client, daemon=True)
        self.thread.start()

    def set_orchestrator(self, orchestrator_instance):
        """Link the Notifier to the Orchestrator so it can ask questions"""
        self.orchestrator = orchestrator_instance

    def _run_client(self):
        try:
            self.loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self.loop)
            
            intents = discord.Intents.default()
            intents.message_content = True # REQUIRED for commands
            self.client = discord.Client(intents=intents)

            @self.client.event
            async def on_ready():
                with self.lock: self.ready = True
                logging.info(f"✅ Discord Listening as {self.client.user}")
                await self._flush_queue()

            @self.client.event
            async def on_message(message):
                # Ignore self
                if message.author == self.client.user: return
                
                # Check for commands
                if message.content.startswith('!'):
                    await self._handle_command(message)

            self.client.run(self.token)
        except Exception as e:
            logging.error(f"❌ Discord connection failed: {e}")

    async def _handle_command(self, message):
        """Process commands"""
        cmd = message.content.lower()
        resp = ""

        if not self.orchestrator:
            await message.channel.send("⚠️ Bot is initializing, please wait...")
            return

        # --- COMMANDS ---
        if cmd == '!help':
            resp = (
                "**🤖 BOT COMMANDS:**\\n"
                "`!status` - Check current activity\\n"
                "`!balance` - Show equity & profit\\n"
                "`!scan` - Force market analysis\\n"
                "`!stop` - Emergency shutdown"
            )
        
        elif cmd == '!status':
            state = "RUNNING" if self.orchestrator.is_running else "STOPPED"
            resp = f"**STATUS:** {state}\\n⚡ Doing: Scanning M15/H1\\n🕒 Uptime: Active"

        elif cmd == '!balance':
            acc = self.orchestrator.mt5.get_account_info()
            if acc:
                resp = f"💰 **WALLET:**\\nBalance: ${acc['balance']:,.2f}\\nEquity: ${acc['equity']:,.2f}\\nProfit: ${acc['profit']:,.2f}"
            else:
                resp = "❌ Cannot read account info."

        elif cmd == '!scan':
            await message.channel.send("🕵️ **Starting Manual Scan...**")
            # Trigger scan in main thread (safe way)
            self.orchestrator.force_scan = True 
            return # Orchestrator will handle the reply

        elif cmd == '!stop':
            resp = "🛑 **EMERGENCY STOP TRIGGERED**"
            self.orchestrator.stop()

        if resp:
            await message.channel.send(resp)

    async def _flush_queue(self):
        if not self.message_queue: return
        channel = self.client.get_channel(self.channel_id)
        if not channel: return
        for msg in self.message_queue:
            try:
                await channel.send(msg)
                await asyncio.sleep(0.5)
            except: pass
        self.message_queue = []

    def send_message(self, message):
        if not self.token: return
        if self.ready and self.client and self.loop:
            asyncio.run_coroutine_threadsafe(self._send_async(message), self.loop)
        else:
            with self.lock: self.message_queue.append(message)

    async def _send_async(self, message):
        channel = self.client.get_channel(self.channel_id)
        if channel: await channel.send(message)

    # Helpers
    def send_trade_alert(self, t): self.send_message(f"🚨 **TRADE:** {t.get('direction')} {t.get('symbol')}")
    def send_liquidity_zones(self, l, t): self.send_message(f"💧 **Liquidity:** Found {len(l)} zones on {t}")
'''

# 2. UPGRADE ORCHESTRATOR (To Answer)
orchestrator_code = '''"""
MAIN ORCHESTRATOR (WITH COMMANDS)
"""
import sys
import os
import time
import logging
from datetime import datetime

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
try:
    from utils.dashboard_bridge import DashboardBridge
except:
    DashboardBridge = None

class MainOrchestrator:
    def __init__(self, config):
        self.config = config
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
        
        # Dashboard Bridge (Optional)
        self.dashboard = DashboardBridge() if DashboardBridge else None
        
        # Notifier
        self.notifier = Notifier(config.get('discord_token'), config.get('discord_channel_id'))
        # LINK ORCHESTRATOR TO NOTIFIER
        self.notifier.set_orchestrator(self)
        
        self.is_running = False
        self.force_scan = False  # Trigger for !scan command
        self.last_liquidity_scan = None
        self.last_heartbeat = None
        
    def start(self):
        logging.info("🚀 BOT STARTING WITH COMMANDS ENABLED")
        if not self.mt5.connect(): return
        
        self.is_running = True
        self.notifier.send_message("🤖 **COMMAND CENTER ONLINE**\\nType `!help` to see what I can do!")
        
        self.run_trading_loop()

    def run_trading_loop(self):
        while self.is_running:
            try:
                # 0. Update Dashboard
                if self.dashboard:
                    self.dashboard.update_state({'status': 'RUNNING', 'symbol': self.config.get('symbol')})

                # 1. Check for Forced Scan Command (!scan)
                if self.force_scan:
                    logging.info("🕵️ Executing Forced Scan...")
                    df = self.mt5.get_data(timeframe=15, bars=200)
                    if df is not None:
                        levels = self.liquidity_detector.detect_all_liquidity(df)
                        self.notifier.send_liquidity_zones(levels, "M15 (Manual)")
                    self.force_scan = False

                # 2. Heartbeat (Every 1 hour)
                self._check_heartbeat()

                # 3. Get Data
                df = self.mt5.get_data(timeframe=15, bars=200)
                if df is None:
                    time.sleep(5)
                    continue
                
                # 4. Standard Scan (Every 15 mins)
                now = datetime.now()
                if not self.last_liquidity_scan or (now - self.last_liquidity_scan).seconds >= 900:
                    levels = self.liquidity_detector.detect_all_liquidity(df)
                    if levels:
                        if self.dashboard: self.dashboard.update_state({'liquidity_levels': levels})
                        self.notifier.send_liquidity_zones(levels, "M15")
                    self.last_liquidity_scan = now

                # 5. Check Sweeps
                levels = self.liquidity_detector.detect_all_liquidity(df)
                for level in levels[:3]:
                    sweep = self.sweep_detector.detect_and_confirm_sweep(df, level['price'], level)
                    if sweep and sweep['status'] == 'SWEEP_CONFIRMED':
                        self.notifier.send_message("👀 **Sweep Detected!**")
                        if self.dashboard: self.dashboard.update_state({'sweep': 'YES'})

                time.sleep(2)
            except KeyboardInterrupt:
                self.is_running = False
            except Exception as e:
                logging.error(f"Loop Error: {e}")
                time.sleep(5)

    def _check_heartbeat(self):
        now = datetime.now()
        if not self.last_heartbeat or (now - self.last_heartbeat).seconds >= 3600:
            self.notifier.send_message("💓 **Still Alive** | Scanning...")
            self.last_heartbeat = now
            
    def stop(self):
        self.is_running = False
        self.mt5.disconnect()
'''

# Write Files
with open('utils/notifier.py', 'w', encoding='utf-8') as f:
    f.write(notifier_code)

with open('core/main_orchestrator.py', 'w', encoding='utf-8') as f:
    f.write(orchestrator_code)

print("✅ COMMANDS INSTALLED!")
print("Restart the bot to enable them.")