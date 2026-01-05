import os

# Ensure core directory exists
if not os.path.exists('core'):
    os.makedirs('core')

print("🚀 Restoring core files...")

# 1. MT5 AUTO TRADER
mt5_trader_code = '''"""
MT5 AUTO TRADER
===============
Fully automated trade execution and management
"""
import MetaTrader5 as mt5
import pandas as pd
import time
from datetime import datetime
import logging

class MT5AutoTrader:
    def __init__(self, symbol='XAUUSD', magic_number=123456):
        self.symbol = symbol
        self.magic_number = magic_number
        self.connected = False
        self.max_retries = 3
        self.retry_delay = 5
        
    def connect(self, login=None, password=None, server=None):
        if not mt5.initialize():
            logging.error("❌ MT5 initialization failed")
            return False
        if login and password and server:
            if not mt5.login(login, password, server):
                logging.error(f"MT5 login failed: {mt5.last_error()}")
                return False
            logging.info(f"✅ Connected to MT5 - Account: {mt5.account_info().login}")
        else:
            account_info = mt5.account_info()
            if account_info is None:
                logging.error("❌ No MT5 account found")
                return False
            logging.info("✅ AUTO-DETECTED MT5 CONNECTION")
            logging.info(f"   Account: {account_info.login}")
            logging.info(f"   Balance: ${account_info.balance:.2f}")
        self.connected = True
        return True
    
    def disconnect(self):
        mt5.shutdown()
        self.connected = False
        logging.info("MT5 disconnected")
    
    def get_data(self, timeframe=mt5.TIMEFRAME_M15, bars=100):
        if not self.connected: return None
        rates = mt5.copy_rates_from_pos(self.symbol, timeframe, 0, bars)
        if rates is None: return None
        df = pd.DataFrame(rates)
        df['time'] = pd.to_datetime(df['time'], unit='s')
        return df
    
    def execute_trade(self, direction, entry_price, stop_loss, take_profit, lot_size, comment="Auto Trade"):
        for attempt in range(self.max_retries):
            try:
                order_type = mt5.ORDER_TYPE_BUY if direction == 'BUY' else mt5.ORDER_TYPE_SELL
                request = {
                    "action": mt5.TRADE_ACTION_DEAL,
                    "symbol": self.symbol,
                    "volume": lot_size,
                    "type": order_type,
                    "price": entry_price,
                    "sl": stop_loss,
                    "tp": take_profit,
                    "deviation": 20,
                    "magic": self.magic_number,
                    "comment": comment,
                    "type_time": mt5.ORDER_TIME_GTC,
                    "type_filling": mt5.ORDER_FILLING_IOC,
                }
                result = mt5.order_send(request)
                if result.retcode == mt5.TRADE_RETCODE_DONE:
                    logging.info(f"✅ Trade executed: {direction} {lot_size} lots at {entry_price}")
                    return {'success': True, 'ticket': result.order, 'price': result.price}
                else:
                    logging.warning(f"Trade failed (attempt {attempt+1}): {result.comment}")
                    time.sleep(self.retry_delay)
            except Exception as e:
                logging.error(f"Exception: {e}")
                time.sleep(self.retry_delay)
        return {'success': False, 'error': 'Max retries exceeded'}

    def modify_position(self, ticket, new_sl=None, new_tp=None):
        position = mt5.positions_get(ticket=ticket)
        if not position: return False
        position = position[0]
        request = {
            "action": mt5.TRADE_ACTION_SLTP,
            "symbol": self.symbol,
            "position": ticket,
            "sl": new_sl if new_sl else position.sl,
            "tp": new_tp if new_tp else position.tp,
        }
        result = mt5.order_send(request)
        return result.retcode == mt5.TRADE_RETCODE_DONE

    def close_position(self, ticket, volume=None):
        position = mt5.positions_get(ticket=ticket)
        if not position: return False
        position = position[0]
        close_volume = volume if volume else position.volume
        order_type = mt5.ORDER_TYPE_SELL if position.type == 0 else mt5.ORDER_TYPE_BUY
        price = mt5.symbol_info_tick(self.symbol).bid if position.type == 0 else mt5.symbol_info_tick(self.symbol).ask
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": self.symbol,
            "volume": close_volume,
            "type": order_type,
            "position": ticket,
            "price": price,
            "magic": self.magic_number,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }
        result = mt5.order_send(request)
        return result.retcode == mt5.TRADE_RETCODE_DONE

    def get_open_positions(self):
        positions = mt5.positions_get(symbol=self.symbol)
        if positions is None: return []
        return [{
            'ticket': p.ticket, 'type': 'BUY' if p.type == 0 else 'SELL',
            'volume': p.volume, 'price_open': p.price_open,
            'price_current': p.price_current, 'sl': p.sl, 'tp': p.tp,
            'profit': p.profit, 'comment': p.comment
        } for p in positions]

    def get_account_info(self):
        if not self.connected: return None
        account = mt5.account_info()
        if account is None: return None
        return {'balance': account.balance, 'equity': account.equity}

    def calculate_lot_size(self, risk_percent, stop_loss_pips, balance=None):
        if balance is None:
            account = self.get_account_info()
            if not account: return 0.01
            balance = account['balance']
        risk_amount = balance * risk_percent
        lot_size = round(risk_amount / (stop_loss_pips * 1.0), 2)
        return max(0.01, min(lot_size, 10.0))
'''

