"""
Example Integration - How to use ML features in your routes
"""

# ============================================================================
# EXAMPLE 1: Add Recommendations to User Dashboard
# ============================================================================

# In routes/user.py, modify the dashboard route:

from ml.ml_manager import ml_manager

@user_bp.route('/dashboard')
@login_required
@role_required('user')
def dashboard():
    """User dashboard with ML recommendations"""
    
    # Get user's recent orders
    recent_orders = Order.query.filter_by(
        user_id=current_user.user_id
    ).order_by(Order.created_at.desc()).limit(5).all()
    
    # Get ML recommendations
    recommendations = ml_manager.get_recommendations(
        current_user.user_id, 
        db, 
        n=5
    )
    
    # Get user segment
    user_segment = ml_manager.get_user_segment(db, current_user.user_id)
    
    return render_template(
        'user/dashboard.html',
        recent_orders=recent_orders,
        recommendations=recommendations,
        user_segment=user_segment
    )


# ============================================================================
# EXAMPLE 2: Add Demand Forecast to Provider Dashboard
# ============================================================================

# In routes/provider.py, modify the dashboard route:

@provider_bp.route('/dashboard')
@login_required
@role_required('provider')
def dashboard():
    """Provider dashboard with ML insights"""
    
    # Existing stats
    total_orders = Order.query.filter_by(
        provider_id=current_user.user_id
    ).count()
    
    pending_orders = Order.query.filter_by(
        provider_id=current_user.user_id,
        order_status='Pending'
    ).count()
    
    # ML Features
    # 1. Demand forecast for next 7 days
    demand_forecast = ml_manager.predict_demand(
        db, 
        current_user.user_id, 
        days_ahead=7
    )
    
    # 2. Popular items prediction
    popular_items = ml_manager.predict_popular_items(
        db, 
        current_user.user_id, 
        top_n=5
    )
    
    # 3. Pricing insights
    pricing_insights = ml_manager.get_pricing_insights(
        db, 
        current_user.user_id
    )
    
    # 4. Recent anomalies
    anomalies = ml_manager.get_provider_anomalies(
        db, 
        current_user.user_id, 
        lookback_days=7
    )
    
    return render_template(
        'provider/dashboard.html',
        total_orders=total_orders,
        pending_orders=pending_orders,
        demand_forecast=demand_forecast,
        popular_items=popular_items,
        pricing_insights=pricing_insights,
        anomalies=anomalies
    )


# ============================================================================
# EXAMPLE 3: Add Customer Segments to Admin Dashboard
# ============================================================================

# In routes/admin.py, modify the dashboard route:

@admin_bp.route('/dashboard')
@login_required
@role_required('admin')
def dashboard():
    """Admin dashboard with ML analytics"""
    
    # Existing stats
    total_users = User.query.filter_by(
        company_name=current_user.company_name,
        role='user'
    ).count()
    
    # ML Features
    # 1. Customer segments
    segments = ml_manager.get_all_segments(
        db, 
        current_user.company_name
    )
    
    # 2. Segment statistics
    segment_stats = ml_manager.get_segment_statistics(
        db, 
        current_user.company_name
    )
    
    # 3. Anomaly statistics
    anomaly_stats = ml_manager.get_anomaly_statistics(
        db, 
        lookback_days=30
    )
    
    # 4. Recent anomalies
    recent_anomalies = ml_manager.detect_anomalies(
        db, 
        lookback_days=7
    )
    
    return render_template(
        'admin/dashboard.html',
        total_users=total_users,
        segments=segments,
        segment_stats=segment_stats,
        anomaly_stats=anomaly_stats,
        recent_anomalies=recent_anomalies
    )


# ============================================================================
# EXAMPLE 4: Add Price Optimization to Menu Management
# ============================================================================

# In routes/provider.py, add a new route:

@provider_bp.route('/menu/optimize-pricing')
@login_required
@role_required('provider')
def optimize_pricing():
    """Show price optimization suggestions"""
    
    # Get all menu items
    menu_items = MenuItem.query.filter_by(
        provider_id=current_user.user_id,
        availability_status=True
    ).all()
    
    # Get price suggestions for each item
    suggestions = []
    for item in menu_items:
        suggestion = ml_manager.suggest_optimal_price(db, item.item_id)
        if suggestion:
            suggestions.append({
                'item': item,
                'suggestion': suggestion
            })
    
    return render_template(
        'provider/pricing_optimization.html',
        suggestions=suggestions
    )


# ============================================================================
# EXAMPLE 5: Show Recommendations on Menu Page
# ============================================================================

# In routes/user.py, modify the menu route:

@user_bp.route('/menu')
@login_required
@role_required('user')
def menu():
    """Menu page with personalized recommendations"""
    
    # Get available providers
    providers = current_user.get_nearby_providers()
    
    # Get all menu items
    menu_items = []
    for provider in providers:
        items = MenuItem.query.filter_by(
            provider_id=provider.user_id,
            availability_status=True
        ).all()
        menu_items.extend(items)
    
    # Get personalized recommendations
    recommendations = ml_manager.get_recommendations(
        current_user.user_id,
        db,
        n=8
    )
    
    # Mark recommended items
    recommended_ids = [item.item_id for item in recommendations]
    
    return render_template(
        'user/menu.html',
        menu_items=menu_items,
        recommendations=recommendations,
        recommended_ids=recommended_ids
    )


