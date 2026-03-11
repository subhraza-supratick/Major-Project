"""
ML Manager - Central interface for all ML operations
"""
from ml.recommendation_engine import RecommendationEngine
from ml.demand_forecaster import DemandForecaster
from ml.order_predictor import OrderPredictor
from ml.customer_segmentation import CustomerSegmentation
from ml.price_optimizer import PriceOptimizer
from ml.anomaly_detector import AnomalyDetector


class MLManager:
    """Centralized manager for all ML operations"""
    
    def __init__(self):
        self.recommendation_engine = RecommendationEngine()
        self.demand_forecaster = DemandForecaster()
        self.order_predictor = OrderPredictor()
        self.customer_segmentation = CustomerSegmentation()
        self.price_optimizer = PriceOptimizer()
        self.anomaly_detector = AnomalyDetector()
    
    # Recommendation Engine Methods
    def get_recommendations(self, user_id, db, n=5):
        """Get personalized recommendations for a user"""
        try:
            return self.recommendation_engine.get_recommendations(user_id, db, n)
        except Exception as e:
            print(f"Error in get_recommendations: {e}")
            return []
    
    def train_recommendation_model(self, db):
        """Train the recommendation model"""
        try:
            return self.recommendation_engine.train(db)
        except Exception as e:
            print(f"Error training recommendation model: {e}")
            return False
    
    # Demand Forecasting Methods
    def predict_demand(self, db, provider_id, days_ahead=7):
        """Predict demand for a provider"""
        try:
            return self.demand_forecaster.predict_demand(db, provider_id, days_ahead)
        except Exception as e:
            print(f"Error predicting demand: {e}")
            return []
    
    def train_demand_model(self, db, provider_id=None):
        """Train the demand forecasting model"""
        try:
            return self.demand_forecaster.train(db, provider_id)
        except Exception as e:
            print(f"Error training demand model: {e}")
            return False
    
    # Order Prediction Methods
    def predict_popular_items(self, db, provider_id, date=None, top_n=10):
        """Predict popular items for a date"""
        try:
            return self.order_predictor.predict_popular_items(db, provider_id, date, top_n)
        except Exception as e:
            print(f"Error predicting popular items: {e}")
            return []
    
    def get_item_popularity_by_time(self, db, provider_id):
        """Get item popularity patterns by time"""
        try:
            return self.order_predictor.get_item_popularity_by_time(db, provider_id)
        except Exception as e:
            print(f"Error getting popularity by time: {e}")
            return {}
    
    def train_order_predictor(self, db, provider_id=None):
        """Train the order prediction model"""
        try:
            return self.order_predictor.train(db, provider_id)
        except Exception as e:
            print(f"Error training order predictor: {e}")
            return False
    
    # Customer Segmentation Methods
    def get_user_segment(self, db, user_id):
        """Get segment for a user"""
        try:
            return self.customer_segmentation.get_user_segment(db, user_id)
        except Exception as e:
            print(f"Error getting user segment: {e}")
            return 'Unknown'
    
    def get_all_segments(self, db, company_name=None):
        """Get all customer segments"""
        try:
            return self.customer_segmentation.get_all_segments(db, company_name)
        except Exception as e:
            print(f"Error getting segments: {e}")
            return {}
    
    def get_segment_statistics(self, db, company_name=None):
        """Get segment statistics"""
        try:
            return self.customer_segmentation.get_segment_statistics(db, company_name)
        except Exception as e:
            print(f"Error getting segment statistics: {e}")
            return {}
    
    def train_segmentation_model(self, db, company_name=None):
        """Train the segmentation model"""
        try:
            return self.customer_segmentation.train(db, company_name)
        except Exception as e:
            print(f"Error training segmentation model: {e}")
            return False
    
    # Price Optimization Methods
    def suggest_optimal_price(self, db, item_id, price_range=None):
        """Suggest optimal price for an item"""
        try:
            return self.price_optimizer.suggest_optimal_price(db, item_id, price_range)
        except Exception as e:
            print(f"Error suggesting price: {e}")
            return None
    
    def analyze_price_elasticity(self, db, provider_id):
        """Analyze price elasticity"""
        try:
            return self.price_optimizer.analyze_price_elasticity(db, provider_id)
        except Exception as e:
            print(f"Error analyzing elasticity: {e}")
            return []
    
    def get_pricing_insights(self, db, provider_id):
        """Get pricing insights"""
        try:
            return self.price_optimizer.get_pricing_insights(db, provider_id)
        except Exception as e:
            print(f"Error getting pricing insights: {e}")
            return {}
    
    def train_price_model(self, db, provider_id=None):
        """Train the price optimization model"""
        try:
            return self.price_optimizer.train(db, provider_id)
        except Exception as e:
            print(f"Error training price model: {e}")
            return False
    
    # Anomaly Detection Methods
    def detect_anomalies(self, db, lookback_days=7):
        """Detect anomalous orders"""
        try:
            return self.anomaly_detector.detect_anomalies(db, lookback_days)
        except Exception as e:
            print(f"Error detecting anomalies: {e}")
            return []
    
    def check_order_anomaly(self, db, order_id):
        """Check if an order is anomalous"""
        try:
            return self.anomaly_detector.check_order_anomaly(db, order_id)
        except Exception as e:
            print(f"Error checking order: {e}")
            return None
    
    def get_user_anomalies(self, db, user_id, lookback_days=30):
        """Get anomalies for a user"""
        try:
            return self.anomaly_detector.get_user_anomalies(db, user_id, lookback_days)
        except Exception as e:
            print(f"Error getting user anomalies: {e}")
            return []
    
    def get_provider_anomalies(self, db, provider_id, lookback_days=7):
        """Get anomalies for a provider"""
        try:
            return self.anomaly_detector.get_provider_anomalies(db, provider_id, lookback_days)
        except Exception as e:
            print(f"Error getting provider anomalies: {e}")
            return []
    
    def get_anomaly_statistics(self, db, lookback_days=30):
        """Get anomaly statistics"""
        try:
            return self.anomaly_detector.get_anomaly_statistics(db, lookback_days)
        except Exception as e:
            print(f"Error getting anomaly statistics: {e}")
            return {}
    
    def train_anomaly_detector(self, db):
        """Train the anomaly detection model"""
        try:
            return self.anomaly_detector.train(db)
        except Exception as e:
            print(f"Error training anomaly detector: {e}")
            return False
    
    # Batch Training
    def train_all_models(self, db, provider_id=None, company_name=None):
        """Train all ML models at once"""
        results = {
            'recommendation': False,
            'demand': False,
            'order_predictor': False,
            'segmentation': False,
            'price': False,
            'anomaly': False
        }
        
        try:
            print("Training recommendation model...")
            results['recommendation'] = self.train_recommendation_model(db)
            
            print("Training demand forecasting model...")
            results['demand'] = self.train_demand_model(db, provider_id)
            
            print("Training order prediction model...")
            results['order_predictor'] = self.train_order_predictor(db, provider_id)
            
            print("Training customer segmentation model...")
            results['segmentation'] = self.train_segmentation_model(db, company_name)
            
            print("Training price optimization model...")
            results['price'] = self.train_price_model(db, provider_id)
            
            print("Training anomaly detection model...")
            results['anomaly'] = self.train_anomaly_detector(db)
            
            print("\nTraining Results:")
            for model, success in results.items():
                status = "✓ Success" if success else "✗ Failed"
                print(f"  {model}: {status}")
            
            return results
            
        except Exception as e:
            print(f"Error in batch training: {e}")
            return results
    
    # Dashboard Data
    def get_dashboard_data(self, db, user_id, role, provider_id=None, company_name=None):
        """Get ML insights for dashboard"""
        data = {}
        
        try:
            if role == 'user':
                # Employee dashboard
                data['recommendations'] = self.get_recommendations(user_id, db, 5)
                data['segment'] = self.get_user_segment(db, user_id)
                
            elif role == 'provider':
                # Provider dashboard
                data['demand_forecast'] = self.predict_demand(db, provider_id, 7)
                data['popular_items'] = self.predict_popular_items(db, provider_id, None, 10)
                data['pricing_insights'] = self.get_pricing_insights(db, provider_id)
                data['anomalies'] = self.get_provider_anomalies(db, provider_id, 7)
                data['popularity_by_time'] = self.get_item_popularity_by_time(db, provider_id)
                
            elif role == 'admin':
                # Admin dashboard
                data['segments'] = self.get_all_segments(db, company_name)
                data['segment_stats'] = self.get_segment_statistics(db, company_name)
                data['anomaly_stats'] = self.get_anomaly_statistics(db, 30)
                data['recent_anomalies'] = self.detect_anomalies(db, 7)
            
            return data
            
        except Exception as e:
            print(f"Error getting dashboard data: {e}")
            return data


# Global ML Manager instance
ml_manager = MLManager()
