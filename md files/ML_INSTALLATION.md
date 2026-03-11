# ML Module - Installation Guide

## 📋 Prerequisites

Before installing the ML module, ensure you have:
- ✅ Python 3.8 or higher
- ✅ pip (Python package manager)
- ✅ Virtual environment activated
- ✅ Canteen Management System running
- ✅ At least 10 completed orders in database (50+ recommended)

## 🚀 Installation Steps

### Step 1: Install Dependencies

Open your terminal in the project directory and run:

```bash
pip install -r requirements.txt
```

This will install:
- `scikit-learn==1.3.2` - Machine learning library
- `numpy==1.26.2` - Numerical computing library

**Verify installation:**
```bash
python -c "import sklearn; import numpy; print('✓ ML libraries installed successfully')"
```

Expected output: `✓ ML libraries installed successfully`

---

### Step 2: Verify Database

Check if you have enough data for training:

```bash
python -c "from app import create_app; from models import db; from models.order import Order; app = create_app(); app.app_context().push(); print(f'Completed orders: {Order.query.filter_by(order_status=\"Completed\").count()}')"
```

**Minimum requirements:**
- 10+ completed orders (basic functionality)
- 50+ completed orders (recommended)
- 200+ completed orders (optimal results)

If you don't have enough orders, the system will still work but use fallback methods.

---

### Step 3: Test ML System

Run the test suite to verify everything is working:

```bash
python scripts/test_ml_system.py
```

This will test:
1. Module imports
2. Database connection
3. ML Manager initialization
4. All 6 ML features
5. API endpoints

**Expected output:**
```
============================================================
TEST SUMMARY
============================================================
✓ PASS: Module Imports
✓ PASS: Database Connection
✓ PASS: ML Manager
✓ PASS: Recommendations
✓ PASS: Demand Forecasting
✓ PASS: Customer Segmentation
✓ PASS: Price Optimization
✓ PASS: Anomaly Detection
✓ PASS: API Routes

============================================================
Results: 9/9 tests passed
============================================================

🎉 All tests passed! ML system is ready to use.
```

---

### Step 4: Train ML Models

Train all 6 ML models with your data:

```bash
python scripts/train_ml_models.py
```

This will:
1. Check data availability
2. Train recommendation engine
3. Train demand forecaster
4. Train order predictor
5. Train customer segmentation
6. Train price optimizer
7. Train anomaly detector
8. Save all models to `ml/models/`

**Expected output:**
```
============================================================
ML Model Training Script
============================================================

Checking database...
Found 150 completed orders

============================================================
Starting Model Training
============================================================

Training recommendation model...
Training demand forecasting model...
Training order prediction model...
Training customer segmentation model...
Training price optimization model...
Training anomaly detection model...

============================================================
Training Complete!
============================================================

Successfully trained: 6/6 models

✓ All models trained successfully!

You can now use ML features in your application:
  - Personalized recommendations for users
  - Demand forecasting for providers
  - Popular item predictions
  - Customer segmentation
  - Price optimization
  - Anomaly detection

============================================================
```

**Training time:** 1-5 minutes depending on data size

---

### Step 5: Test ML Features (Optional)

Test the trained models with real data:

```bash
python scripts/train_ml_models.py --test
```

This will:
1. Train all models
2. Test each feature with sample data
3. Show example outputs

**Sample output:**
```
Testing with user: John Doe (ID: 1)

1. Testing Recommendations...
   ✓ Got 5 recommendations
     - Chicken Biryani (₹150)
     - Paneer Tikka (₹120)
     - Veg Thali (₹100)

2. Testing Customer Segmentation...
   ✓ User segment: Regular

Testing with provider: ABC Canteen (ID: 2)

3. Testing Demand Forecasting...
   ✓ Got 7 day forecast
     Next day prediction: 25 orders

4. Testing Order Prediction...
   ✓ Got 5 popular items
     - Chicken Biryani
     - Veg Thali
     - Paneer Tikka

5. Testing Price Optimization...
   ✓ Pricing insights generated
     Underpriced items: 2
     Overpriced items: 1
     Optimal items: 7

6. Testing Anomaly Detection...
   ✓ Found 3 anomalous orders
     Most anomalous: Order #TKN-001

============================================================
Testing Complete!
============================================================
```

---

### Step 6: Verify API Endpoints

Start your Flask application:

```bash
python run.py
```

Test the ML health endpoint:

```bash
curl http://localhost:5000/ml/health
```