# ============================================================================
# EXAMPLE 6: AJAX Endpoint for Real-time Recommendations
# ============================================================================

# Add this to routes/user.py:

@user_bp.route('/api/recommendations')
@login_required
def api_recommendations():
    """API endpoint for getting recommendations"""
    n = request.args.get('n', 5, type=int)
    
    recommendations = ml_manager.get_recommendations(
        current_user.user_id,
        db,
        n
    )
    
    return jsonify({
        'success': True,
        'recommendations': [
            {
                'id': item.item_id,
                'name': item.name,
                'price': item.price,
                'category': item.category,
                'image_url': item.image_url
            }
            for item in recommendations
        ]
    })


# ============================================================================
# EXAMPLE 7: Template Usage (Jinja2)
# ============================================================================

"""
In templates/user/dashboard.html:

{% if recommendations %}
<div class="recommendations-section">
    <h3>Recommended for You</h3>
    <div class="row">
        {% for item in recommendations %}
        <div class="col-md-4">
            <div class="card">
                <div class="card-body">
                    <h5>{{ item.name }}</h5>
                    <p>{{ item.category }}</p>
                    <p class="price">₹{{ item.price }}</p>
                    <a href="{{ url_for('user.add_to_cart', item_id=item.item_id) }}" 
                       class="btn btn-primary">Add to Cart</a>
                </div>
            </div>
        </div>
        {% endfor %}
    </div>
</div>
{% endif %}

{% if user_segment %}
<div class="segment-badge">
    <span class="badge badge-info">{{ user_segment }} Customer</span>
</div>
{% endif %}
"""

"""
In templates/provider/dashboard.html:

{% if demand_forecast %}
<div class="forecast-section">
    <h3>7-Day Demand Forecast</h3>
    <canvas id="forecastChart"></canvas>
    <script>
        const forecastData = {{ demand_forecast | tojson }};
        // Use Chart.js to visualize
    </script>
</div>
{% endif %}

{% if popular_items %}
<div class="popular-items">
    <h3>Predicted Popular Items Today</h3>
    <ul>
        {% for item in popular_items %}
        <li>{{ item.name }} - ₹{{ item.price }}</li>
        {% endfor %}
    </ul>
</div>
{% endif %}

{% if anomalies %}
<div class="anomalies-alert">
    <h3>⚠ Unusual Orders Detected</h3>
    <p>{{ anomalies|length }} anomalous orders in the last 7 days</p>
    <a href="{{ url_for('provider.view_anomalies') }}">View Details</a>
</div>
{% endif %}
"""


# ============================================================================
# EXAMPLE 8: Scheduled Model Retraining
# ============================================================================

"""
Create a scheduled task to retrain models weekly.

Option 1: Using Flask-APScheduler

from flask_apscheduler import APScheduler

scheduler = APScheduler()

@scheduler.task('cron', id='retrain_models', week='*', day_of_week='sun', hour=2)
def retrain_models():
    with app.app_context():
        print("Starting weekly model retraining...")
        results = ml_manager.train_all_models(db)
        print(f"Retraining complete: {results}")

scheduler.init_app(app)
scheduler.start()


Option 2: Using Cron Job

Add to crontab:
0 2 * * 0 cd /path/to/canteen-MS && python scripts/train_ml_models.py
"""


# ============================================================================
# EXAMPLE 9: JavaScript Integration
# ============================================================================

"""
In static/js/ml_features.js:

// Fetch recommendations
async function loadRecommendations() {
    try {
        const response = await fetch('/ml/recommendations?n=5');
        const data = await response.json();
        
        if (data.success) {
            displayRecommendations(data.recommendations);
        }
    } catch (error) {
        console.error('Error loading recommendations:', error);
    }
}

// Display recommendations
function displayRecommendations(items) {
    const container = document.getElementById('recommendations');
    container.innerHTML = items.map(item => `
        <div class="recommendation-card">
            <h4>${item.name}</h4>
            <p>${item.category}</p>
            <p class="price">₹${item.price}</p>
            <button onclick="addToCart(${item.item_id})">Add to Cart</button>
        </div>
    `).join('');
}

// Load on page load
document.addEventListener('DOMContentLoaded', loadRecommendations);
"""


# ============================================================================
# EXAMPLE 10: Background Task for Anomaly Detection
# ============================================================================

"""
Monitor orders in real-time for anomalies.

from flask import current_app

def check_new_order_for_anomaly(order_id):
    '''Check if a newly placed order is anomalous'''
    with current_app.app_context():
        result = ml_manager.check_order_anomaly(db, order_id)
        
        if result and result['is_anomaly']:
            # Send alert to admin
            send_anomaly_alert(order_id, result['reason'])
            
            # Log for review
            print(f"Anomaly detected in order {order_id}: {result['reason']}")
            
        return result

# Call this after order creation in routes/user.py:
@user_bp.route('/checkout', methods=['POST'])
@login_required
def checkout():
    # ... existing checkout code ...
    
    # After order is created
    db.session.commit()
    
    # Check for anomaly
    check_new_order_for_anomaly(order.order_id)
    
    return redirect(url_for('user.order_status', order_id=order.order_id))
"""
