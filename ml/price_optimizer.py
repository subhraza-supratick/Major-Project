"""
Price Optimizer - Suggests optimal pricing for menu items
"""
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
import pickle
import os


class PriceOptimizer:
    """Optimize menu item pricing based on demand"""
    
    def __init__(self, model_path='ml/models/price_model.pkl'):
        self.model_path = model_path
        self.model = None
        self.scaler = StandardScaler()
        
    def prepare_data(self, db, provider_id=None):
        """Prepare price-demand data"""
        try:
            from models.menu_item import MenuItem
            from models.order_detail import OrderDetail
            from sqlalchemy import func
            
            # Get items with order counts
            query = db.session.query(
                MenuItem.item_id,
                MenuItem.price,
                MenuItem.category,
                func.count(OrderDetail.order_detail_id).label('order_count'),
                func.sum(OrderDetail.quantity).label('total_quantity')
            ).join(OrderDetail).filter(
                MenuItem.availability_status == True
            )
            
            if provider_id:
                query = query.filter(MenuItem.provider_id == provider_id)
            
            results = query.group_by(
                MenuItem.item_id,
                MenuItem.price,
                MenuItem.category
            ).all()
            
            if not results or len(results) < 5:
                return None, None, None
            
            item_ids = []
            X = []
            y = []
            
            for result in results:
                item_ids.append(result.item_id)
                
                # Features: price, category encoding
                category_encoding = hash(result.category) % 100
                
                X.append([
                    result.price,
                    category_encoding,
                    result.order_count
                ])
                
                # Target: total quantity sold
                y.append(result.total_quantity)
            
            return np.array(X), np.array(y), item_ids
            
        except Exception as e:
            print(f"Error preparing data: {e}")
            return None, None, None
    
    def train(self, db, provider_id=None):
        """Train price optimization model"""
        try:
            X, y, item_ids = self.prepare_data(db, provider_id)
            
            if X is None or len(X) < 5:
                return False
            
            # Normalize features
            X_normalized = self.scaler.fit_transform(X)
            
            # Train Linear Regression
            self.model = LinearRegression()
            self.model.fit(X_normalized, y)
            
            # Save model
            self.save_model()
            return True
            
        except Exception as e:
            print(f"Error training model: {e}")
            return False
    
    def suggest_optimal_price(self, db, item_id, price_range=None):
        """Suggest optimal price for an item"""
        try:
            from models.menu_item import MenuItem
            from models.order_detail import OrderDetail
            from sqlalchemy import func
            
            item = MenuItem.query.get(item_id)
            if not item:
                return None
            
            # Load model if not loaded
            if self.model is None:
                if not self.load_model():
                    if not self.train(db, item.provider_id):
                        return self._get_competitive_price(db, item)
            
            # Get item stats
            stats = db.session.query(
                func.count(OrderDetail.order_detail_id).label('order_count'),
                func.sum(OrderDetail.quantity).label('total_quantity')
            ).filter(
                OrderDetail.item_id == item_id
            ).first()
            
            order_count = stats.order_count if stats else 0
            
            # Define price range
            if price_range is None:
                min_price = item.price * 0.8
                max_price = item.price * 1.2
            else:
                min_price, max_price = price_range
            
            # Test different prices
            category_encoding = hash(item.category) % 100
            best_price = item.price
            best_revenue = 0
            
            test_prices = np.linspace(min_price, max_price, 20)
            
            for test_price in test_prices:
                features = [[test_price, category_encoding, order_count]]
                features_normalized = self.scaler.transform(features)
                
                predicted_quantity = max(0, self.model.predict(features_normalized)[0])
                predicted_revenue = test_price * predicted_quantity
                
                if predicted_revenue > best_revenue:
                    best_revenue = predicted_revenue
                    best_price = test_price
            
            return {
                'current_price': float(item.price),
                'suggested_price': float(round(best_price, 2)),
                'expected_quantity': float(round(best_revenue / best_price, 2)),
                'expected_revenue': float(round(best_revenue, 2)),
                'price_change_percent': float(round(((best_price - item.price) / item.price) * 100, 2))
            }
            
        except Exception as e:
            print(f"Error suggesting price: {e}")
            return self._get_competitive_price(db, item)
    
    def analyze_price_elasticity(self, db, provider_id):
        """Analyze price elasticity for all items"""
        try:
            from models.menu_item import MenuItem
            
            items = MenuItem.query.filter_by(
                provider_id=provider_id,
                availability_status=True
            ).all()
            
            results = []
            for item in items:
                suggestion = self.suggest_optimal_price(db, item.item_id)
                if suggestion:
                    results.append({
                        'item_id': item.item_id,
                        'item_name': item.name,
                        'category': item.category,
                        **suggestion
                    })
            
            return results
            
        except Exception as e:
            print(f"Error analyzing elasticity: {e}")
            return []
    
    def get_pricing_insights(self, db, provider_id):
        """Get pricing insights and recommendations"""
        try:
            from models.menu_item import MenuItem
            from models.order_detail import OrderDetail
            from sqlalchemy import func
            
            # Get items with performance metrics
            items = db.session.query(
                MenuItem.item_id,
                MenuItem.name,
                MenuItem.price,
                MenuItem.category,
                func.count(OrderDetail.order_detail_id).label('order_count'),
                func.sum(OrderDetail.quantity).label('total_quantity'),
                func.sum(OrderDetail.subtotal).label('total_revenue')
            ).join(OrderDetail).filter(
                MenuItem.provider_id == provider_id,
                MenuItem.availability_status == True
            ).group_by(
                MenuItem.item_id,
                MenuItem.name,
                MenuItem.price,
                MenuItem.category
            ).all()
            
            insights = {
                'underpriced': [],
                'overpriced': [],
                'optimal': []
            }
            
            for item in items:
                avg_revenue_per_order = item.total_revenue / item.order_count if item.order_count > 0 else 0
                
                # Simple heuristic
                if item.total_quantity > 50 and avg_revenue_per_order < item.price * 0.8:
                    insights['underpriced'].append({
                        'item_id': item.item_id,
                        'name': item.name,
                        'current_price': item.price,
                        'suggestion': 'Consider increasing price'
                    })
                elif item.total_quantity < 10 and avg_revenue_per_order > item.price * 1.2:
                    insights['overpriced'].append({
                        'item_id': item.item_id,
                        'name': item.name,
                        'current_price': item.price,
                        'suggestion': 'Consider decreasing price'
                    })
                else:
                    insights['optimal'].append({
                        'item_id': item.item_id,
                        'name': item.name,
                        'current_price': item.price
                    })
            
            return insights
            
        except Exception as e:
            print(f"Error getting insights: {e}")
            return {}
    
    def _get_competitive_price(self, db, item):
        """Fallback: Get competitive price based on category average"""
        try:
            from models.menu_item import MenuItem
            from sqlalchemy import func
            
            avg_price = db.session.query(
                func.avg(MenuItem.price)
            ).filter(
                MenuItem.category == item.category,
                MenuItem.availability_status == True,
                MenuItem.item_id != item.item_id
            ).scalar()
            
            if avg_price:
                return {
                    'current_price': float(item.price),
                    'suggested_price': float(round(avg_price, 2)),
                    'price_change_percent': float(round(((avg_price - item.price) / item.price) * 100, 2))
                }
            
            return None
            
        except Exception as e:
            print(f"Error getting competitive price: {e}")
            return None
    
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
