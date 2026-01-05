#!/usr/bin/env python3
"""
XAUUSD ULTIMATE BOT - MAIN RUNNER (SMART CONFIG FIX)
====================================================
"""
import sys
import os

# 1. Force UTF-8 to prevent emoji crashes
sys.stdout.reconfigure(encoding='utf-8')

# 2. Setup Paths
project_root = os.path.dirname(os.path.abspath(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

import json
import logging
from datetime import datetime

# 3. Auto-Create Missing __init__.py files
required_dirs = ['core', 'indicators', 'ml', 'utils', 'config']
for dir_name in required_dirs:
    dir_path = os.path.join(project_root, dir_name)
    if os.path.exists(dir_path):
        init_file = os.path.join(dir_path, '__init__.py')
        if not os.path.exists(init_file):
            open(init_file, 'w').close()

from core.main_orchestrator import MainOrchestrator

def setup_logging():
    """Setup logging with UTF-8 support"""
    log_dir = os.path.join(project_root, 'logs')
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, f"bot_{datetime.now().strftime('%Y%m%d')}.log")
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'), 
            logging.StreamHandler(sys.stdout)
        ]
    )

def load_config():
    """
    SMART CONFIG LOADER
    Handles both 'Flat' and 'Nested' JSON structures automatically.
    """
    config_file = os.path.join(project_root, 'config', 'settings.json')
    
    # Default if missing
    if not os.path.exists(config_file):
        logging.warning("⚠️ Config file not found, creating default.")
        default = {"symbol": "XAUUSD", "discord_token": "", "discord_channel_id": 0}
        with open(config_file, 'w') as f: json.dump(default, f, indent=4)
        return default
    
    with open(config_file, 'r') as f:
        raw = json.load(f)

    # --- THE FIX: Look for Token Everywhere ---
    token = raw.get('discord_token') # Check Flat first
    channel = raw.get('discord_channel_id')
    
    # If not found, check Nested 'discord' block
    if not token:
        token = raw.get('discord', {}).get('token')
    if not channel:
        channel = raw.get('discord', {}).get('channel_id')

    # If still not found, check Nested 'mt5' block (some users put it there)
    if not token and 'mt5' in raw:
        token = raw['mt5'].get('discord_token')

    # FORCE STRING CONVERSION (Prevents 'int' error)
    if token:
        token = str(token).strip()
    else:
        token = ""

    # Create the final clean config object
    config = raw.copy()
    config['discord_token'] = token
    config['discord_channel_id'] = channel
    
    # Debug Print (Hidden token for security)
    if token:
        masked = token[:10] + "..." if len(token) > 10 else "SHORT_TOKEN"
        logging.info(f"🔑 Loaded Discord Token: {masked}")
    else:
        logging.warning("⚠️ No Discord Token found (Bot will run without alerts)")

    return config

def main():
    print("=" * 60)
    print("🚀 XAUUSD ULTIMATE BOT")
    print("=" * 60)
    
    setup_logging()
    config = load_config()
    
    logging.info("✅ Bot initialized")
    logging.info(f"📊 Symbol: {config.get('symbol', 'XAUUSD')}")
    
    try:
        orchestrator = MainOrchestrator(config)
        orchestrator.start()
    except KeyboardInterrupt:
        logging.info("\n🛑 Bot stopped by user")
    except Exception as e:
        logging.error(f"❌ Error: {e}", exc_info=True)

if __name__ == '__main__':
    main()