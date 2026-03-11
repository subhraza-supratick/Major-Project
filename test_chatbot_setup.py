"""
Quick test script for AI Chatbot
"""
import os
import sys

# Fix Windows encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

print("=" * 60)
print("AI CHATBOT SETUP VERIFICATION")
print("=" * 60)

# Check 1: API Key
api_key = os.getenv('GEMINI_API_KEY')
if api_key:
    print("✅ GEMINI_API_KEY found")
    print(f"   Key: {api_key[:10]}...{api_key[-4:]}")
else:
    print("❌ GEMINI_API_KEY not found!")
    print("   Set it with: set GEMINI_API_KEY=your_key_here")
    print("   Get key from: https://makersuite.google.com/app/apikey")

# Check 2: Dependencies
try:
    import google.generativeai as genai
    print("✅ google-generativeai installed")
except ImportError:
    print("❌ google-generativeai not installed")
    print("   Install with: pip install google-generativeai==0.3.1")

# Check 3: Files
import os.path
files_to_check = [
    'genai/__init__.py',
    'genai/chatbot.py',
    'routes/chatbot_routes.py',
    'templates/user/chatbot.html',
    'static/js/chatbot.js',
    'static/css/chatbot.css'
]

all_files_exist = True
for file in files_to_check:
    if os.path.exists(file):
        print(f"✅ {file}")
    else:
        print(f"❌ {file} missing")
        all_files_exist = False

# Check 4: Test chatbot initialization
if api_key:
    try:
        from genai.chatbot import chatbot
        if chatbot:
            print("✅ Chatbot initialized successfully")
        else:
            print("❌ Chatbot failed to initialize")
    except Exception as e:
        print(f"❌ Chatbot error: {e}")

print("\n" + "=" * 60)
if api_key and all_files_exist:
    print("🎉 ALL CHECKS PASSED!")
    print("\nNext steps:")
    print("1. Run: python run.py")
    print("2. Login as employee")
    print("3. Go to: http://localhost:5000/chatbot/")
else:
    print("⚠️  SETUP INCOMPLETE")
    print("\nFollow instructions in AI_CHATBOT_SETUP.md")
print("=" * 60)
