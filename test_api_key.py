#!/usr/bin/env python3
"""
Simple test to verify Gemini API key integration
"""

print("🧠 Testing Gemini AI with your API key...")

# Load the API key
try:
    exec(open('gemini_config.py').read())
    print("✅ API key loaded successfully")
except Exception as e:
    print(f"❌ Error loading API key: {e}")
    exit(1)

# Test Gemini import
try:
    import google.generativeai as genai
    print("✅ Google Generative AI library imported")
except ImportError as e:
    print(f"❌ Import error: {e}")
    exit(1)

# Test API key configuration
try:
    import os
    api_key = os.environ.get('GEMINI_API_KEY')
    if api_key:
        genai.configure(api_key=api_key)
        print("✅ Gemini API configured")
        
        # Test model initialization
        model = genai.GenerativeModel('gemini-pro')
        print("✅ Gemini Pro model initialized")
        
        # Simple test
        print("🧪 Testing API connection...")
        response = model.generate_content("Say 'Hello from Gemini!'")
        
        if response and response.text:
            print(f"🎉 SUCCESS! Gemini responded: {response.text}")
        else:
            print("⚠️ Empty response from Gemini")
            
    else:
        print("❌ API key not found in environment")
        
except Exception as e:
    print(f"❌ Error testing Gemini: {e}")

print("\n🚀 If you see 'SUCCESS!' above, Gemini AI is ready for your Log Insight Assistant!")
