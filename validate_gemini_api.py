#!/usr/bin/env python3
"""
Gemini API Key Validator and Troubleshooter
"""

import sys
import os
import re

def validate_api_key_format(api_key):
    """Validate the API key format"""
    if not api_key:
        return False, "API key is empty"
    
    if not api_key.startswith('AIza'):
        return False, "API key should start with 'AIza'"
    
    if len(api_key) != 39:
        return False, f"API key should be 39 characters long, got {len(api_key)}"
    
    # Check for valid characters (alphanumeric, hyphens, underscores)
    if not re.match(r'^[A-Za-z0-9_-]+$', api_key):
        return False, "API key contains invalid characters"
    
    return True, "API key format is valid"

def test_gemini_api():
    """Test Gemini API with detailed diagnostics"""
    print("🔍 Gemini API Key Validator")
    print("=" * 50)
    
    # Step 1: Load API key
    try:
        from gemini_config import GEMINI_API_KEY
        print(f"✅ API key loaded: {GEMINI_API_KEY[:10]}...{GEMINI_API_KEY[-4:]}")
    except ImportError:
        print("❌ Could not import gemini_config.py")
        print("💡 Make sure the file exists and contains GEMINI_API_KEY")
        return
    except Exception as e:
        print(f"❌ Error loading API key: {e}")
        return
    
    # Step 2: Validate format
    is_valid, message = validate_api_key_format(GEMINI_API_KEY)
    if is_valid:
        print(f"✅ {message}")
    else:
        print(f"❌ {message}")
        return
    
    # Step 3: Check dependencies
    try:
        import google.generativeai as genai
        print("✅ google-generativeai package is installed")
    except ImportError:
        print("❌ google-generativeai package not found")
        print("💡 Install with: pip install google-generativeai")
        return
    
    # Step 4: Test API connection
    try:
        print("🧪 Testing API connection...")
        genai.configure(api_key=GEMINI_API_KEY)
        
        # Try to list models to test API access
        models = list(genai.list_models())
        print(f"✅ API connection successful! Found {len(models)} available models")                # Test content generation
                model = genai.GenerativeModel('gemini-1.5-flash')
        response = model.generate_content("Say 'Hello, Log Insight Tool!' if you can help with log analysis.")
        
        print("✅ Content generation successful!")
        print(f"📝 Response: {response.text}")
        
        print("\n🎉 SUCCESS! Gemini API is fully functional!")
        print("🚀 Ready to integrate with Log Insight Tool!")
        
    except Exception as e:
        error_str = str(e)
        print(f"❌ API Error: {error_str}")
        
        # Provide specific troubleshooting
        if "API key not valid" in error_str:
            print("\n🔧 API Key Issues:")
            print("1. Generate a new API key at: https://aistudio.google.com/app/apikey")
            print("2. Make sure you're signed in with the correct Google account")
            print("3. Copy the key immediately after generation")
            
        elif "has not been used" in error_str:
            print("\n🔧 API Not Enabled:")
            print("1. Go to: https://console.cloud.google.com/apis/library/generativelanguage.googleapis.com")
            print("2. Click 'Enable' to activate the Generative Language API")
            
        elif "quota" in error_str.lower():
            print("\n🔧 Quota Issues:")
            print("1. Check your usage at: https://console.cloud.google.com/apis/dashboard")
            print("2. Consider upgrading your plan if you've exceeded free limits")
            
        elif "billing" in error_str.lower():
            print("\n🔧 Billing Issues:")
            print("1. Enable billing at: https://console.cloud.google.com/billing")
            print("2. Even free tier requires billing setup")
            
        else:
            print("\n🔧 General Troubleshooting:")
            print("1. Check your internet connection")
            print("2. Verify the API key is recent (not expired)")
            print("3. Try regenerating the API key")

if __name__ == "__main__":
    test_gemini_api()
