# ML Features by User Role

## 🔵 EMPLOYEE/USER Features
**Dashboard:** `http://localhost:5000/user/dashboard`

### 1. Personalized Recommendations
- AI-powered menu suggestions based on order history
- Shows 5 recommended items with images
- "Add to Cart" button on each recommendation
- Displays user segment badge (Occasional/Regular/Premium/Frequent)

**Location:** Bottom of user dashboard

---

## 🟢 PROVIDER Features
**Dashboard:** `http://localhost:5000/provider/dashboard`

### 1. 7-Day Demand Forecast
- Predicts order volume for next 7 days
- Interactive line chart visualization
- Helps plan inventory and staffing

### 2. Popular Items Prediction
- Shows top 5 items likely to be ordered today
- Based on time-of-day patterns
- Helps prioritize preparation

### 3. Price Optimization
- **Underpriced Items:** Items you can increase price on
- **Overpriced Items:** Items with low sales due to high price
- **Optimally Priced:** Count of well-priced items

### 4. Anomaly Detection
- Detects unusual orders (fraud/errors)
- Shows suspicious orders in table format
- Includes reason for flagging

**Location:** Bottom of provider dashboard (after order tables)

---

## 🔴 ADMIN Features
**Dashboard:** `http://localhost:5000/admin/dashboard`

### 1. Customer Segmentation
- Groups customers into 4 segments:
  - **Occasional:** Low frequency, low spending
  - **Regular:** Medium frequency, medium spending
  - **Premium:** Low frequency, high spending
  - **Frequent:** High frequency, high spending
- Shows user count per segment
- Displays segment characteristics

### 2. Segment Statistics
- Average order value per segment
- Order frequency per segment
- Total revenue per segment

### 3. Anomaly Statistics
- Total anomalies detected (last 30 days)
- Anomaly rate percentage
- Most common anomaly types

### 4. Recent Anomalies
- List of suspicious orders (last 7 days)
- Order details with anomaly reasons

**Location:** Bottom of admin dashboard

---

## How to View ML Features

1. **Start the app:**
   ```bash
   python run.py
   ```

2. **Login with your role:**
   - Employee: Go to `/user/dashboard`
   - Provider: Go to `/provider/dashboard`
   - Admin: Go to `/admin/dashboard`

3. **Scroll down** to see ML insights section

---

## API Endpoints (for developers)

### User/Employee
- `GET /ml/recommendations` - Get personalized recommendations
- `GET /ml/segments/my-segment` - Get user's segment

### Provider
- `GET /ml/demand/forecast?days=7` - Get demand forecast
- `GET /ml/orders/popular?n=10` - Get popular items
- `GET /ml/pricing/insights` - Get pricing insights
- `GET /ml/anomalies/detect` - Get anomalies

### Admin
- `GET /ml/segments/all` - Get all customer segments
- `GET /ml/segments/statistics` - Get segment statistics
- `GET /ml/anomalies/statistics` - Get anomaly statistics
- `POST /ml/train/all` - Train all ML models

---

## Notes

- All ML features are automatically loaded on dashboard
- Models are trained and cached in `ml/models/` directory
- If no data available, fallback methods are used
- Restart app after any ML model updates
