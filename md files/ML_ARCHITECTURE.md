# ML System Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                    CANTEEN MANAGEMENT SYSTEM                         │
│                         (Flask Application)                          │
└─────────────────────────────────────────────────────────────────────┘
                                  │
                                  │
                    ┌─────────────┴─────────────┐
                    │                           │
                    ▼                           ▼
        ┌───────────────────┐       ┌──────────────────┐
        │   Web Interface   │       │   API Endpoints  │
        │   (Templates)     │       │   (/ml/*)        │
        └───────────────────┘       └──────────────────┘
                    │                           │
                    └─────────────┬─────────────┘
                                  │
                                  ▼
                    ┌─────────────────────────┐
                    │      ML Manager         │
                    │   (ml_manager.py)       │
                    │  Central Coordinator    │
                    └─────────────────────────┘
                                  │
                ┌─────────────────┼─────────────────┐
                │                 │                 │
                ▼                 ▼                 ▼
    ┌──────────────────┐ ┌──────────────┐ ┌──────────────────┐
    │ Recommendation   │ │   Demand     │ │     Order        │
    │    Engine        │ │  Forecaster  │ │   Predictor      │
    │  (KNN-based)     │ │ (Random      │ │  (Random Forest  │
    │                  │ │  Forest)     │ │   Classifier)    │
    └──────────────────┘ └──────────────┘ └──────────────────┘
                │                 │                 │
                ▼                 ▼                 ▼
    ┌──────────────────┐ ┌──────────────┐ ┌──────────────────┐
    │   Customer       │ │    Price     │ │    Anomaly       │
    │  Segmentation    │ │  Optimizer   │ │    Detector      │
    │  (K-Means)       │ │  (Linear     │ │  (Isolation      │
    │                  │ │  Regression) │ │   Forest)        │
    └──────────────────┘ └──────────────┘ └──────────────────┘
                │                 │                 │
                └─────────────────┼─────────────────┘
                                  │
                                  ▼
                    ┌─────────────────────────┐
                    │      Database           │
                    │   (SQLite/PostgreSQL)   │
                    │  - Orders               │
                    │  - Users                │
                    │  - Menu Items           │
                    └─────────────────────────┘
```

## Data Flow

### 1. Recommendation Flow
```
User Login
    │
    ▼
Dashboard Request
    │
    ▼
ML Manager.get_recommendations(user_id)
    │
    ▼
Recommendation Engine
    │
    ├─→ Load/Train Model
    │
    ├─→ Get User Order History
    │
    ├─→ Find Similar Users (KNN)
    │
    ├─→ Get Items Ordered by Similar Users
    │
    └─→ Return Top N Items
    │
    ▼
Display on Dashboard
```

### 2. Demand Forecast Flow
```
Provider Dashboard
    │
    ▼
ML Manager.predict_demand(provider_id, days=7)
    │
    ▼
Demand Forecaster
    │
    ├─→ Load/Train Model
    │
    ├─→ Get Historical Order Data
    │
    ├─→ Extract Time Features
    │
    ├─→ Predict Next 7 Days (Random Forest)
    │
    └─→ Return Forecast Array
    │
    ▼
Display Chart/Table
```

### 3. Price Optimization Flow
```
Menu Management
    │
    ▼
ML Manager.suggest_optimal_price(item_id)
    │
    ▼
Price Optimizer
    │
    ├─→ Load/Train Model
    │
    ├─→ Get Item Sales History
    │
    ├─→ Test Different Prices
    │
    ├─→ Calculate Expected Revenue
    │
    └─→ Return Optimal Price
    │
    ▼
Show Suggestion to Provider
```

## Component Details

### ML Manager (Central Hub)
```
ml_manager.py
├── Manages all 6 ML modules
├── Provides unified API
├── Handles errors gracefully
├── Coordinates training
└── Returns dashboard data
```

### Individual ML Modules
```
Each module has:
├── prepare_data()      - Extract features from database
├── train()             - Train the ML model
├── predict/analyze()   - Make predictions
├── save_model()        - Persist to disk
├── load_model()        - Load from disk
└── fallback methods    - Handle insufficient data
```

## API Architecture

```
/ml/
├── /recommendations
│   ├── GET  /                    → Get recommendations
│   └── POST /train               → Train model
│
├── /demand
│   ├── GET  /forecast            → Get forecast
│   └── POST /train               → Train model
│
├── /orders
│   ├── GET  /popular             → Popular items
│   └── GET  /popularity-by-time  → Hourly patterns
│
├── /segments
│   ├── GET  /my-segment          → User's segment
│   ├── GET  /all                 → All segments
│   └── GET  /statistics          → Segment stats
│
├── /pricing
│   ├── GET  /optimize/:id        → Price suggestion
│   ├── GET  /elasticity          → Elasticity analysis
│   └── GET  /insights            → Pricing insights
│
├── /anomalies
│   ├── GET  /detect              → Detect anomalies
│   ├── GET  /check/:id           → Check order
│   └── GET  /statistics          → Anomaly stats
│
├── /dashboard                     → All ML insights
├── /train/all                     → Train all models
└── /health                        → System status
```

## Model Training Pipeline

```
1. Data Collection
   ├── Query database for orders
   ├── Filter completed orders
   └── Extract relevant features

2. Feature Engineering
   ├── Time-based features (hour, day, month)
   ├── User behavior features (frequency, recency)
   ├── Item features (price, category)
   └── Aggregate statistics

3. Model Training
   ├── Split data (if needed)
   ├── Normalize features
   ├── Train algorithm
   └── Validate results

4. Model Persistence
   ├── Serialize with pickle
   ├── Save to ml/models/
   └── Include metadata

5. Deployment
   ├── Load on first use
   ├── Cache in memory
   └── Serve predictions
```

## Integration Points

### User Dashboard
```
templates/user/dashboard.html
    │
    ├─→ Recommendations Section
    │   └─→ ml_manager.get_recommendations()
    │
    └─→ User Segment Badge
        └─→ ml_manager.get_user_segment()
```

### Provider Dashboard
```
templates/provider/dashboard.html
    │
    ├─→ Demand Forecast Chart
    │   └─→ ml_manager.predict_demand()
    │
    ├─→ Popular Items Today
    │   └─→ ml_manager.predict_popular_items()
    │
    ├─→ Pricing Insights
    │   └─→ ml_manager.get_pricing_insights()
    │
    └─→ Anomaly Alerts
        └─→ ml_manager.get_provider_anomalies()
```

### Admin Dashboard
```
templates/admin/dashboard.html
    │
    ├─→ Customer Segments
    │   └─→ ml_manager.get_all_segments()
    │
    ├─→ Segment Statistics
    │   └─→ ml_manager.get_segment_statistics()
    │
    └─→ Anomaly Overview
        └─→ ml_manager.get_anomaly_statistics()
```

## Error Handling Strategy

```
Every ML Function:
    │
    ├─→ Try to load existing model
    │   ├─→ Success: Use model
    │   └─→ Fail: Try to train
    │
    ├─→ Try to train model
    │   ├─→ Success: Use new model
    │   └─→ Fail: Use fallback
    │
    └─→ Fallback methods
        ├─→ Popular items
        ├─→ Average values
        ├─→ Simple heuristics
        └─→ Empty results (safe)
```

## Performance Optimization

```
1. Model Caching
   ├── Load once on first use
   ├── Keep in memory
   └── Reuse for all predictions

2. Database Queries
   ├── Use indexes
   ├── Filter early
   ├── Limit results
   └── Cache when possible

3. Prediction Speed
   ├── Pre-computed features
   ├── Batch predictions
   └── Async where possible
```

## Deployment Checklist

```
□ Install dependencies (pip install -r requirements.txt)
□ Train initial models (python scripts/train_ml_models.py)
□ Test system (python scripts/test_ml_system.py)
□ Verify API endpoints (curl /ml/health)
□ Integrate into dashboards
□ Set up weekly retraining (cron job)
□ Monitor performance
□ Document customizations
```

## Monitoring & Maintenance

```
Daily:
├── Check /ml/health endpoint
└── Monitor error logs

Weekly:
├── Retrain models
├── Review anomaly reports
└── Check prediction accuracy

Monthly:
├── Run full test suite
├── Review segment distributions
├── Optimize slow queries
└── Update documentation
```

## Technology Stack

```
Backend:
├── Flask 3.0.0          (Web framework)
├── SQLAlchemy 3.1.1     (ORM)
└── Flask-Login 0.6.3    (Authentication)

ML Libraries:
├── scikit-learn 1.3.2   (ML algorithms)
├── numpy 1.26.2         (Numerical computing)
└── pickle               (Model serialization)

Database:
└── SQLite/PostgreSQL    (Data storage)
```

## File Structure Summary

```
canteen-MS/
├── ml/                              # ML Module
│   ├── __init__.py                  # Exports
│   ├── ml_manager.py                # Central manager ⭐
│   ├── recommendation_engine.py     # Recommendations
│   ├── demand_forecaster.py         # Forecasting
│   ├── order_predictor.py           # Predictions
│   ├── customer_segmentation.py     # Segmentation
│   ├── price_optimizer.py           # Pricing
│   ├── anomaly_detector.py          # Anomalies
│   ├── models/                      # Trained models
│   ├── data/                        # Data cache
│   ├── README.md                    # Documentation
│   ├── QUICK_START.md               # Setup guide
│   └── INTEGRATION_EXAMPLES.py      # Code examples
│
├── routes/
│   └── ml_routes.py                 # ML API endpoints
│
├── scripts/
│   ├── train_ml_models.py           # Training script
│   └── test_ml_system.py            # Test suite
│
├── app.py                           # Flask app (updated)
├── requirements.txt                 # Dependencies (updated)
└── ML_INTEGRATION_SUMMARY.md        # This summary
```

---

**This architecture provides a complete, scalable, and maintainable ML system for your Canteen Management System!** 🚀
