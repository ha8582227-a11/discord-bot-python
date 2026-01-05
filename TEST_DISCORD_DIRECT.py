import discord
import asyncio
import json
import os

# 1. Load your settings
with open('config/settings.json', 'r') as f:
    config = json.load(f)

TOKEN = config.get('discord_token') or config.get('discord', {}).get('token')
TARGET_CHANNEL_ID = config.get('discord_channel_id') or config.get('discord', {}).get('channel_id')

print("="*60)
print("🕵️ DISCORD DIAGNOSTIC TOOL")
print(f"🔑 Token loaded: {TOKEN[:10]}...")
print(f"🎯 Target Channel ID: {TARGET_CHANNEL_ID}")
print("="*60)

class DiagnosticBot(discord.Client):
    async def on_ready(self):
        print(f"\n✅ Logged in as: {self.user} (ID: {self.user.id})")
        print("\n🔍 Scanning visible channels...")
        
        found_target = False
        
        # List all guilds (servers) and channels
        for guild in self.guilds:
            print(f"\n🏰 Server: {guild.name} (ID: {guild.id})")
            for channel in guild.text_channels:
                can_send = channel.permissions_for(guild.me).send_messages
                status = "✅ Writable" if can_send else "❌ No Permission"
                
                print(f"   #️⃣ {channel.name} (ID: {channel.id}) - {status}")
                
                if channel.id == int(TARGET_CHANNEL_ID):
                    found_target = True
                    print(f"\n   🎯 MATCH FOUND! Attempting to send message...")
                    try:
                        await channel.send("✅ **TEST MESSAGE: If you see this, the bot works!**")
                        print("   ✅ Message Sent Successfully!")
                    except Exception as e:
                        print(f"   ❌ FAILED to send: {e}")

        if not found_target:
            print(f"\n❌ ERROR: The bot cannot see channel ID {TARGET_CHANNEL_ID}!")
            print("   Possible reasons:")
            print("   1. The ID is wrong.")
            print("   2. The bot is not in this server.")
            print("   3. The channel is Private and the bot wasn't added.")

        print("\n🏁 Diagnostic complete. Closing...")
        await self.close()

# Run the diagnostic
intents = discord.Intents.default()
intents.guilds = True
intents.messages = True
client = DiagnosticBot(intents=intents)
client.run(TOKEN)