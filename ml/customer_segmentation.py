"""
Customer Segmentation - Cluster employees by ordering patterns
"""
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import pickle
import os


class CustomerSegmentation:
    """Segment customers based on ordering behavior"""
    
    def __init__(self, model_path='ml/models/segmentation_model.pkl', n_clusters=4):
        self.model_path = model_path
        self.model = None
        self.scaler = StandardScaler()
        self.n_clusters = n_clusters
        self.segment_names = ['Occasional', 'Regular', 'Premium', 'Frequent']
        
    def prepare_features(self, db, company_name=None):
        """Extract customer features from order history"""
        try:
            from models.user import User
            from models.order import Order
            from sqlalchemy import func
            
            # Get users with orders
            query = db.session.query(
                User.user_id,
                func.count(Order.order_id).label('order_count'),
                func.sum(Order.total_amount).label('total_spent'),
                func.avg(Order.total_amount).label('avg_order_value'),
                func.max(Order.created_at).label('last_order_date')
            ).join(Order, User.user_id == Order.user_id).filter(
                User.role == 'user',
                Order.order_status == 'Completed'
            )
            
            if company_name:
                query = query.filter(User.company_name == company_name)
            
            results = query.group_by(User.user_id).all()
            
            if not results or len(results) < self.n_clusters:
                return None, None
            
            user_ids = []
            features = []
            
            from datetime import datetime
            now = datetime.now()
            
            for result in results:
                user_ids.append(result.user_id)
                
                # Calculate recency (days since last order)
                recency = (now - result.last_order_date).days if result.last_order_date else 999
                
                features.append([
                    result.order_count,  # Frequency
                    result.total_spent,  # Monetary
                    result.avg_order_value,  # Average order value
                    recency  # Recency
                ])
            
            return np.array(features), user_ids
            
        except Exception as e:
            print(f"Error preparing features: {e}")
            return None, None
    
    def train(self, db, company_name=None):
        """Train customer segmentation model"""
        try:
            X, user_ids = self.prepare_features(db, company_name)
            
            if X is None or len(X) < self.n_clusters:
                return False
            
            # Normalize features
            X_normalized = self.scaler.fit_transform(X)
            
            # Train KMeans
            self.model = KMeans(
                n_clusters=min(self.n_clusters, len(X)),
                random_state=42,
                n_init=10
            )
            self.model.fit(X_normalized)
            
            # Save model
            self.save_model()
            return True
            
        except Exception as e:
            print(f"Error training model: {e}")
            return False
    
    def get_user_segment(self, db, user_id):
        """Get segment for a specific user"""
        try:
            from models.order import Order
            from sqlalchemy import func
            from datetime import datetime
            
            # Load model if not loaded
            if self.model is None:
                if not self.load_model():
                    if not self.train(db):
                        return 'Unknown'
            
            # Get user stats
            stats = db.session.query(
                func.count(Order.order_id).label('order_count'),
                func.sum(Order.total_amount).label('total_spent'),
                func.avg(Order.total_amount).label('avg_order_value'),
                func.max(Order.created_at).label('last_order_date')
            ).filter(
                Order.user_id == user_id,
                Order.order_status == 'Completed'
            ).first()
            
            if not stats or stats.order_count == 0:
                return 'New Customer'
            
            # Calculate recency
            now = datetime.now()
            recency = (now - stats.last_order_date).days if stats.last_order_date else 999
            
            # Create feature vector
            features = [[
                stats.order_count,
                stats.total_spent,
                stats.avg_order_value,
                recency
            ]]
            
            # Normalize and predict
            features_normalized = self.scaler.transform(features)
            cluster = self.model.predict(features_normalized)[0]
            
            # Map cluster to segment name
            segment_idx = min(cluster, len(self.segment_names) - 1)
            return self.segment_names[segment_idx]
            
        except Exception as e:
            print(f"Error getting user segment: {e}")
            return 'Unknown'
    
    def get_all_segments(self, db, company_name=None):
        """Get segmentation for all users"""
        try:
            X, user_ids = self.prepare_features(db, company_name)
            
            if X is None:
                return {}
            
            # Load or train model
            if self.model is None:
                if not self.load_model():
                    if not self.train(db, company_name):
                        return {}
            
            # Normalize and predict
            X_normalized = self.scaler.transform(X)
            clusters = self.model.predict(X_normalized)
            
            # Group users by segment
            segments = {}
            for user_id, cluster, features in zip(user_ids, clusters, X):
                segment_name = self.segment_names[min(cluster, len(self.segment_names) - 1)]
                
                if segment_name not in segments:
                    segments[segment_name] = []
                
                segments[segment_name].append({
                    'user_id': user_id,
                    'order_count': int(features[0]),
                    'total_spent': float(features[1]),
                    'avg_order_value': float(features[2]),
                    'recency_days': int(features[3])
                })
            
            return segments
            
        except Exception as e:
            print(f"Error getting all segments: {e}")
            return {}
    
    def get_segment_statistics(self, db, company_name=None):
        """Get statistics for each segment"""
        try:
            segments = self.get_all_segments(db, company_name)
            
            stats = {}
            for segment_name, users in segments.items():
                if users:
                    stats[segment_name] = {
                        'count': len(users),
                        'avg_orders': np.mean([u['order_count'] for u in users]),
                        'avg_spent': np.mean([u['total_spent'] for u in users]),
                        'avg_order_value': np.mean([u['avg_order_value'] for u in users])
                    }
            
            return stats
            
        except Exception as e:
            print(f"Error getting segment statistics: {e}")
            return {}
    
    def save_model(self):
        """Save trained model to disk"""
        try:
            os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
            with open(self.model_path, 'wb') as f:
                pickle.dump({
                    'model': self.model,
                    'scaler': self.scaler,
                    'n_clusters': self.n_clusters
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
                self.n_clusters = data.get('n_clusters', 4)
            return True
        except Exception as e:
            print(f"Error loading model: {e}")
            return False
