# Machine Learning Module Documentation

## Overview

The ML module adds intelligent features to the Canteen Management System using scikit-learn. It provides 6 major capabilities:

1. **Recommendation Engine** - Personalized menu suggestions
2. **Demand Forecaster** - Predict future order volumes
3. **Order Predictor** - Identify popular items by time
4. **Customer Segmentation** - Group users by behavior
5. **Price Optimizer** - Suggest optimal pricing
6. **Anomaly Detector** - Identify unusual patterns

## Installation

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- `scikit-learn==1.3.2` - Machine learning library
- `numpy==1.26.2` - Numerical computing

### 2. Train Models

After you have sufficient order data (recommended: 50+ completed orders):

```bash
python scripts/train_ml_models.py
```

To train and test:

```bash
python scripts/train_ml_models.py --test
```

## Features

### 1. Recommendation Engine

**Purpose**: Suggest menu items to users based on their order history and similar users' preferences.

**How it works**: Uses collaborative filtering with K-Nearest Neighbors to find similar users and recommend items they ordered.

**API Endpoints**:
- `GET /ml/recommendations?n=5` - Get N recommendations for current user
- `POST /ml/recommendations/train` - Train model (Admin only)

**Usage Example**:
```python
from ml.ml_manager import ml_manager

# Get recommendations for a user
recommendations = ml_manager.get_recommendations(user_id, db, n=5)
for item in recommendations:
    print(f"{item.name} - ₹{item.price}")
```

**Fallback**: If insufficient data, returns most popular items overall.

---

### 2. Demand Forecaster

**Purpose**: Predict how many orders a provider will receive in the coming days.

**How it works**: Uses Random Forest Regression with time-series features (day of week, previous 7 days data) to forecast demand.

**API Endpoints**:
- `GET /ml/demand/forecast?days=7` - Get forecast for next N days
- `POST /ml/demand/train` - Train model

**Usage Example**:
```python
# Get 7-day forecast
forecast = ml_manager.predict_demand(db, provider_id, days_ahead=7)
for day in forecast:
    print(f"{day['date']}: {day['predicted_orders']} orders")
```

**Fallback**: Returns average daily orders from last 30 days.

---

### 3. Order Predictor

**Purpose**: Predict which menu items will be popular at specific times/days.

**How it works**: Random Forest Classifier trained on time-based features to predict item popularity.

**API Endpoints**:
- `GET /ml/orders/popular?n=10` - Get top N predicted popular items
- `GET /ml/orders/popularity-by-time` - Get hourly popularity patterns

**Usage Example**:
```python
# Get popular items for today
popular = ml_manager.predict_popular_items(db, provider_id, date=None, top_n=10)

# Get hourly patterns
patterns = ml_manager.get_item_popularity_by_time(db, provider_id)
# Returns: {0: [...], 1: [...], ..., 23: [...]}
```

**Fallback**: Returns most ordered items overall.

---

### 4. Customer Segmentation

**Purpose**: Group customers into segments (Occasional, Regular, Premium, Frequent) based on ordering behavior.

**How it works**: K-Means clustering using RFM (Recency, Frequency, Monetary) analysis.

**API Endpoints**:
- `GET /ml/segments/my-segment` - Get current user's segment
- `GET /ml/segments/all` - Get all segments (Admin only)
- `GET /ml/segments/statistics` - Get segment statistics (Admin only)

**Usage Example**:
```python
# Get user's segment
segment = ml_manager.get_user_segment(db, user_id)
print(f"User is a {segment} customer")

# Get all segments (Admin)
segments = ml_manager.get_all_segments(db, company_name)
for segment_name, users in segments.items():
    print(f"{segment_name}: {len(users)} users")
```

**Segments**:
- **Occasional**: Low frequency, low spending
- **Regular**: Medium frequency, medium spending
- **Premium**: High spending per order
- **Frequent**: High order frequency

---

### 5. Price Optimizer

**Purpose**: Suggest optimal pricing for menu items to maximize revenue.

**How it works**: Linear Regression to model price-demand relationship and find revenue-maximizing price.

**API Endpoints**:
- `GET /ml/pricing/optimize/<item_id>` - Get price suggestion for item
- `GET /ml/pricing/elasticity` - Analyze all items
- `GET /ml/pricing/insights` - Get underpriced/overpriced items

**Usage Example**:
```python
# Get optimal price for an item
suggestion = ml_manager.suggest_optimal_price(db, item_id)
print(f"Current: ₹{suggestion['current_price']}")
print(f"Suggested: ₹{suggestion['suggested_price']}")
print(f"Expected revenue: ₹{suggestion['expected_revenue']}")

# Get pricing insights
insights = ml_manager.get_pricing_insights(db, provider_id)
print(f"Underpriced: {len(insights['underpriced'])} items")
print(f"Overpriced: {len(insights['overpriced'])} items")
```

**Fallback**: Returns category average price.

---

### 6. Anomaly Detector

**Purpose**: Identify unusual orders that may indicate fraud or errors.

