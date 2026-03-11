"""
Demand Forecaster - Predicts daily/weekly order volumes
"""
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
import pickle
import os
from datetime import datetime, timedelta


class DemandForecaster:
    """Forecast order demand for providers"""
    
    def __init__(self, model_path='ml/models/demand_model.pkl'):
        self.model_path = model_path
        self.model = None
        self.scaler = StandardScaler()
        
    def prepare_features(self, db, provider_id=None):
        """Prepare time-series features from order data"""
        try:
            from models.order import Order
            
            query = Order.query.filter_by(order_status='Completed')
            if provider_id:
                query = query.filter_by(provider_id=provider_id)
            
            orders = query.all()
            
            if not orders:
                return None, None
            
            # Group by date
            daily_data = {}
            for order in orders:
                date = order.created_at.date()
                if date not in daily_data:
                    daily_data[date] = {'count': 0, 'revenue': 0}
                daily_data[date]['count'] += 1
                daily_data[date]['revenue'] += order.total_amount
            
            # Sort by date
            sorted_dates = sorted(daily_data.keys())
            
            if len(sorted_dates) < 7:
                return None, None
            
            # Create features
            X = []
            y = []
            
            for i in range(7, len(sorted_dates)):
                date = sorted_dates[i]
                
                # Features: day of week, previous 7 days stats
                features = [
                    date.weekday(),  # Day of week
                    date.day,  # Day of month
                    date.month,  # Month
                ]
                
                # Previous 7 days order counts
                for j in range(7):
                    prev_date = sorted_dates[i - 7 + j]
                    features.append(daily_data[prev_date]['count'])
                
                # Previous 7 days revenue
                for j in range(7):
                    prev_date = sorted_dates[i - 7 + j]
                    features.append(daily_data[prev_date]['revenue'])
                
                X.append(features)
                y.append(daily_data[date]['count'])
            
            return np.array(X), np.array(y)
            
        except Exception as e:
            print(f"Error preparing features: {e}")
            return None, None
    
    def train(self, db, provider_id=None):
        """Train the demand forecasting model"""
        try:
            X, y = self.prepare_features(db, provider_id)
            
            if X is None or len(X) < 10:
                return False
            
            # Normalize features
            X_normalized = self.scaler.fit_transform(X)
            
            # Train Random Forest
            self.model = RandomForestRegressor(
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
    
    def predict_demand(self, db, provider_id, days_ahead=7):
        """Predict demand for next N days"""
        try:
            from models.order import Order
            
            # Load model if not loaded
            if self.model is None:
                if not self.load_model():
                    if not self.train(db, provider_id):
                        return self._get_average_demand(db, provider_id, days_ahead)
            
            # Get recent order data
            end_date = datetime.now().date()
            start_date = end_date - timedelta(days=7)
            
            orders = Order.query.filter(
                Order.provider_id == provider_id,
                Order.order_status == 'Completed',
                Order.created_at >= start_date
            ).all()
            
            if not orders:
                return self._get_average_demand(db, provider_id, days_ahead)
            
            # Group by date
            daily_counts = {}
            daily_revenue = {}
            for order in orders:
                date = order.created_at.date()
                daily_counts[date] = daily_counts.get(date, 0) + 1
                daily_revenue[date] = daily_revenue.get(date, 0) + order.total_amount
            
            # Fill missing dates with 0
            current_date = start_date
            while current_date <= end_date:
                if current_date not in daily_counts:
                    daily_counts[current_date] = 0
                    daily_revenue[current_date] = 0
                current_date += timedelta(days=1)
            
            # Predict future demand
            predictions = []
            for i in range(days_ahead):
                future_date = end_date + timedelta(days=i+1)
                
                features = [
                    future_date.weekday(),
                    future_date.day,
                    future_date.month,
                ]
                
                # Last 7 days counts
                for j in range(7):
                    date = end_date - timedelta(days=6-j)
                    features.append(daily_counts.get(date, 0))
                
                # Last 7 days revenue
                for j in range(7):
                    date = end_date - timedelta(days=6-j)
                    features.append(daily_revenue.get(date, 0))
                
                X = np.array([features])
                X_normalized = self.scaler.transform(X)
                predicted = max(0, int(self.model.predict(X_normalized)[0]))
                
                predictions.append({
                    'date': future_date.strftime('%Y-%m-%d'),
                    'predicted_orders': predicted
                })
                
                # Update for next prediction
                daily_counts[future_date] = predicted
                daily_revenue[future_date] = predicted * 100  # Estimate
            
            return predictions
            
        except Exception as e:
            print(f"Error predicting demand: {e}")
            return self._get_average_demand(db, provider_id, days_ahead)
    
    def _get_average_demand(self, db, provider_id, days=7):
        """Fallback: Return average historical demand"""
        try:
            from models.order import Order
            from sqlalchemy import func
            
            # Get average orders per day for last 30 days
            thirty_days_ago = datetime.now() - timedelta(days=30)
            
            avg_orders = db.session.query(
                func.count(Order.order_id) / 30.0
            ).filter(
                Order.provider_id == provider_id,
                Order.order_status == 'Completed',
                Order.created_at >= thirty_days_ago
            ).scalar()
            
            avg_orders = int(avg_orders) if avg_orders else 5
            
            predictions = []
            for i in range(days):
                future_date = datetime.now().date() + timedelta(days=i+1)
                predictions.append({
                    'date': future_date.strftime('%Y-%m-%d'),
                    'predicted_orders': avg_orders
                })
            
            return predictions
            
        except Exception as e:
            print(f"Error getting average demand: {e}")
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
