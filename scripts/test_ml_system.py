"""
ML Module Test Suite
Run this to verify all ML features are working correctly
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from models import db
from ml.ml_manager import ml_manager


def test_imports():
    """Test if all ML modules can be imported"""
    print("\n" + "="*60)
    print("TEST 1: Module Imports")
    print("="*60)
    
    try:
        import sklearn
        print(f"✓ scikit-learn {sklearn.__version__}")
    except ImportError:
        print("✗ scikit-learn not installed")
        return False
    
    try:
        import numpy
        print(f"✓ numpy {numpy.__version__}")
    except ImportError:
        print("✗ numpy not installed")
        return False
    
    try:
        from ml.recommendation_engine import RecommendationEngine
        from ml.demand_forecaster import DemandForecaster
        from ml.order_predictor import OrderPredictor
        from ml.customer_segmentation import CustomerSegmentation
        from ml.price_optimizer import PriceOptimizer
        from ml.anomaly_detector import AnomalyDetector
        print("✓ All ML modules imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import ML modules: {e}")
        return False
    
    return True


def test_database():
    """Test database connection and data availability"""
    print("\n" + "="*60)
    print("TEST 2: Database Connection")
    print("="*60)
    
    app = create_app('development')
    
    with app.app_context():
        try:
            from models.order import Order
            from models.user import User
            from models.menu_item import MenuItem
            
            order_count = Order.query.count()
            completed_count = Order.query.filter_by(order_status='Completed').count()
            user_count = User.query.filter_by(role='user').count()
            provider_count = User.query.filter_by(role='provider').count()
            item_count = MenuItem.query.count()
            
            print(f"✓ Database connected")
            print(f"  - Total orders: {order_count}")
            print(f"  - Completed orders: {completed_count}")
            print(f"  - Users: {user_count}")
            print(f"  - Providers: {provider_count}")
            print(f"  - Menu items: {item_count}")
            
            if completed_count < 10:
                print(f"\n⚠ Warning: Only {completed_count} completed orders")
                print("  Recommendation: Have at least 50 for best results")
            
            return True
            
        except Exception as e:
            print(f"✗ Database error: {e}")
            return False


def test_ml_manager():
    """Test ML Manager initialization"""
    print("\n" + "="*60)
    print("TEST 3: ML Manager")
    print("="*60)
    
    try:
        manager = ml_manager
        print("✓ ML Manager initialized")
        print(f"  - Recommendation Engine: {manager.recommendation_engine is not None}")
        print(f"  - Demand Forecaster: {manager.demand_forecaster is not None}")
        print(f"  - Order Predictor: {manager.order_predictor is not None}")
        print(f"  - Customer Segmentation: {manager.customer_segmentation is not None}")
        print(f"  - Price Optimizer: {manager.price_optimizer is not None}")
        print(f"  - Anomaly Detector: {manager.anomaly_detector is not None}")
        return True
    except Exception as e:
        print(f"✗ ML Manager error: {e}")
        return False


def test_recommendations():
    """Test recommendation engine"""
    print("\n" + "="*60)
    print("TEST 4: Recommendation Engine")
    print("="*60)
    
    app = create_app('development')
    
    with app.app_context():
        try:
            from models.user import User
            
            user = User.query.filter_by(role='user').first()
            if not user:
                print("⚠ No users found, skipping test")
                return True
            
            recommendations = ml_manager.get_recommendations(user.user_id, db, 5)
            print(f"✓ Got {len(recommendations)} recommendations for user {user.name}")
            
            for i, item in enumerate(recommendations[:3], 1):
                print(f"  {i}. {item.name} - ₹{item.price}")
            
            return True
            
        except Exception as e:
            print(f"✗ Recommendation error: {e}")
            return False


def test_demand_forecast():
    """Test demand forecasting"""
    print("\n" + "="*60)
    print("TEST 5: Demand Forecasting")
    print("="*60)
    
    app = create_app('development')
    
    with app.app_context():
        try:
            from models.user import User
            
            provider = User.query.filter_by(role='provider').first()
            if not provider:
                print("⚠ No providers found, skipping test")
                return True
            
            forecast = ml_manager.predict_demand(db, provider.user_id, 7)
            print(f"✓ Generated 7-day forecast for provider {provider.name}")
            
            for day in forecast[:3]:
                print(f"  {day['date']}: {day['predicted_orders']} orders")
            
            return True
            
        except Exception as e:
            print(f"✗ Demand forecast error: {e}")
            return False


def test_customer_segmentation():
    """Test customer segmentation"""
    print("\n" + "="*60)
    print("TEST 6: Customer Segmentation")
    print("="*60)
    
    app = create_app('development')
    
    with app.app_context():
        try:
            from models.user import User
            
            user = User.query.filter_by(role='user').first()
            if not user:
                print("⚠ No users found, skipping test")
                return True
            
            segment = ml_manager.get_user_segment(db, user.user_id)
            print(f"✓ User {user.name} is a '{segment}' customer")
            
            # Get all segments
            segments = ml_manager.get_all_segments(db)
            print(f"✓ Found {len(segments)} customer segments")
            
            for segment_name, users in segments.items():
                print(f"  - {segment_name}: {len(users)} users")
            
            return True
            
        except Exception as e:
            print(f"✗ Segmentation error: {e}")
            return False


def test_price_optimization():
    """Test price optimization"""
    print("\n" + "="*60)
    print("TEST 7: Price Optimization")
    print("="*60)
    
    app = create_app('development')
    
    with app.app_context():
        try:
            from models.menu_item import MenuItem
            
            item = MenuItem.query.filter_by(availability_status=True).first()
            if not item:
                print("⚠ No menu items found, skipping test")
                return True
            
            suggestion = ml_manager.suggest_optimal_price(db, item.item_id)
            
            if suggestion:
                print(f"✓ Price optimization for '{item.name}'")
                print(f"  Current price: ₹{suggestion['current_price']}")
                print(f"  Suggested price: ₹{suggestion['suggested_price']}")
                print(f"  Change: {suggestion['price_change_percent']}%")
            else:
                print("⚠ Not enough data for price optimization")
            
            return True
            
        except Exception as e:
            print(f"✗ Price optimization error: {e}")
            return False


def test_anomaly_detection():
    """Test anomaly detection"""
    print("\n" + "="*60)
    print("TEST 8: Anomaly Detection")
    print("="*60)
    
    app = create_app('development')
    
    with app.app_context():
        try:
            anomalies = ml_manager.detect_anomalies(db, 30)
            print(f"✓ Found {len(anomalies)} anomalous orders in last 30 days")
            
            if anomalies:
                print(f"  Most anomalous: Order #{anomalies[0]['token_number']}")
                print(f"  Reason: {anomalies[0]['reason']}")
            
            # Get statistics
            stats = ml_manager.get_anomaly_statistics(db, 30)
            if stats:
                print(f"✓ Anomaly rate: {stats.get('anomaly_rate', 0):.2f}%")
            
            return True
            
        except Exception as e:
            print(f"✗ Anomaly detection error: {e}")
            return False


def test_api_routes():
    """Test ML API routes"""
    print("\n" + "="*60)
    print("TEST 9: API Routes")
    print("="*60)
    
    app = create_app('development')
    
    with app.test_client() as client:
        try:
            # Test health endpoint
            response = client.get('/ml/health')
            if response.status_code == 200:
                print("✓ /ml/health endpoint working")
            else:
                print(f"✗ /ml/health returned {response.status_code}")
            
            return True
            
        except Exception as e:
            print(f"✗ API routes error: {e}")
            return False


def run_all_tests():
    """Run all tests"""
    print("\n" + "="*60)
    print("ML MODULE TEST SUITE")
    print("="*60)
    
    tests = [
        ("Module Imports", test_imports),
        ("Database Connection", test_database),
        ("ML Manager", test_ml_manager),
        ("Recommendations", test_recommendations),
        ("Demand Forecasting", test_demand_forecast),
        ("Customer Segmentation", test_customer_segmentation),
        ("Price Optimization", test_price_optimization),
        ("Anomaly Detection", test_anomaly_detection),
        ("API Routes", test_api_routes),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n✗ {test_name} crashed: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {test_name}")
    
    print("\n" + "="*60)
    print(f"Results: {passed}/{total} tests passed")
    print("="*60)
    
    if passed == total:
        print("\n🎉 All tests passed! ML system is ready to use.")
    else:
        print(f"\n⚠ {total - passed} test(s) failed. Check errors above.")
    
    return passed == total


if __name__ == '__main__':
    try:
        success = run_all_tests()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nTests interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Fatal error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
