import os

print("🔧 Upgrading Notifier with Message Queue...")

# The new Notifier that saves messages if offline
new_notifier_code = '''
import discord
import threading
import asyncio
import logging
import time

class Notifier:
    """
    Smart Notifier with Message Queueing.
    If Discord is not ready, messages are saved and sent later.
    """
    def __init__(self, discord_token, discord_channel_id):
        self.token = str(discord_token).strip() if discord_token else ""
        self.channel_id = int(discord_channel_id) if discord_channel_id else 0
        self.client = None
        self.ready = False
        self.loop = None
        self.message_queue = [] # <--- THE FIX: Stores messages here
        self.lock = threading.Lock()

        if not self.token or self.channel_id == 0:
            logging.warning("⚠️ Discord disabled (Missing Token or Channel ID)")
            return

        self.thread = threading.Thread(target=self._run_client, daemon=True)
        self.thread.start()

    def _run_client(self):
        """Runs the Discord client in a background thread"""
        try:
            self.loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self.loop)
            
            intents = discord.Intents.default()
            self.client = discord.Client(intents=intents)

            @self.client.event
            async def on_ready():
                with self.lock:
                    self.ready = True
                logging.info(f"✅ Discord connected as {self.client.user}")
                
                # FLUSH QUEUE: Send all saved messages now!
                await self._flush_queue()

            self.client.run(self.token)
        except Exception as e:
            logging.error(f"❌ Discord connection failed: {e}")

    async def _flush_queue(self):
        """Sends all messages waiting in the queue"""
        if not self.message_queue:
            return
            
        logging.info(f"📨 Sending {len(self.message_queue)} queued messages...")
        channel = self.client.get_channel(self.channel_id)
        
        if not channel:
            logging.error(f"❌ Could not find Channel ID: {self.channel_id}")
            return

        for msg in self.message_queue:
            try:
                await channel.send(msg)
                time.sleep(0.5) # Prevent rate limits
            except Exception as e:
                logging.error(f"Failed to send queued message: {e}")
        
        self.message_queue = []

    def send_message(self, message):
        """Public method to send a message"""
        if not self.token: return

        # If ready, send immediately
        if self.ready and self.client and self.loop:
            asyncio.run_coroutine_threadsafe(self._send_async(message), self.loop)
        else:
            # If not ready, save it for later
            logging.info("⏳ Discord not ready yet. Queuing message...")
            with self.lock:
                self.message_queue.append(message)

    async def _send_async(self, message):
        try:
            channel = self.client.get_channel(self.channel_id)
            if channel:
                await channel.send(message)
            else:
                logging.error(f"❌ Channel {self.channel_id} not found/accessible")
        except Exception as e:
            logging.error(f"Failed to send Discord message: {e}")

    # --- Helper Methods ---
    def send_trade_alert(self, trade_data):
        msg = (
            f"🚨 **TRADE ALERT** 🚨\\n"
            f"Symbol: {trade_data.get('symbol', 'XAUUSD')}\\n"
            f"Direction: {trade_data.get('direction', 'UNKNOWN')}\\n"
            f"Entry: {trade_data.get('entry', 0):.2f}\\n"
            f"Confidence: {trade_data.get('confidence', 0):.1%}"
        )
        self.send_message(msg)

    def send_liquidity_zones(self, levels, timeframe):
        if not levels: return
        msg = f"💧 **Liquidity Scan ({timeframe})**\\n"
        for i, level in enumerate(levels[:5]):
            msg += f"{i+1}. {level.get('type', 'Level')} @ {level.get('price', 0):.2f}\\n"
        self.send_message(msg)
'''

# Ensure utils folder exists
if not os.path.exists('utils'):
    os.makedirs('utils')

with open('utils/notifier.py', 'w', encoding='utf-8') as f:
    f.write(new_notifier_code)

print("✅ utils/notifier.py upgraded! Messages will now be queued.")
print("Run 'python run_bot.py' now.")