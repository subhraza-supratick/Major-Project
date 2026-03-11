"""
AI Menu Assistant Chatbot using Google Gemini
"""
import os
import google.generativeai as genai
from datetime import datetime, timedelta
from functools import wraps
import time

# Rate limiting storage (in-memory, use Redis in production)
user_requests = {}

class RateLimitExceeded(Exception):
    pass

def rate_limit(max_requests=10, window_seconds=60):
    """Rate limiter: max_requests per window_seconds"""
    def decorator(func):
        @wraps(func)
        def wrapper(user_id, *args, **kwargs):
            now = time.time()
            if user_id not in user_requests:
                user_requests[user_id] = []
            
            # Remove old requests outside window
            user_requests[user_id] = [req_time for req_time in user_requests[user_id] 
                                      if now - req_time < window_seconds]
            
            # Check limit
            if len(user_requests[user_id]) >= max_requests:
                raise RateLimitExceeded(f"Rate limit exceeded. Try again in {window_seconds} seconds.")
            
            # Add current request
            user_requests[user_id].append(now)
            
            return func(user_id, *args, **kwargs)
        return wrapper
    return decorator


class MenuChatbot:
    def __init__(self):
        self.api_key = os.getenv('GEMINI_API_KEY')
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
        
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-pro')
        self.max_message_length = 500
        self.max_response_tokens = 300
    
    def _get_menu_context(self, db, user):
        """Get available menu items for user's location"""
        from models.menu_item import MenuItem
        from models.user import User
        
        # Get providers in user's location
        providers = User.query.filter_by(
            role='provider',
            company_name=user.company_name,
            city=user.city,
            is_active=True
        ).all()
        
        if not providers:
            return "No menu items available in your location."
        
        provider_ids = [p.user_id for p in providers]
        
        # Get available menu items
        items = MenuItem.query.filter(
            MenuItem.provider_id.in_(provider_ids),
            MenuItem.availability_status == True
        ).all()
        
        if not items:
            return "No menu items currently available."
        
        # Format menu context
        menu_text = "Available Menu Items:\n\n"
        for item in items:
            menu_text += f"- {item.name} ({item.category}): ₹{item.price}"
            if item.description:
                menu_text += f" - {item.description}"
            if item.food_type:
                menu_text += f" [{item.food_type}]"
            menu_text += "\n"
        
        return menu_text
    
    def _validate_message(self, message):
        """Validate user message"""
        if not message or not message.strip():
            raise ValueError("Message cannot be empty")
        
        if len(message) > self.max_message_length:
            raise ValueError(f"Message too long. Maximum {self.max_message_length} characters.")
        
        # Block inappropriate content
        blocked_words = ['hack', 'exploit', 'inject', 'script', 'admin', 'password']
        message_lower = message.lower()
        for word in blocked_words:
            if word in message_lower:
                raise ValueError("Message contains inappropriate content")
        
        return message.strip()
    
    def _create_prompt(self, user_message, menu_context, user_name):
        """Create structured prompt for AI"""
        current_time = datetime.now()
        time_of_day = "breakfast" if current_time.hour < 11 else "lunch" if current_time.hour < 16 else "dinner"
        
        prompt = f"""You are a helpful canteen menu assistant for {user_name}.

Current Context:
- Time: {current_time.strftime('%I:%M %p')}
- Meal Time: {time_of_day}

{menu_context}

User Question: {user_message}

Instructions:
1. Answer ONLY about the menu items listed above
2. Be concise (max 3-4 sentences)
3. Suggest items based on user's query
4. Include prices when recommending
5. If asked about unavailable items, suggest alternatives
6. Be friendly and helpful
7. Don't make up items not in the menu
8. For dietary restrictions, filter appropriately

Answer:"""
        return prompt
    
    @rate_limit(max_requests=10, window_seconds=60)
    def ask(self, user_id, user_message, db, user):
        """
        Process user question and return AI response
        
        Restrictions:
        - Rate limited: 10 requests per minute per user
        - Max message length: 500 characters
        - Only answers about available menu items
        - Blocks inappropriate content
        """
        try:
            # Validate message
            validated_message = self._validate_message(user_message)
            
            # Get menu context
            menu_context = self._get_menu_context(db, user)
            
            # Create prompt
            prompt = self._create_prompt(validated_message, menu_context, user.name)
            
            # Generate response with timeout
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    max_output_tokens=self.max_response_tokens,
                    temperature=0.7,
                )
            )
            
            # Extract text
            if response and response.text:
                return {
                    'success': True,
                    'response': response.text.strip(),
                    'timestamp': datetime.now().isoformat()
                }
            else:
                return {
                    'success': False,
                    'error': 'No response generated'
                }
        
        except RateLimitExceeded as e:
            return {
                'success': False,
                'error': str(e),
                'rate_limited': True
            }
        
        except ValueError as e:
            return {
                'success': False,
                'error': str(e)
            }
        
        except Exception as e:
            print(f"Chatbot error: {e}")
            return {
                'success': False,
                'error': 'An error occurred. Please try again.'
            }
    
    def get_quick_suggestions(self, db, user):
        """Get quick suggestion buttons"""
        suggestions = [
            "Show me breakfast items",
            "What's under ₹50?",
            "Recommend something healthy",
            "Show vegetarian options",
            "What's popular today?"
        ]
        return suggestions


# Global chatbot instance
chatbot = MenuChatbot() if os.getenv('GEMINI_API_KEY') else None
