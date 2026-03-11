"""
Chatbot Routes - AI Menu Assistant API
"""
from flask import Blueprint, jsonify, request, render_template
from flask_login import login_required, current_user
from models import db
from genai.chatbot import chatbot, RateLimitExceeded

chatbot_bp = Blueprint('chatbot', __name__, url_prefix='/chatbot')


@chatbot_bp.route('/')
@login_required
def chatbot_page():
    """Chatbot interface page"""
    if current_user.role != 'user':
        return "Chatbot is only available for employees", 403
    
    if not chatbot:
        return render_template('errors/chatbot_unavailable.html'), 503
    
    return render_template('user/chatbot.html')


@chatbot_bp.route('/ask', methods=['POST'])
@login_required
def ask_question():
    """
    Ask chatbot a question
    
    Request: {"message": "Show me breakfast items"}
    Response: {"success": true, "response": "...", "timestamp": "..."}
    """
    # Only employees can use chatbot
    if current_user.role != 'user':
        return jsonify({
            'success': False,
            'error': 'Chatbot is only available for employees'
        }), 403
    
    # Check if chatbot is configured
    if not chatbot:
        return jsonify({
            'success': False,
            'error': 'Chatbot service is not configured. Please contact admin.'
        }), 503
    
    # Get message from request
    data = request.get_json()
    if not data or 'message' not in data:
        return jsonify({
            'success': False,
            'error': 'Message is required'
        }), 400
    
    user_message = data.get('message', '').strip()
    
    # Process with chatbot
    try:
        result = chatbot.ask(
            user_id=current_user.user_id,
            user_message=user_message,
            db=db,
            user=current_user
        )
        
        # Return appropriate status code
        if result.get('rate_limited'):
            return jsonify(result), 429
        elif not result.get('success'):
            return jsonify(result), 400
        
        return jsonify(result), 200
    
    except Exception as e:
        print(f"Chatbot error: {e}")
        return jsonify({
            'success': False,
            'error': 'An unexpected error occurred'
        }), 500


@chatbot_bp.route('/suggestions', methods=['GET'])
@login_required
def get_suggestions():
    """Get quick suggestion buttons"""
    if current_user.role != 'user':
        return jsonify({
            'success': False,
            'error': 'Unauthorized'
        }), 403
    
    if not chatbot:
        return jsonify({
            'success': False,
            'error': 'Chatbot not available'
        }), 503
    
    try:
        suggestions = chatbot.get_quick_suggestions(db, current_user)
        return jsonify({
            'success': True,
            'suggestions': suggestions
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@chatbot_bp.route('/health', methods=['GET'])
def health_check():
    """Check if chatbot service is available"""
    if chatbot:
        return jsonify({
            'success': True,
            'status': 'Chatbot service is operational'
        })
    else:
        return jsonify({
            'success': False,
            'status': 'Chatbot service is not configured'
        }), 503