**How it works**: Isolation Forest algorithm to detect outliers in order patterns.

**API Endpoints**:
- `GET /ml/anomalies/detect?days=7` - Detect anomalies
- `GET /ml/anomalies/check/<order_id>` - Check specific order
- `GET /ml/anomalies/statistics` - Get anomaly stats (Admin only)

**Usage Example**:
```python
# Detect recent anomalies
anomalies = ml_manager.detect_anomalies(db, lookback_days=7)
for anomaly in anomalies:
    print(f"Order {anomaly['token_number']}: {anomaly['reason']}")

# Check specific order
result = ml_manager.check_order_anomaly(db, order_id)
if result['is_anomaly']:
    print(f"Anomaly detected: {result['reason']}")
```

**Anomaly Indicators**:
- Unusually high/low order amount
- Unusual time of day
- Abnormal item count
- Pattern deviation

---

## Dashboard Integration

Get all ML insights for a user's dashboard:

```python
data = ml_manager.get_dashboard_data(
    db,
    user_id=current_user.user_id,
    role=current_user.role,
    provider_id=current_user.user_id if current_user.is_provider() else None,
    company_name=current_user.company_name
)
```

**Returns**:
- **For Users**: recommendations, segment
- **For Providers**: demand forecast, popular items, pricing insights, anomalies
- **For Admins**: all segments, segment statistics, anomaly statistics

---

## API Routes Summary

### Public Routes
- `GET /ml/health` - Check ML system status

### User Routes (Login Required)
- `GET /ml/recommendations` - Get recommendations
- `GET /ml/segments/my-segment` - Get user segment
- `GET /ml/anomalies/detect` - Get user's anomalies
- `GET /ml/dashboard` - Get ML dashboard data

### Provider Routes
- `GET /ml/demand/forecast` - Demand forecast
- `POST /ml/demand/train` - Train demand model
- `GET /ml/orders/popular` - Popular items prediction
- `GET /ml/orders/popularity-by-time` - Hourly patterns
- `GET /ml/pricing/optimize/<item_id>` - Price optimization
- `GET /ml/pricing/elasticity` - Price elasticity
- `GET /ml/pricing/insights` - Pricing insights
- `GET /ml/anomalies/detect` - Provider anomalies

### Admin Routes
- `POST /ml/recommendations/train` - Train recommendation model
- `GET /ml/segments/all` - All customer segments
- `GET /ml/segments/statistics` - Segment statistics
- `GET /ml/anomalies/statistics` - Anomaly statistics
- `POST /ml/train/all` - Train all models

---

## Model Files

Trained models are saved in `ml/models/`:
- `recommendation_model.pkl` - Recommendation engine
- `demand_model.pkl` - Demand forecaster
- `order_predictor.pkl` - Order predictor
- `segmentation_model.pkl` - Customer segmentation
- `price_model.pkl` - Price optimizer
- `anomaly_model.pkl` - Anomaly detector

---

## Error Handling

All ML functions include comprehensive error handling:
- **Insufficient Data**: Falls back to simple heuristics
- **Model Not Found**: Attempts to train, then uses fallback
- **Prediction Errors**: Returns safe default values
- **Database Errors**: Caught and logged

---

## Best Practices

1. **Data Requirements**:
   - Minimum: 10 completed orders
   - Recommended: 50+ completed orders
   - Optimal: 200+ completed orders

2. **Retraining**:
   - Retrain weekly for best results
   - Retrain after significant data changes
   - Use admin endpoint: `POST /ml/train/all`

3. **Performance**:
   - Models are cached in memory
   - First prediction may be slow (model loading)
   - Subsequent predictions are fast

4. **Monitoring**:
   - Check `/ml/health` endpoint
   - Monitor anomaly statistics
   - Review segment distributions

---

## Troubleshooting

### Models not training?
- Check if you have enough completed orders
- Verify database connection
- Check console for error messages

### Predictions seem wrong?
- Retrain models with fresh data
- Check if data distribution changed
- Verify order data quality

### Performance issues?
- Models load on first use (one-time delay)
- Consider pre-loading models at startup
- Check database query performance

---

## Future Enhancements

Potential additions:
- Deep learning for better recommendations
- Time-series forecasting with LSTM
- Real-time anomaly detection
- A/B testing for price optimization
- Sentiment analysis on order notes
- Image recognition for food items

---

## Technical Details

### Libraries Used
- **scikit-learn**: Core ML algorithms
- **numpy**: Numerical operations
- **pickle**: Model serialization

### Algorithms
- **KNN**: Collaborative filtering
- **Random Forest**: Regression & Classification
- **K-Means**: Clustering
- **Linear Regression**: Price modeling
- **Isolation Forest**: Anomaly detection

### Model Persistence
- Models saved as pickle files
- Automatic save after training
- Automatic load on first use

---

## Support

For issues or questions:
1. Check this documentation
2. Review error messages in console
3. Verify data requirements
4. Test with `python scripts/train_ml_models.py --test`

---

## License

Part of the Canteen Management System - MIT License
