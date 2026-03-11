from app import create_app
from models import db
from models.user import User
from ml.ml_manager import ml_manager

app = create_app('development')
app.app_context().push()

# Get provider
provider = User.query.filter_by(role='provider').first()
print(f"Testing ML for provider: {provider.name} (ID: {provider.user_id})")

# Test each ML feature
print("\n1. Testing Demand Forecast...")
try:
    forecast = ml_manager.predict_demand(db, provider.user_id, days=7)
    print(f"   Result: {len(forecast) if forecast else 0} days forecasted")
    if forecast:
        print(f"   Sample: {forecast[0]}")
except Exception as e:
    print(f"   Error: {e}")

print("\n2. Testing Popular Items...")
try:
    items = ml_manager.predict_popular_items(db, provider.user_id, None, top_n=5)
    print(f"   Result: {len(items) if items else 0} items")
    if items:
        print(f"   Sample: {items[0].name}")
except Exception as e:
    print(f"   Error: {e}")

print("\n3. Testing Pricing Insights...")
try:
    insights = ml_manager.get_pricing_insights(db, provider.user_id)
    print(f"   Result: {insights}")
except Exception as e:
    print(f"   Error: {e}")

print("\n4. Testing Anomalies...")
try:
    anomalies = ml_manager.get_provider_anomalies(db, provider.user_id, days=7)
    print(f"   Result: {len(anomalies) if anomalies else 0} anomalies")
except Exception as e:
    print(f"   Error: {e}")

print("\nTest complete!")