**Expected response:**
```json
{
  "success": true,
  "status": "ML system operational",
  "features": [
    "recommendations",
    "demand_forecasting",
    "order_prediction",
    "customer_segmentation",
    "price_optimization",
    "anomaly_detection"
  ]
}
```

---

### Step 7: Integration (Optional)

Now you can integrate ML features into your application. See examples in:
- `ml/INTEGRATION_EXAMPLES.py` - Code examples
- `ml/README.md` - Full documentation
- `ml/QUICK_START.md` - Quick reference

**Simple example:**
```python
from ml.ml_manager import ml_manager

# In your route
@user_bp.route('/dashboard')
@login_required
def dashboard():
    # Get recommendations
    recommendations = ml_manager.get_recommendations(
        current_user.user_id, 
        db, 
        n=5
    )
    
    return render_template(
        'user/dashboard.html',
        recommendations=recommendations
    )
```

---

## 🔧 Troubleshooting

### Issue: "Module not found: sklearn"

**Solution:**
```bash
pip install scikit-learn numpy
```

### Issue: "Not enough data to train models"

**Solution:**
- Add more completed orders to your database
- Models will use fallback methods until retrained
- Minimum 10 orders required, 50+ recommended

### Issue: "Models not loading"

**Solution:**
```bash
# Retrain models
python scripts/train_ml_models.py

# Verify models directory exists
ls ml/models/
```

### Issue: "API endpoints return 404"

**Solution:**
- Verify ML blueprint is registered in `app.py`
- Restart Flask application
- Check `routes/ml_routes.py` exists

### Issue: "Predictions seem inaccurate"

**Solution:**
```bash
# Retrain with fresh data
python scripts/train_ml_models.py

# Check data quality
python scripts/test_ml_system.py
```

---

## 📊 Post-Installation Checklist

After installation, verify:

- [ ] Dependencies installed (`pip list | grep scikit-learn`)
- [ ] Test suite passes (`python scripts/test_ml_system.py`)
- [ ] Models trained (`ls ml/models/`)
- [ ] API health check works (`curl /ml/health`)
- [ ] Flask app starts without errors
- [ ] Can access ML endpoints

---

## 🔄 Maintenance

### Weekly Tasks

**Retrain models with fresh data:**
```bash
python scripts/train_ml_models.py
```

**Or set up a cron job:**
```bash
# Edit crontab
crontab -e

# Add this line (runs every Sunday at 2 AM)
0 2 * * 0 cd /path/to/canteen-MS && /path/to/python scripts/train_ml_models.py
```

### Monthly Tasks

**Run full test suite:**
```bash
python scripts/test_ml_system.py
```

**Check system health:**
```bash
curl http://localhost:5000/ml/health
```

---

## 📚 Next Steps

1. **Read Documentation**
   - `ml/README.md` - Complete feature documentation
   - `ml/QUICK_START.md` - Quick reference guide
   - `ML_ARCHITECTURE.md` - System architecture

2. **Review Examples**
   - `ml/INTEGRATION_EXAMPLES.py` - 10+ code examples
   - See how to integrate into dashboards

3. **Customize**
   - Adjust model parameters
   - Add custom features
   - Create visualizations

4. **Monitor**
   - Track prediction accuracy
   - Review anomaly reports
   - Monitor segment distributions

---

## ✅ Installation Complete!

Your ML system is now installed and ready to use. You have:

- ✅ 6 ML features fully operational
- ✅ 20+ API endpoints available
- ✅ Trained models saved
- ✅ Test suite passing
- ✅ Documentation ready
- ✅ Examples provided

**Start using ML features in your application!** 🎉

---

## 🆘 Need Help?

1. **Check documentation:** `ml/README.md`
2. **Run tests:** `python scripts/test_ml_system.py`
3. **Review examples:** `ml/INTEGRATION_EXAMPLES.py`
4. **Check logs:** Look for error messages in console
5. **Verify data:** Ensure you have enough completed orders

---

## 📞 Support Resources

- **Full Documentation:** `ml/README.md`
- **Quick Start:** `ml/QUICK_START.md`
- **Architecture:** `ML_ARCHITECTURE.md`
- **Examples:** `ml/INTEGRATION_EXAMPLES.py`
- **Test Suite:** `scripts/test_ml_system.py`
- **Training Script:** `scripts/train_ml_models.py`

---

**Installation guide complete. Happy coding!** 🚀