# 2. RISK MANAGER
risk_manager_code = '''"""
RISK MANAGER
"""
import logging

class RiskManager:
    def __init__(self, mt5_trader):
        self.mt5 = mt5_trader
        self.base_risk_percent = 0.02
        self.max_drawdown = 0.15
        self.daily_pl = 0
        self.peak_equity = 0
        
    def calculate_position_size(self, confidence, stop_loss_pips, balance=None):
        base_lots = self.mt5.calculate_lot_size(self.base_risk_percent, stop_loss_pips, balance)
        if confidence >= 0.85: multiplier = 1.25
        elif confidence >= 0.70: multiplier = 1.0
        else: multiplier = 0.5
        return round(base_lots * multiplier, 2)
    
    def manage_position(self, position):
        ticket = position['ticket']
        entry = position['price_open']
        current = position['price_current']
        sl = position['sl']
        tp = position['tp']
        direction = position['type']
        
        # Calculate progress
        dist = tp - entry if direction == 'BUY' else entry - tp
        curr_dist = current - entry if direction == 'BUY' else entry - current
        progress = curr_dist / dist if dist > 0 else 0
        
        # Partial Close at 50%
        if progress >= 0.5 and 'partial' not in position.get('comment', '').lower() and position['volume'] > 0.01:
            close_vol = round(position['volume'] * 0.5, 2)
            if self.mt5.close_position(ticket, close_vol):
                self.mt5.modify_position(ticket, new_sl=entry) # BE
                return {'action': 'PARTIAL_CLOSE'}
        
        return {'action': 'MONITOR'}
    
    def check_risk_limits(self, account_info):
        equity = account_info['equity']
        if equity > self.peak_equity: self.peak_equity = equity
        if self.peak_equity > 0:
            dd = (self.peak_equity - equity) / self.peak_equity
            if dd >= self.max_drawdown:
                return {'stop_trading': True, 'reason': 'MAX_DRAWDOWN'}
        return {'stop_trading': False}
'''

# 3. ULTIMATE SWEEP DETECTOR
sweep_detector_code = '''"""
ULTIMATE SWEEP DETECTOR
"""
import pandas as pd

class UltimateSweepDetector:
    def __init__(self):
        self.sweep_zone_min = 5
        self.sweep_zone_max = 25

    def detect_and_confirm_sweep(self, df, liquidity_level, level_info):
        current_close = df['close'].iloc[-1]
        current_high = df['high'].iloc[-1]
        current_low = df['low'].iloc[-1]
        
        if level_info['side'] == 'SELL_STOPS': # Liquidity Above
            if current_high > liquidity_level and current_close < liquidity_level:
                # Sweep detected
                return {
                    'status': 'SWEEP_CONFIRMED',
                    'confidence': 0.85,
                    'direction': 'SELL',
                    'entry': current_close,
                    'stop_loss': current_high + 0.0020, # 20 pips buffer
                    'take_profit': current_close - 0.0050,
                    'reasoning': 'Sweep of highs confirmed'
                }
        elif level_info['side'] == 'BUY_STOPS': # Liquidity Below
            if current_low < liquidity_level and current_close > liquidity_level:
                return {
                    'status': 'SWEEP_CONFIRMED',
                    'confidence': 0.85,
                    'direction': 'BUY',
                    'entry': current_close,
                    'stop_loss': current_low - 0.0020,
                    'take_profit': current_close + 0.0050,
                    'reasoning': 'Sweep of lows confirmed'
                }
        return None
'''

