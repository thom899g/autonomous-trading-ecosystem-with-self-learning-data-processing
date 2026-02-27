"""
Configuration management for the Autonomous Trading Ecosystem.
Centralizes all configurable parameters with proper error handling.
"""
import os
from typing import Dict, Any
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

class TradingConfig:
    """Configuration manager for trading ecosystem"""
    
    # Firebase Configuration
    FIREBASE_CREDENTIALS_PATH = os.getenv('FIREBASE_CREDENTIALS_PATH', './firebase-credentials.json')
    FIREBASE_DB_URL = os.getenv('FIREBASE_DB_URL')
    
    # Trading Parameters
    INITIAL_CAPITAL = float(os.getenv('INITIAL_CAPITAL', 10000.0))
    MAX_POSITION_SIZE = float(os.getenv('MAX_POSITION_SIZE', 0.1))  # 10% of portfolio
    MAX_DAILY_LOSS = float(os.getenv('MAX_DAILY_LOSS', 0.02))  # 2% max daily loss
    
    # Data Processing
    LOOKBACK_PERIOD = int(os.getenv('LOOKBACK_PERIOD', 200))  # candles
    PREDICTION_HORIZON = int(os.getenv('PREDICTION_HORIZON', 5))  # periods ahead
    TRAIN_TEST_SPLIT = float(os.getenv('TRAIN_TEST_SPLIT', 0.8))
    
    # Risk Management
    STOP_LOSS_PCT = float(os.getenv('STOP_LOSS_PCT', 0.02))
    TAKE_PROFIT_PCT = float(os.getenv('TAKE_PROFIT_PCT', 0.04))
    MAX_LEVERAGE = int(os.getenv('MAX_LEVERAGE', 3))
    
    # Exchange Configuration
    EXCHANGE_ID = os.getenv('EXCHANGE_ID', 'binance')
    SYMBOLS = os.getenv('TRADING_SYMBOLS', 'BTC/USDT,ETH/USDT').split(',')
    TIMEFRAMES = os.getenv('TIMEFRAMES', '1h,4h,1d').split(',')
    
    # Model Parameters
    MIN_SAMPLES_FOR_TRAINING = int(os.getenv('MIN_SAMPLES_FOR_TRAINING', 1000))
    MODEL_UPDATE_FREQUENCY = int(os.getenv('MODEL_UPDATE_FREQUENCY', 24))  # hours
    
    @classmethod
    def validate_config(cls) -> bool:
        """Validate all configuration parameters"""
        try:
            required_vars = ['FIREBASE_DB_URL']
            for var in required_vars:
                if not os.getenv(var):
                    logging.error(f"Missing required environment variable: {var}")
                    return False
            
            if cls.INITIAL_CAPITAL <= 0:
                logging.error("INITIAL_CAPITAL must be positive")
                return False
                
            if not 0 < cls.MAX_POSITION_SIZE <= 1:
                logging.error("MAX_POSITION_SIZE must be between 0 and 1")
                return False
                
            return True
        except Exception as e:
            logging.error(f"Configuration validation failed: {e}")
            return False

# Initialize logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)