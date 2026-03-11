"""
Initialize and train ML models
Run this script after you have sufficient order data
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from models import db
from ml.ml_manager import ml_manager


def train_models():
    """Train all ML models"""
    print("=" * 60)
    print("ML Model Training Script")
    print("=" * 60)
    
    # Create app context
    app = create_app('development')
    
    with app.app_context():
        print("\nChecking database...")
        
        # Check if we have enough data
        from models.order import Order
        order_count = Order.query.filter_by(order_status='Completed').count()
        
        print(f"Found {order_count} completed orders")
        
        if order_count < 10:
            print("\n⚠ Warning: Not enough order data to train models effectively")
            print("  Recommendation: Have at least 50+ completed orders for best results")
            
            response = input("\nContinue anyway? (y/n): ")
            if response.lower() != 'y':
                print("Training cancelled")
                return
        
        print("\n" + "=" * 60)
        print("Starting Model Training")
        print("=" * 60)
        
        # Train all models
        results = ml_manager.train_all_models(db)
        
        print("\n" + "=" * 60)
        print("Training Complete!")
        print("=" * 60)
        
        # Summary
        success_count = sum(1 for v in results.values() if v)
        total_count = len(results)
        
        print(f"\nSuccessfully trained: {success_count}/{total_count} models")
        
        if success_count == total_count:
            print("\n✓ All models trained successfully!")
            print("\nYou can now use ML features in your application:")
            print("  - Personalized recommendations for users")
            print("  - Demand forecasting for providers")
            print("  - Popular item predictions")
            print("  - Customer segmentation")
            print("  - Price optimization")
            print("  - Anomaly detection")
        else:
            print("\n⚠ Some models failed to train")
            print("  This is normal if you don't have enough data yet")
            print("  Models will use fallback methods until retrained")
        
        print("\n" + "=" * 60)


def test_ml_features():
    """Test ML features with sample data"""
    print("\n" + "=" * 60)
    print("Testing ML Features")
    print("=" * 60)
    
    app = create_app('development')
    
    with app.app_context():
        from models.user import User
        from models.order import Order
        
        # Get a sample user
        user = User.query.filter_by(role='user').first()
        if not user:
            print("\n⚠ No users found in database")
            return
        
        print(f"\nTesting with user: {user.name} (ID: {user.user_id})")
        
        # Test recommendations
        print("\n1. Testing Recommendations...")
        try:
            recommendations = ml_manager.get_recommendations(user.user_id, db, 5)
            print(f"   ✓ Got {len(recommendations)} recommendations")
            for item in recommendations[:3]:
                print(f"     - {item.name} (₹{item.price})")
        except Exception as e:
            print(f"   ✗ Error: {e}")
        
        # Test user segment
        print("\n2. Testing Customer Segmentation...")
        try:
            segment = ml_manager.get_user_segment(db, user.user_id)
            print(f"   ✓ User segment: {segment}")
        except Exception as e:
            print(f"   ✗ Error: {e}")
        
        # Test provider features
        provider = User.query.filter_by(role='provider').first()
        if provider:
            print(f"\nTesting with provider: {provider.name} (ID: {provider.user_id})")
            
            # Test demand forecast
            print("\n3. Testing Demand Forecasting...")
            try:
                forecast = ml_manager.predict_demand(db, provider.user_id, 7)
                print(f"   ✓ Got {len(forecast)} day forecast")
                if forecast:
                    print(f"     Next day prediction: {forecast[0]['predicted_orders']} orders")
            except Exception as e:
                print(f"   ✗ Error: {e}")
            
            # Test popular items
            print("\n4. Testing Order Prediction...")
            try:
                popular = ml_manager.predict_popular_items(db, provider.user_id, None, 5)
                print(f"   ✓ Got {len(popular)} popular items")
                for item in popular[:3]:
                    print(f"     - {item.name}")
            except Exception as e:
                print(f"   ✗ Error: {e}")
            
            # Test pricing insights
            print("\n5. Testing Price Optimization...")
            try:
                insights = ml_manager.get_pricing_insights(db, provider.user_id)
                print(f"   ✓ Pricing insights generated")
                if insights:
                    print(f"     Underpriced items: {len(insights.get('underpriced', []))}")
                    print(f"     Overpriced items: {len(insights.get('overpriced', []))}")
                    print(f"     Optimal items: {len(insights.get('optimal', []))}")
            except Exception as e:
                print(f"   ✗ Error: {e}")
        
        # Test anomaly detection
        print("\n6. Testing Anomaly Detection...")
        try:
            anomalies = ml_manager.detect_anomalies(db, 30)
            print(f"   ✓ Found {len(anomalies)} anomalous orders")
            if anomalies:
                print(f"     Most anomalous: Order #{anomalies[0]['token_number']}")
        except Exception as e:
            print(f"   ✗ Error: {e}")
        
        print("\n" + "=" * 60)
        print("Testing Complete!")
        print("=" * 60)


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='ML Model Training Script')
    parser.add_argument('--test', action='store_true', help='Test ML features after training')
    args = parser.parse_args()
    
    try:
        train_models()
        
        if args.test:
            test_ml_features()
        
    except KeyboardInterrupt:
        print("\n\nTraining interrupted by user")
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
