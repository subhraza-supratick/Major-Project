# ML Module - Quick Start Guide

## 🚀 Getting Started in 5 Minutes

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs scikit-learn and numpy.

### Step 2: Verify Installation

```bash
python -c "import sklearn; print('scikit-learn version:', sklearn.__version__)"
```

Should output: `scikit-learn version: 1.3.2`

### Step 3: Check Your Data

```bash
python -c "from app import create_app; from models import db; from models.order import Order; app = create_app(); app.app_context().push(); print('Completed orders:', Order.query.filter_by(order_status='Completed').count())"
```

You need at least 10 completed orders (50+ recommended).

### Step 4: Train Models

```bash
python scripts/train_ml_models.py
```

This will train all 6 ML models. Takes 1-5 minutes depending on data size.

### Step 5: Test Features

```bash
python scripts/train_ml_models.py --test
```

This tests all ML features and shows sample outputs.

### Step 6: Use in Your App

The ML features are now available! Access them via:

**API Endpoints**:
```bash
# Get recommendations
curl http://localhost:5000/ml/recommendations

# Check ML system health
curl http://localhost:5000/ml/health
```

**In Python Code**:
```python
from ml.ml_manager import ml_manager

# Get recommendations
recommendations = ml_manager.get_recommendations(user_id, db, n=5)

# Predict demand
forecast = ml_manager.predict_demand(db, provider_id, days_ahead=7)

# Get user segment
segment = ml_manager.get_user_segment(db, user_id)
```

---

## 📊 What Each Feature Does

### 1. Recommendations (For Users)
Shows personalized menu items based on order history.
```python
recommendations = ml_manager.get_recommendations(user_id, db, n=5)
```

### 2. Demand Forecast (For Providers)
Predicts order volume for next 7 days.
```python
forecast = ml_manager.predict_demand(db, provider_id, days_ahead=7)
```

### 3. Popular Items (For Providers)
Predicts which items will be popular today.
```python
popular = ml_manager.predict_popular_items(db, provider_id, top_n=10)
```

### 4. Customer Segments (For Admins)
Groups customers: Occasional, Regular, Premium, Frequent.
```python
segments = ml_manager.get_all_segments(db, company_name)
```

### 5. Price Optimization (For Providers)
Suggests optimal pricing for menu items.
```python
suggestion = ml_manager.suggest_optimal_price(db, item_id)
```

### 6. Anomaly Detection (For All)
Identifies unusual orders.
```python
anomalies = ml_manager.detect_anomalies(db, lookback_days=7)
```

---

## 🔧 Common Tasks

### Retrain Models
```bash
python scripts/train_ml_models.py
```

### Get Dashboard Data
```python
data = ml_manager.get_dashboard_data(
    db, 
    user_id, 
    role, 
    provider_id, 
    company_name
)
```

### Check ML System Status
```bash
curl http://localhost:5000/ml/health
```

---

## 📁 File Structure

```
ml/
├── __init__.py                    # Module exports
├── ml_manager.py                  # Central manager (USE THIS!)
├── recommendation_engine.py       # Recommendations
├── demand_forecaster.py          # Demand forecasting
├── order_predictor.py            # Order prediction
├── customer_segmentation.py      # Customer segments
├── price_optimizer.py            # Price optimization
├── anomaly_detector.py           # Anomaly detection
├── models/                       # Trained models (auto-created)
│   ├── recommendation_model.pkl
│   ├── demand_model.pkl
│   ├── order_predictor.pkl
│   ├── segmentation_model.pkl
│   ├── price_model.pkl
│   └── anomaly_model.pkl
├── data/                         # Data cache (auto-created)
├── README.md                     # Full documentation
├── INTEGRATION_EXAMPLES.py       # Code examples
└── QUICK_START.md               # This file
```

---

## 🎯 Integration Checklist

- [x] Install dependencies (`pip install -r requirements.txt`)
- [x] Train models (`python scripts/train_ml_models.py`)
- [ ] Add recommendations to user dashboard
- [ ] Add demand forecast to provider dashboard
- [ ] Add customer segments to admin dashboard
- [ ] Add price optimization to menu management
- [ ] Set up weekly model retraining (cron job)

---

## 💡 Tips

1. **Start Simple**: Begin with recommendations on user dashboard
2. **Retrain Weekly**: Set up a cron job to retrain models
3. **Monitor Performance**: Check `/ml/health` endpoint regularly
4. **Handle Errors**: All functions have fallbacks for insufficient data
5. **Test First**: Use `--test` flag to verify everything works

---

## 🐛 Troubleshooting

### "Not enough data to train"
- Need at least 10 completed orders
- Models will use fallback methods until retrained

### "Module not found: sklearn"
- Run: `pip install scikit-learn numpy`

### "Models not loading"
- Train first: `python scripts/train_ml_models.py`
- Check `ml/models/` directory exists

### "Predictions seem wrong"
- Retrain with fresh data
- Check if you have enough orders (50+ recommended)

---

## 📚 Next Steps

1. Read full documentation: `ml/README.md`
2. Check integration examples: `ml/INTEGRATION_EXAMPLES.py`
3. Customize for your needs
4. Add visualizations (charts, graphs)
5. Set up monitoring and alerts

---

## 🎉 You're Ready!

The ML system is now integrated into your canteen management system. All features are production-ready with error handling and fallbacks.

**Need Help?**
- Check `ml/README.md` for detailed docs
- Review `ml/INTEGRATION_EXAMPLES.py` for code samples
- Test with: `python scripts/train_ml_models.py --test`

Happy coding! 🚀