# 4. ADVANCED CONFIDENCE CALCULATOR
confidence_calc_code = '''"""
ADVANCED CONFIDENCE CALCULATOR
"""
class AdvancedConfidenceCalculator:
    def __init__(self):
        pass
    
    def calculate_final_confidence(self, components):
        base = components.get('sweep_confidence', 0.70)
        # Add logic here to weigh GARCH, ML, etc.
        # For now, just return base
        return {
            'final_confidence': base, 
            'should_trade': base >= 0.70,
            'components': components
        }
        
    def get_trade_quality_rating(self, confidence):
        if confidence >= 0.9: return "A"
        if confidence >= 0.8: return "B"
        return "C"

    def get_detailed_breakdown(self, result):
        return f"Final Confidence: {result['final_confidence']:.1%}"
'''

# 5. MAIN ORCHESTRATOR (FIXED VERSION)
main_orchestrator_code = '''"""
MAIN ORCHESTRATOR (FIXED)
"""
import sys
import os
import time
import logging
from datetime import datetime
import MetaTrader5 as mt5  # <--- FIXED: ADDED THIS IMPORT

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
        
        self.is_running = False
        self.trade_count_today = 0
        
        # FIXED: mt5 is now defined
        self.timeframes_to_scan = [
            mt5.TIMEFRAME_M15,
            mt5.TIMEFRAME_H1,
            mt5.TIMEFRAME_H4
        ]
        
    def start(self):
        logging.info("🚀 XAUUSD ULTIMATE BOT STARTING")
        if not self.mt5.connect(): return
        self.is_running = True
        self.run_trading_loop()

    def run_trading_loop(self):
        while self.is_running:
            try:
                df = self.mt5.get_data(timeframe=mt5.TIMEFRAME_M15, bars=200)
                if df is None: 
                    time.sleep(10)
                    continue

                # 1. Detect Liquidity
                liquidity_levels = self.liquidity_detector.detect_all_liquidity(df)
                
                # 2. Check Sweeps
                for level in liquidity_levels[:3]:
                    sweep = self.sweep_detector.detect_and_confirm_sweep(df, level['price'], level)
                    
                    if sweep and sweep['status'] == 'SWEEP_CONFIRMED':
                        logging.info(f"🎯 SWEEP DETECTED: {sweep['direction']}")
                        
                        # 3. Calculate Confidence
                        conf_result = self.confidence_calculator.calculate_final_confidence({
                            'sweep_confidence': sweep['confidence'],
                            'sweep_direction': sweep['direction']
                        })
                        
                        if conf_result['should_trade']:
                            # 4. Execute
                            lot_size = self.risk_manager.calculate_position_size(
                                conf_result['final_confidence'], 20
                            )
                            self.mt5.execute_trade(
                                sweep['direction'], sweep['entry'], 
                                sweep['stop_loss'], sweep['take_profit'], lot_size
                            )
                            time.sleep(60) # Wait after trade
                            
                time.sleep(5)
            except KeyboardInterrupt:
                self.is_running = False
            except Exception as e:
                logging.error(f"Error: {e}")
                time.sleep(10)
'''

# Write files
files = {
    'core/mt5_auto_trader.py': mt5_trader_code,
    'core/risk_manager.py': risk_manager_code,
    'core/ultimate_sweep_detector.py': sweep_detector_code,
    'core/advanced_confidence_calculator.py': confidence_calc_code,
    'core/main_orchestrator.py': main_orchestrator_code
}

for path, content in files.items():
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"✅ Restored {path}")

print("\\n🎉 All core files restored successfully!")
print("Run 'python run_bot.py' now.")