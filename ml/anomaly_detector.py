"""
Anomaly Detector - Identifies unusual ordering patterns
"""
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import pickle
import os
from datetime import datetime, timedelta


class AnomalyDetector:
    """Detect anomalies in ordering patterns"""
    
    def __init__(self, model_path='ml/models/anomaly_model.pkl'):
        self.model_path = model_path
        self.model = None
        self.scaler = StandardScaler()
        
    def prepare_features(self, db, lookback_days=30):
        """Prepare features for anomaly detection"""
        try:
            from models.order import Order
            from models.user import User
            
            # Get recent orders
            cutoff_date = datetime.now() - timedelta(days=lookback_days)
            orders = Order.query.filter(
                Order.created_at >= cutoff_date
            ).all()
            
            if not orders:
                return None, None
            
            order_ids = []
            features = []
            
            for order in orders:
                order_ids.append(order.order_id)
                
                # Extract features
                hour = order.created_at.hour
                day_of_week = order.created_at.weekday()
                
                # Order characteristics
                features.append([
                    order.total_amount,
                    order.item_count,
                    hour,
                    day_of_week,
                    order.total_amount / max(order.item_count, 1)  # Avg item price
                ])
            
            return np.array(features), order_ids
            
        except Exception as e:
            print(f"Error preparing features: {e}")
            return None, None
    
    def train(self, db, contamination=0.1):
        """Train anomaly detection model"""
        try:
            X, order_ids = self.prepare_features(db)
            
            if X is None or len(X) < 10:
                return False
            
            # Normalize features
            X_normalized = self.scaler.fit_transform(X)
            
            # Train Isolation Forest
            self.model = IsolationForest(
                contamination=contamination,
                random_state=42,
                n_estimators=100
            )
            self.model.fit(X_normalized)
            
            # Save model
            self.save_model()
            return True
            
        except Exception as e:
            print(f"Error training model: {e}")
            return False
    
    def detect_anomalies(self, db, lookback_days=7):
        """Detect anomalous orders"""
        try:
            from models.order import Order
            
            # Load model if not loaded
            if self.model is None:
                if not self.load_model():
                    if not self.train(db):
                        return []
            
            # Get recent orders
            cutoff_date = datetime.now() - timedelta(days=lookback_days)
            orders = Order.query.filter(
                Order.created_at >= cutoff_date
            ).all()
            
            if not orders:
                return []
            
            anomalies = []
            
            for order in orders:
                hour = order.created_at.hour
                day_of_week = order.created_at.weekday()
                
                features = [[
                    order.total_amount,
                    order.item_count,
                    hour,
                    day_of_week,
                    order.total_amount / max(order.item_count, 1)
                ]]
                
                features_normalized = self.scaler.transform(features)
                prediction = self.model.predict(features_normalized)[0]
                
                # -1 indicates anomaly
                if prediction == -1:
                    score = self.model.score_samples(features_normalized)[0]
                    
                    anomalies.append({
                        'order_id': order.order_id,
                        'token_number': order.token_number,
                        'user_id': order.user_id,
                        'total_amount': order.total_amount,
                        'item_count': order.item_count,
                        'created_at': order.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                        'anomaly_score': float(score),
                        'reason': self._get_anomaly_reason(order)
                    })
            
            # Sort by anomaly score (most anomalous first)
            anomalies.sort(key=lambda x: x['anomaly_score'])
            
            return anomalies
            
        except Exception as e:
            print(f"Error detecting anomalies: {e}")
            return []
    
    def check_order_anomaly(self, db, order_id):
        """Check if a specific order is anomalous"""
        try:
            from models.order import Order
            
            order = Order.query.get(order_id)
            if not order:
                return None
            
            # Load model if not loaded
            if self.model is None:
                if not self.load_model():
                    if not self.train(db):
                        return None
            
            hour = order.created_at.hour
            day_of_week = order.created_at.weekday()
            
            features = [[
                order.total_amount,
                order.item_count,
                hour,
                day_of_week,
                order.total_amount / max(order.item_count, 1)
            ]]
            
            features_normalized = self.scaler.transform(features)
            prediction = self.model.predict(features_normalized)[0]
            score = self.model.score_samples(features_normalized)[0]
            
            return {
                'is_anomaly': prediction == -1,
                'anomaly_score': float(score),
                'reason': self._get_anomaly_reason(order) if prediction == -1 else None
            }
            
        except Exception as e:
            print(f"Error checking order: {e}")
            return None
    
    def get_user_anomalies(self, db, user_id, lookback_days=30):
        """Get anomalous orders for a specific user"""
        try:
            from models.order import Order
            
            cutoff_date = datetime.now() - timedelta(days=lookback_days)
            orders = Order.query.filter(
                Order.user_id == user_id,
                Order.created_at >= cutoff_date
            ).all()
            
            if not orders:
                return []
            
            # Load model if not loaded
            if self.model is None:
                if not self.load_model():
                    if not self.train(db):
                        return []
            
            anomalies = []
            
            for order in orders:
                result = self.check_order_anomaly(db, order.order_id)
                if result and result['is_anomaly']:
                    anomalies.append({
                        'order_id': order.order_id,
                        'token_number': order.token_number,
                        'total_amount': order.total_amount,
                        'created_at': order.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                        **result
                    })
            
            return anomalies
            
        except Exception as e:
            print(f"Error getting user anomalies: {e}")
            return []
    
    def get_provider_anomalies(self, db, provider_id, lookback_days=7):
        """Get anomalous orders for a provider"""
        try:
            from models.order import Order
            
            cutoff_date = datetime.now() - timedelta(days=lookback_days)
            orders = Order.query.filter(
                Order.provider_id == provider_id,
                Order.created_at >= cutoff_date
            ).all()
            
            if not orders:
                return []
            
            # Load model if not loaded
            if self.model is None:
                if not self.load_model():
                    if not self.train(db):
                        return []
            
            anomalies = []
            
            for order in orders:
                result = self.check_order_anomaly(db, order.order_id)
                if result and result['is_anomaly']:
                    anomalies.append({
                        'order_id': order.order_id,
                        'token_number': order.token_number,
                        'user_id': order.user_id,
                        'total_amount': order.total_amount,
                        'created_at': order.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                        **result
                    })
            
            return anomalies
            
        except Exception as e:
            print(f"Error getting provider anomalies: {e}")
            return []
    
    def _get_anomaly_reason(self, order):
        """Determine reason for anomaly"""
        reasons = []
        
        # Check unusual amount
        if order.total_amount > 1000:
            reasons.append('Unusually high order amount')
        elif order.total_amount < 10:
            reasons.append('Unusually low order amount')
        
        # Check unusual item count
        if order.item_count > 20:
            reasons.append('Unusually high item count')
        elif order.item_count < 1:
            reasons.append('Invalid item count')
        
        # Check unusual time
        hour = order.created_at.hour
        if hour < 6 or hour > 22:
            reasons.append('Order placed at unusual time')
        
        # Check unusual day
        if order.created_at.weekday() >= 5:  # Weekend
            reasons.append('Weekend order (if unusual for this canteen)')
        
        return ', '.join(reasons) if reasons else 'Pattern deviation detected'
    
    def get_anomaly_statistics(self, db, lookback_days=30):
        """Get statistics about anomalies"""
        try:
            anomalies = self.detect_anomalies(db, lookback_days)
            
            if not anomalies:
                return {
                    'total_anomalies': 0,
                    'anomaly_rate': 0,
                    'avg_anomaly_amount': 0
                }
            
            from models.order import Order
            cutoff_date = datetime.now() - timedelta(days=lookback_days)
            total_orders = Order.query.filter(
                Order.created_at >= cutoff_date
            ).count()
            
            return {
                'total_anomalies': len(anomalies),
                'anomaly_rate': (len(anomalies) / total_orders * 100) if total_orders > 0 else 0,
                'avg_anomaly_amount': np.mean([a['total_amount'] for a in anomalies]),
                'max_anomaly_amount': max([a['total_amount'] for a in anomalies]),
                'min_anomaly_amount': min([a['total_amount'] for a in anomalies])
            }
            
        except Exception as e:
            print(f"Error getting statistics: {e}")
            return {}
    
    def save_model(self):
        """Save trained model to disk"""
        try:
            os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
            with open(self.model_path, 'wb') as f:
                pickle.dump({
                    'model': self.model,
                    'scaler': self.scaler
                }, f)
            return True
        except Exception as e:
            print(f"Error saving model: {e}")
            return False
    
    def load_model(self):
        """Load trained model from disk"""
        try:
            if not os.path.exists(self.model_path):
                return False
            
            with open(self.model_path, 'rb') as f:
                data = pickle.load(f)
                self.model = data['model']
                self.scaler = data['scaler']
            return True
        except Exception as e:
            print(f"Error loading model: {e}")
            return False
