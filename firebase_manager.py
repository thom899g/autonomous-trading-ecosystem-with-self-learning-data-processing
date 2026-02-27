"""
Firebase manager for state persistence and real-time data streaming.
Handles all Firestore operations with proper error handling.
"""
import firebase_admin
from firebase_admin import credentials, firestore
from google.cloud.firestore_v1.client import Client as FirestoreClient
from typing import Dict, Any, Optional, List
import logging
from datetime import datetime
import json

from config import TradingConfig, logger

class FirebaseManager:
    """Manages Firebase Firestore connections and operations"""
    
    _instance = None
    _db: Optional[FirestoreClient] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(FirebaseManager, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, 'initialized'):
            self.initialized = False
            self._initialize_firebase()
    
    def _initialize_firebase(self) -> None:
        """Initialize Firebase connection with error handling"""
        try:
            if not TradingConfig.FIREBASE_CREDENTIALS_PATH:
                raise ValueError("FIREBASE_CREDENTIALS_PATH not configured")
            
            # Check if Firebase app already exists
            if not firebase_admin._apps:
                cred = credentials.Certificate(TradingConfig.FIREBASE_CREDENTIALS_PATH)
                firebase_admin.initialize_app(cred, {
                    'databaseURL': TradingConfig.FIREBASE_DB_URL
                })
            
            self._db = firestore.client()
            self.initialized = True
            logger.info("Firebase initialized successfully")
            
        except FileNotFoundError as e:
            logger.error(f"Firebase credentials file not found: {e}")
            raise
        except Exception as e:
            logger.error(f"Firebase initialization failed: {e}")
            raise
    
    def save_trade_record(self, trade_data: Dict[str, Any]) -> str:
        """Save a trade record to Firestore with validation"""
        if not self._db:
            raise RuntimeError("Firebase not initialized")
        
        try:
            # Validate required fields
            required_fields = ['symbol', 'entry_price', 'position_size', 'timestamp']
            for field in required_fields:
                if field not in trade_data:
                    raise ValueError(f"Missing required field: {field}")
            
            # Add metadata
            trade_data['created_at'] = datetime.utcnow()
            trade_data['status'] = 'pending'
            
            # Generate document ID
            doc_ref = self._db.collection('trades').document()
            doc_ref.set(trade_data)
            
            logger.info(f"Trade saved with ID: {doc_ref.id}")
            return doc_ref.id
            
        except Exception as e:
            logger.error(f"Failed to save trade record: {e}")
            raise
    
    def update_trade_status(self, trade_id: str, status: str, 
                          pnl: Optional[float] = None) -> None:
        """Update trade status and P&L"""
        if not self._db:
            raise RuntimeError("Firebase not initialized")
        
        try:
            update_data = {
                'status': status,
                'updated_at': datetime.utcnow()
            }
            
            if pnl is not None:
                update_data['pnl'] = pnl
                update_data['pnl_percentage'] = (pnl / TradingConfig.INITIAL_CAPITAL) * 100
            
            self._db.collection('trades').document(trade_id).update(update_data)
            logger.info(f"Trade {trade_id} updated to status: {status}")
            
        except Exception as e:
            logger.error(f"Failed to update trade {trade_id}: {