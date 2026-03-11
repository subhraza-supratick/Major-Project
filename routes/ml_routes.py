"""
ML Routes - API endpoints for machine learning features
"""
from flask import Blueprint, jsonify, request
from flask_login import login_required, current_user
from models import db
from ml.ml_manager import ml_manager
from utils.decorators import role_required

ml_bp = Blueprint('ml', __name__, url_prefix='/ml')


# Recommendation Routes
@ml_bp.route('/recommendations', methods=['GET'])
@login_required
def get_recommendations():
    """Get personalized recommendations for current user"""
    try:
        n = request.args.get('n', 5, type=int)
        recommendations = ml_manager.get_recommendations(current_user.user_id, db, n)
        
        return jsonify({
            'success': True,
            'recommendations': [item.to_dict() for item in recommendations]
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@ml_bp.route('/recommendations/train', methods=['POST'])
@login_required
@role_required('admin')
def train_recommendations():
    """Train recommendation model (Admin only)"""
    try:
        success = ml_manager.train_recommendation_model(db)
        return jsonify({
            'success': success,
            'message': 'Model trained successfully' if success else 'Training failed'
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# Demand Forecasting Routes
@ml_bp.route('/demand/forecast', methods=['GET'])
@login_required
@role_required('provider')
def forecast_demand():
    """Forecast demand for provider"""
    try:
        days = request.args.get('days', 7, type=int)
        forecast = ml_manager.predict_demand(db, current_user.user_id, days)
        
        return jsonify({
            'success': True,
            'forecast': forecast
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@ml_bp.route('/demand/train', methods=['POST'])
@login_required
@role_required('provider')
def train_demand():
    """Train demand forecasting model"""
    try:
        success = ml_manager.train_demand_model(db, current_user.user_id)
        return jsonify({
            'success': success,
            'message': 'Model trained successfully' if success else 'Training failed'
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# Order Prediction Routes
@ml_bp.route('/orders/popular', methods=['GET'])
@login_required
@role_required('provider')
def get_popular_items():
    """Get predicted popular items"""
    try:
        top_n = request.args.get('n', 10, type=int)
        items = ml_manager.predict_popular_items(db, current_user.user_id, None, top_n)
        
        return jsonify({
            'success': True,
            'popular_items': [item.to_dict() for item in items]
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@ml_bp.route('/orders/popularity-by-time', methods=['GET'])
@login_required
@role_required('provider')
def get_popularity_by_time():
    """Get item popularity by time of day"""
    try:
        data = ml_manager.get_item_popularity_by_time(db, current_user.user_id)
        return jsonify({
            'success': True,
            'data': data
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# Customer Segmentation Routes
@ml_bp.route('/segments/my-segment', methods=['GET'])
@login_required
def get_my_segment():
    """Get current user's segment"""
    try:
        segment = ml_manager.get_user_segment(db, current_user.user_id)
        return jsonify({
            'success': True,
            'segment': segment
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@ml_bp.route('/segments/all', methods=['GET'])
@login_required
@role_required('admin')
def get_all_segments():
    """Get all customer segments (Admin only)"""
    try:
        segments = ml_manager.get_all_segments(db, current_user.company_name)
        return jsonify({
            'success': True,
            'segments': segments
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@ml_bp.route('/segments/statistics', methods=['GET'])
@login_required
@role_required('admin')
def get_segment_statistics():
    """Get segment statistics (Admin only)"""
    try:
        stats = ml_manager.get_segment_statistics(db, current_user.company_name)
        return jsonify({
            'success': True,
            'statistics': stats
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# Price Optimization Routes
@ml_bp.route('/pricing/optimize/<int:item_id>', methods=['GET'])
@login_required
@role_required('provider')
def optimize_price(item_id):
    """Get optimal price suggestion for an item"""
    try:
        suggestion = ml_manager.suggest_optimal_price(db, item_id)
        return jsonify({
            'success': True,
            'suggestion': suggestion
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@ml_bp.route('/pricing/elasticity', methods=['GET'])
@login_required
@role_required('provider')
def get_price_elasticity():
    """Get price elasticity analysis"""
    try:
        analysis = ml_manager.analyze_price_elasticity(db, current_user.user_id)
        return jsonify({
            'success': True,
            'analysis': analysis
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@ml_bp.route('/pricing/insights', methods=['GET'])
@login_required
@role_required('provider')
def get_pricing_insights():
    """Get pricing insights"""
    try:
        insights = ml_manager.get_pricing_insights(db, current_user.user_id)
        return jsonify({
            'success': True,
            'insights': insights
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# Anomaly Detection Routes
@ml_bp.route('/anomalies/detect', methods=['GET'])
@login_required
def detect_anomalies():
    """Detect anomalous orders"""
    try:
        days = request.args.get('days', 7, type=int)
        
        if current_user.is_provider():
            anomalies = ml_manager.get_provider_anomalies(db, current_user.user_id, days)
        elif current_user.is_admin():
            anomalies = ml_manager.detect_anomalies(db, days)
        else:
            anomalies = ml_manager.get_user_anomalies(db, current_user.user_id, days)
        
        return jsonify({
            'success': True,
            'anomalies': anomalies
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@ml_bp.route('/anomalies/check/<int:order_id>', methods=['GET'])
@login_required
def check_order_anomaly(order_id):
    """Check if a specific order is anomalous"""
    try:
        result = ml_manager.check_order_anomaly(db, order_id)
        return jsonify({
            'success': True,
            'result': result
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@ml_bp.route('/anomalies/statistics', methods=['GET'])
@login_required
@role_required('admin')
def get_anomaly_statistics():
    """Get anomaly statistics (Admin only)"""
    try:
        days = request.args.get('days', 30, type=int)
        stats = ml_manager.get_anomaly_statistics(db, days)
        return jsonify({
            'success': True,
            'statistics': stats
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# Dashboard Routes
@ml_bp.route('/dashboard', methods=['GET'])
@login_required
def get_ml_dashboard():
    """Get ML insights for dashboard"""
    try:
        provider_id = current_user.user_id if current_user.is_provider() else None
        
        data = ml_manager.get_dashboard_data(
            db,
            current_user.user_id,
            current_user.role,
            provider_id,
            current_user.company_name
        )
        
        return jsonify({
            'success': True,
            'data': data
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# Training Routes
@ml_bp.route('/train/all', methods=['POST'])
@login_required
@role_required('admin')
def train_all_models():
    """Train all ML models (Admin only)"""
    try:
        results = ml_manager.train_all_models(
            db,
            provider_id=None,
            company_name=current_user.company_name
        )
        
        return jsonify({
            'success': True,
            'results': results
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# Health Check
@ml_bp.route('/health', methods=['GET'])
def health_check():
    """Check ML system health"""
    return jsonify({
        'success': True,
        'status': 'ML system operational',
        'features': [
            'recommendations',
            'demand_forecasting',
            'order_prediction',
            'customer_segmentation',
            'price_optimization',
            'anomaly_detection'
        ]
    })
