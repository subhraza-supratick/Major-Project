"""
Recommendation Engine - Suggests menu items based on order history
"""
import numpy as np
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler
import pickle
import os
from datetime import datetime, timedelta


class RecommendationEngine:
    """Collaborative filtering based recommendation system"""
    
    def __init__(self, model_path='ml/models/recommendation_model.pkl'):
        self.model_path = model_path
        self.model = None
        self.scaler = StandardScaler()
        self.user_item_matrix = None
        self.item_ids = []
        self.user_ids = []
        
    def prepare_data(self, db):
        """Prepare user-item interaction matrix from database"""
        try:
            from models.order import Order
            from models.order_detail import OrderDetail
            from models.menu_item import MenuItem
            
            # Get all completed orders
            orders = Order.query.filter_by(order_status='Completed').all()
            
            if not orders:
                return None
            
            # Build user-item matrix
            user_item_dict = {}
            all_items = set()
            all_users = set()
            
            for order in orders:
                user_id = order.user_id
                all_users.add(user_id)
                
                if user_id not in user_item_dict:
                    user_item_dict[user_id] = {}
                
                for detail in order.order_details:
                    item_id = detail.item_id
                    all_items.add(item_id)
                    
                    if item_id not in user_item_dict[user_id]:
                        user_item_dict[user_id][item_id] = 0
                    user_item_dict[user_id][item_id] += detail.quantity
            
            # Convert to matrix
            self.user_ids = sorted(list(all_users))
            self.item_ids = sorted(list(all_items))
            
            matrix = []
            for user_id in self.user_ids:
                row = []
                for item_id in self.item_ids:
                    row.append(user_item_dict.get(user_id, {}).get(item_id, 0))
                matrix.append(row)
            
            self.user_item_matrix = np.array(matrix)
            return self.user_item_matrix
            
        except Exception as e:
            print(f"Error preparing data: {e}")
            return None
    
    def train(self, db, n_neighbors=5):
        """Train the recommendation model"""
        try:
            data = self.prepare_data(db)
            
            if data is None or len(data) < 2:
                return False
            
            # Normalize data
            data_normalized = self.scaler.fit_transform(data)
            
            # Train KNN model
            self.model = NearestNeighbors(n_neighbors=min(n_neighbors, len(data)), 
                                         metric='cosine', algorithm='brute')
            self.model.fit(data_normalized)
            
            # Save model
            self.save_model()
            return True
            
        except Exception as e:
            print(f"Error training model: {e}")
            return False
    
    def get_recommendations(self, user_id, db, n_recommendations=5):
        """Get item recommendations for a user"""
        try:
            from models.menu_item import MenuItem
            
            # Load model if not loaded
            if self.model is None:
                if not self.load_model():
                    # Train if no model exists
                    if not self.train(db):
                        return self._get_popular_items(db, n_recommendations)
            
            # Check if user exists in training data
            if user_id not in self.user_ids:
                return self._get_popular_items(db, n_recommendations)
            
            user_idx = self.user_ids.index(user_id)
            user_vector = self.user_item_matrix[user_idx].reshape(1, -1)
            user_vector_normalized = self.scaler.transform(user_vector)
            
            # Find similar users
            distances, indices = self.model.kneighbors(user_vector_normalized)
            
            # Get items ordered by similar users
            recommended_items = {}
            for idx in indices[0][1:]:  # Skip first (same user)
                similar_user_items = self.user_item_matrix[idx]
                for i, count in enumerate(similar_user_items):
                    if count > 0:
                        item_id = self.item_ids[i]
                        # Don't recommend already ordered items
                        if self.user_item_matrix[user_idx][i] == 0:
                            recommended_items[item_id] = recommended_items.get(item_id, 0) + count
            
            # Sort by popularity among similar users
            sorted_items = sorted(recommended_items.items(), key=lambda x: x[1], reverse=True)
            recommended_ids = [item_id for item_id, _ in sorted_items[:n_recommendations]]
            
            # Get menu items
            items = MenuItem.query.filter(
                MenuItem.item_id.in_(recommended_ids),
                MenuItem.availability_status == True
            ).all()
            
            return items if items else self._get_popular_items(db, n_recommendations)
            
        except Exception as e:
            print(f"Error getting recommendations: {e}")
            return self._get_popular_items(db, n_recommendations)
    
    def _get_popular_items(self, db, n=5):
        """Fallback: Get most popular items"""
        try:
            from models.menu_item import MenuItem
            from models.order_detail import OrderDetail
            from sqlalchemy import func
            
            popular_items = db.session.query(
                MenuItem.item_id,
                func.sum(OrderDetail.quantity).label('total_orders')
            ).join(OrderDetail).filter(
                MenuItem.availability_status == True
            ).group_by(MenuItem.item_id).order_by(
                func.sum(OrderDetail.quantity).desc()
            ).limit(n).all()
            
            item_ids = [item.item_id for item in popular_items]
            return MenuItem.query.filter(MenuItem.item_id.in_(item_ids)).all()
            
        except Exception as e:
            print(f"Error getting popular items: {e}")
            return []
    
    def save_model(self):
        """Save trained model to disk"""
        try:
            os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
            with open(self.model_path, 'wb') as f:
                pickle.dump({
                    'model': self.model,
                    'scaler': self.scaler,
                    'user_item_matrix': self.user_item_matrix,
                    'user_ids': self.user_ids,
                    'item_ids': self.item_ids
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
                self.user_item_matrix = data['user_item_matrix']
                self.user_ids = data['user_ids']
                self.item_ids = data['item_ids']
            return True
        except Exception as e:
            print(f"Error loading model: {e}")
            return False
