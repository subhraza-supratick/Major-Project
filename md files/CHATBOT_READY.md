# ✅ AI CHATBOT IS READY!

## 🎉 Setup Complete

Your API key has been configured in `config.py`:
```
AIzaSyBG6yPkluHJupgFZ85UmLenCzM9ec7WKrs
```

All dependencies installed ✅
All files created ✅
Chatbot initialized ✅

---

## 🚀 How to Use

### 1. Start Application:
```cmd
python run.py
```

### 2. Access Chatbot:

**Option A - Floating Button:**
- Login as employee
- Go to dashboard
- Click robot button (bottom-right corner)

**Option B - Direct URL:**
```
http://localhost:5000/chatbot/
```

---

## 💬 Try These Queries

```
"Show me breakfast items"
"What's under ₹50?"
"Recommend something healthy"
"Show vegetarian options"
"What goes well with biryani?"
"I'm allergic to nuts, what can I eat?"
"Compare samosa and upma"
```

---

## ✨ Features

✅ **Rate Limiting** - 10 requests/minute
✅ **Input Validation** - Max 500 characters
✅ **Context-Aware** - Knows your location & menu
✅ **Quick Suggestions** - 4 preset buttons
✅ **Typing Indicator** - Shows AI is thinking
✅ **Message History** - Scrollable chat
✅ **Responsive Design** - Works on mobile
✅ **Error Handling** - Graceful failures

---

## 📍 Where to Find It

### Employee Dashboard:
- Floating robot button (bottom-right)
- Always visible on dashboard

### Direct Access:
- `/chatbot/` route
- Only for employees (login required)

---

## 🔧 Configuration

API key is in `config.py` line 45:
```python
GEMINI_API_KEY = 'AIzaSyBG6yPkluHJupgFZ85UmLenCzM9ec7WKrs'
```

To change rate limit, edit `genai/chatbot.py` line 23:
```python
@rate_limit(max_requests=10, window_seconds=60)
```

---

## ✅ Everything Works!

Just run:
```cmd
python run.py
```

Then login and click the robot button! 🤖
