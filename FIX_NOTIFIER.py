import os

print("🔧 Fixing Notifier...")

notifier_code = '''
import discord
import threading
import asyncio
import logging

class Notifier:
    """
    Handles Discord notifications safely on a separate thread
    """
    def __init__(self, discord_token, discord_channel_id):
        # Explicitly force types to prevent "int vs str" errors
        self.token = str(discord_token).strip() if discord_token else ""
        self.channel_id = int(discord_channel_id) if discord_channel_id else 0
        self.client = None
        self.ready = False
        self.loop = None

        if not self.token or self.channel_id == 0:
            logging.warning("⚠️ Discord disabled (Missing Token or Channel ID)")
            return

        # Start Discord in a separate thread so it doesn't block the bot
        self.thread = threading.Thread(target=self._run_client, daemon=True)
        self.thread.start()

    def _run_client(self):
        """Internal method to run the Discord client"""
        try:
            # Create a new event loop for this thread
            self.loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self.loop)
            
            intents = discord.Intents.default()
            self.client = discord.Client(intents=intents)

            @self.client.event
            async def on_ready():
                self.ready = True
                logging.info(f"✅ Discord connected as {self.client.user}")

            # Run the client
            self.client.run(self.token)
        except Exception as e:
            logging.error(f"❌ Discord connection failed: {e}")

    def send_message(self, message):
        """Send a plain text message"""
        if not self.ready or not self.client or not self.loop:
            return
        
        # Schedule the send coroutine safely
        asyncio.run_coroutine_threadsafe(self._send_async(message), self.loop)

    async def _send_async(self, message):
        try:
            channel = self.client.get_channel(self.channel_id)
            if channel:
                await channel.send(message)
        except Exception as e:
            logging.error(f"Failed to send Discord message: {e}")

    def send_trade_alert(self, trade_data):
        """Send formatted trade alert"""
        msg = (
            f"🚨 **TRADE ALERT** 🚨\\n"
            f"Symbol: {trade_data.get('symbol', 'XAUUSD')}\\n"
            f"Direction: {trade_data.get('direction', 'UNKNOWN')}\\n"
            f"Entry: {trade_data.get('entry', 0):.2f}\\n"
            f"SL: {trade_data.get('sl', 0):.2f}\\n"
            f"TP: {trade_data.get('tp', 0):.2f}\\n"
            f"Confidence: {trade_data.get('confidence', 0):.1%}"
        )
        self.send_message(msg)

    def send_liquidity_zones(self, levels, timeframe):
        """Send liquidity report"""
        if not levels: return
        msg = f"💧 **Liquidity Scan ({timeframe})**\\n"
        for i, level in enumerate(levels[:5]):
            msg += f"{i+1}. {level.get('type', 'Level')} @ {level.get('price', 0):.2f}\\n"
        self.send_message(msg)

    def send_sweep_detected(self, sweep_data):
        """Send sweep notification"""
        msg = (
            f"🧹 **SWEEP DETECTED**\\n"
            f"Price: {sweep_data.get('sweep_price', 0):.2f}\\n"
            f"Level: {sweep_data.get('level_price', 0):.2f} ({sweep_data.get('level_type', '')})"
        )
        self.send_message(msg)

    def send_ml_learning_update(self, stats):
        """Send ML stats"""
        msg = f"🧠 **ML Update** | Trades: {stats.get('completed_trades', 0)} | Accuracy: {stats.get('accuracy', 0):.1%}"
        self.send_message(msg)
'''

# Ensure utils folder exists
if not os.path.exists('utils'):
    os.makedirs('utils')

# Write the new file
with open('utils/notifier.py', 'w', encoding='utf-8') as f:
    f.write(notifier_code)

print("✅ utils/notifier.py has been fixed!")
print("Run 'python run_bot.py' now.")