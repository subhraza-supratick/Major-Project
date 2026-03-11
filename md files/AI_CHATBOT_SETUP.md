# AI Menu Assistant Chatbot - Setup Guide

## ✅ What I've Built

A production-ready AI chatbot with:
- **Google Gemini AI** integration
- **Rate limiting** (10 requests/minute per user)
- **Input validation** (max 500 characters, blocks inappropriate content)
- **Context-aware** responses (knows user's location, available menu, time of day)
- **Real-time chat** interface with typing indicators
- **Quick suggestions** for common queries
- **Error handling** and fallbacks
- **Responsive design** with animations

---

## 🚀 Setup Instructions

### Step 1: Get Free Gemini API Key (2 minutes)

1. Go to: https://makersuite.google.com/app/apikey
2. Sign in with Google account
3. Click **"Create API Key"**
4. Copy the key (starts with `AIza...`)

### Step 2: Set Environment Variable

**Windows (Command Prompt):**
```cmd
set GEMINI_API_KEY=your_api_key_here
```

**Windows (PowerShell):**
```powershell
$env:GEMINI_API_KEY="your_api_key_here"
```

**Linux/Mac:**
```bash
export GEMINI_API_KEY=your_api_key_here
```

**OR create `.env` file** in project root:
```
GEMINI_API_KEY=your_api_key_here
```

### Step 3: Install Dependencies

```bash
pip install google-generativeai==0.3.1
```

### Step 4: Restart Application

```bash
python run.py
```

---

## 🎯 How to Use

### For Employees:

1. **Login** as employee/user
2. Go to dashboard: `http://localhost:5000/user/dashboard`
3. Click **floating robot button** (bottom-right corner)
4. **Ask questions** like:
   - "Show me breakfast items"
   - "What's under ₹50?"
   - "Recommend something healthy"
   - "Show vegetarian options"
   - "What goes well with biryani?"

### Direct Access:
`http://localhost:5000/chatbot/`

---

## 🔒 Security Features

### 1. Rate Limiting
- **10 requests per minute** per user
- Prevents API abuse
- Shows error: "Rate limit exceeded. Try again in 60 seconds."

### 2. Input Validation
- Max **500 characters** per message
- Blocks words: hack, exploit, inject, script, admin, password
- Empty messages rejected

### 3. Authentication
- **Login required** - only authenticated employees can access
- Providers and admins cannot use chatbot

### 4. Context Isolation
- Only shows menu items from **user's company and location**
- No cross-company data leakage

---

## 💡 Sample Queries

### Price-based:
- "Show items under ₹100"
- "What's the cheapest lunch?"
- "Most expensive item?"

### Category-based:
- "Show all breakfast items"
- "What beverages do you have?"
- "Any desserts available?"

### Dietary:
- "Show vegetarian options"
- "I'm allergic to nuts, what can I eat?"
- "Healthy low-calorie meals?"

### Recommendations:
- "What's good for lunch?"
- "Recommend something spicy"
- "What's popular today?"

### Comparisons:
- "Biryani vs Fried Rice?"
- "Which is healthier: samosa or upma?"

---

## 📊 API Endpoints

### User Endpoints:
```
GET  /chatbot/              - Chatbot UI page
POST /chatbot/ask           - Send message to AI
GET  /chatbot/suggestions   - Get quick suggestions
GET  /chatbot/health        - Check service status
```

### Request Format:
```json
POST /chatbot/ask
{
  "message": "Show me breakfast items"
}
```

### Response Format:
```json
{
  "success": true,
  "response": "Here are the breakfast items available...",
  "timestamp": "2024-02-24T10:30:00"
}
```

### Error Response:
```json
{
  "success": false,
  "error": "Rate limit exceeded. Try again in 60 seconds.",
  "rate_limited": true
}
```

---

## 🎨 UI Features

1. **Message Bubbles** - User (blue) vs Bot (white)
2. **Typing Indicator** - Animated dots while AI thinks
3. **Quick Suggestions** - 4 preset buttons
4. **Character Counter** - Shows 0/500
5. **Timestamps** - On each message
6. **Auto-scroll** - To latest message
7. **Floating Button** - On dashboard for quick access
8. **Responsive** - Works on mobile

---

## ⚙️ Configuration

### Adjust Rate Limits:
Edit `genai/chatbot.py`:
```python
@rate_limit(max_requests=20, window_seconds=60)  # 20 per minute
```

### Change Max Message Length:
```python
self.max_message_length = 1000  # 1000 characters
```

### Modify AI Temperature:
```python
temperature=0.7  # 0.0 = deterministic, 1.0 = creative
```

---

## 🐛 Troubleshooting

### Error: "GEMINI_API_KEY not found"
**Solution:** Set environment variable (see Step 2)

### Error: "Chatbot service is not configured"
**Solution:** 
1. Check API key is set
2. Restart application
3. Verify key is valid

### Error: "Rate limit exceeded"
**Solution:** Wait 60 seconds or adjust rate limit

### No response from AI
**Solution:**
1. Check internet connection
2. Verify API key is valid
3. Check Gemini API quota: https://makersuite.google.com/

---

## 📈 Future Enhancements

1. **Chat History** - Save conversations to database
2. **Voice Input** - Speech-to-text
3. **Multi-language** - Support Hindi, Tamil, etc.
4. **Image Recognition** - Upload food photos
5. **Order Placement** - "Order 2 samosas" directly from chat
6. **Nutrition Info** - Calorie counts, allergens
7. **Redis Cache** - For rate limiting in production

---

## 📝 Files Created

```
genai/
├── __init__.py
└── chatbot.py                    # AI logic with rate limiting

routes/
└── chatbot_routes.py             # API endpoints

templates/
├── user/
│   └── chatbot.html              # Chat UI
└── errors/
    └── chatbot_unavailable.html  # Error page

static/
├── js/
│   └── chatbot.js                # Frontend logic
└── css/
    └── chatbot.css               # Styling

Updated:
├── app.py                        # Registered chatbot_bp
├── config.py                     # Added GEMINI_API_KEY
├── requirements.txt              # Added google-generativeai
└── templates/user/dashboard.html # Added floating button
```

---

## ✅ Testing Checklist

- [ ] API key set in environment
- [ ] Dependencies installed
- [ ] Application restarted
- [ ] Login as employee
- [ ] See floating robot button on dashboard
- [ ] Click button → opens chatbot page
- [ ] Send message → get AI response
- [ ] Try quick suggestions
- [ ] Test rate limiting (send 11 messages quickly)
- [ ] Test long message (>500 chars)
- [ ] Test empty message
- [ ] Check mobile responsiveness

---

## 🎉 You're Done!

The AI chatbot is now fully integrated and ready to use!

**Access:** http://localhost:5000/chatbot/

**Questions?** Check the troubleshooting section above.
