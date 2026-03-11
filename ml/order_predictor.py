"""
Order Predictor - Predicts popular menu items by day/time
"""
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
import pickle
import os
from datetime import datetime, timedelta
from collections import Counter


class OrderPredictor:
    """Predict which menu items will be popular"""
    
    def __init__(self, model_path='ml/models/order_predictor.pkl'):
        self.model_path = model_path
        self.model = None
        self.scaler = StandardScaler()
        self.item_encoder = {}
        
    def prepare_data(self, db, provider_id=None):
        """Prepare features from order history"""
        try:
            from models.order import Order
            from models.order_detail import OrderDetail
            
            query = Order.query.filter_by(order_status='Completed')
            if provider_id:
                query = query.filter_by(provider_id=provider_id)
            
            orders = query.all()
            
            if not orders:
                return None, None
            
            X = []
            y = []
            
            for order in orders:
                order_date = order.created_at
                
                # Features: time-based
                features = [
                    order_date.weekday(),  # Day of week
                    order_date.hour,  # Hour of day
                    order_date.day,  # Day of month
                    order_date.month,  # Month
                ]
                
                # Get items in this order
                for detail in order.order_details:
                    X.append(features)
                    y.append(detail.item_id)
            
            return np.array(X), np.array(y)
            
        except Exception as e:
            print(f"Error preparing data: {e}")
            return None, None
    
    def train(self, db, provider_id=None):
        """Train the order prediction model"""
        try:
            X, y = self.prepare_data(db, provider_id)
            
            if X is None or len(X) < 20:
                return False
            
            # Normalize features
            X_normalized = self.scaler.fit_transform(X)
            
            # Train Random Forest Classifier
            self.model = RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                random_state=42,
                n_jobs=-1
            )
            self.model.fit(X_normalized, y)
            
            # Save model
            self.save_model()
            return True
            
        except Exception as e:
            print(f"Error training model: {e}")
            return False
    
    def predict_popular_items(self, db, provider_id, date=None, top_n=10):
        """Predict popular items for a specific date/time"""
        try:
            from models.menu_item import MenuItem
            
            if date is None:
                date = datetime.now()
            
            # Load model if not loaded
            if self.model is None:
                if not self.load_model():
                    if not self.train(db, provider_id):
                        return self._get_popular_items_fallback(db, provider_id, top_n)
            
            # Create features for prediction
            features = [
                date.weekday(),
                date.hour,
                date.day,
                date.month,
            ]
            
            X = np.array([features])
            X_normalized = self.scaler.transform(X)
            
            # Get prediction probabilities
            try:
                probabilities = self.model.predict_proba(X_normalized)[0]
                classes = self.model.classes_
                
                # Sort by probability
                item_probs = list(zip(classes, probabilities))
                item_probs.sort(key=lambda x: x[1], reverse=True)
                
                # Get top N items
                top_item_ids = [int(item_id) for item_id, _ in item_probs[:top_n]]
                
            except:
                # Fallback to simple prediction
                predictions = []
                for _ in range(top_n):
                    pred = self.model.predict(X_normalized)[0]
                    predictions.append(int(pred))
                top_item_ids = list(set(predictions))
            
            # Get menu items
            items = MenuItem.query.filter(
                MenuItem.item_id.in_(top_item_ids),
                MenuItem.provider_id == provider_id,
                MenuItem.availability_status == True
            ).all()
            
            return items if items else self._get_popular_items_fallback(db, provider_id, top_n)
            
        except Exception as e:
            print(f"Error predicting popular items: {e}")
            return self._get_popular_items_fallback(db, provider_id, top_n)
    
    def get_item_popularity_by_time(self, db, provider_id):
        """Get item popularity patterns by time of day"""
        try:
            from models.order import Order
            from models.order_detail import OrderDetail
            from models.menu_item import MenuItem
            
            orders = Order.query.filter_by(
                provider_id=provider_id,
                order_status='Completed'
            ).all()
            
            if not orders:
                return {}
            
            # Group by hour
            hourly_items = {i: [] for i in range(24)}
            
            for order in orders:
                hour = order.created_at.hour
                for detail in order.order_details:
                    hourly_items[hour].append(detail.item_id)
            
            # Get top items per hour
            result = {}
            for hour, items in hourly_items.items():
                if items:
                    counter = Counter(items)
                    top_items = counter.most_common(5)
                    
                    item_details = []
                    for item_id, count in top_items:
                        item = MenuItem.query.get(item_id)
                        if item:
                            item_details.append({
                                'item_id': item_id,
                                'name': item.name,
                                'count': count
                            })
                    
                    result[hour] = item_details
            
            return result
            
        except Exception as e:
            print(f"Error getting popularity by time: {e}")
            return {}
    
    def _get_popular_items_fallback(self, db, provider_id, top_n=10):
        """Fallback: Get most popular items overall"""
        try:
            from models.menu_item import MenuItem
            from models.order_detail import OrderDetail
            from sqlalchemy import func
            
            popular = db.session.query(
                MenuItem.item_id,
                func.sum(OrderDetail.quantity).label('total')
            ).join(OrderDetail).filter(
                MenuItem.provider_id == provider_id,
                MenuItem.availability_status == True
            ).group_by(MenuItem.item_id).order_by(
                func.sum(OrderDetail.quantity).desc()
            ).limit(top_n).all()
            
            item_ids = [item.item_id for item in popular]
            return MenuItem.query.filter(MenuItem.item_id.in_(item_ids)).all()
            
        except Exception as e:
            print(f"Error in fallback: {e}")
            return []
    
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
