#!/usr/bin/env python3
"""
Gemini Flash Model Test Script
Tests the new API key with Gemini 1.5 Flash model
"""

import sys
import os

def test_gemini_flash():
    """Test Gemini Flash model with the new API key"""
    print("🚀 Testing Gemini 1.5 Flash Model")
    print("=" * 50)
    
    # Test 1: Load API key
    try:
        from gemini_config import GEMINI_API_KEY
        print(f"✅ API key loaded: {GEMINI_API_KEY[:10]}...{GEMINI_API_KEY[-4:]}")
        print(f"📏 Key length: {len(GEMINI_API_KEY)} characters")
    except ImportError:
        print("❌ Could not import gemini_config.py")
        return False
    except Exception as e:
        print(f"❌ Error loading API key: {e}")
        return False
    
    # Test 2: Import Google Generative AI
    try:
        import google.generativeai as genai
        print("✅ google-generativeai package imported successfully")
    except ImportError:
        print("❌ google-generativeai package not found")
        print("💡 Install with: pip install google-generativeai")
        return False
    
    # Test 3: Configure and test API
    try:
        print("🔧 Configuring Gemini API...")
        genai.configure(api_key=GEMINI_API_KEY)
        
        print("🤖 Initializing Gemini 1.5 Flash model...")
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        print("💬 Testing basic conversation...")
        response = model.generate_content("Hello! Can you help me analyze log files?")
        
        if response and response.text:
            print("✅ SUCCESS! Gemini Flash is working!")
            print(f"📝 Response: {response.text}")
            
            # Test with a log analysis example
            print("\n🔍 Testing log analysis capabilities...")
            log_test = """
            2024-01-15 10:30:45 ERROR [DatabaseConnection] Connection timeout after 30 seconds
            2024-01-15 10:30:46 WARN [UserService] User authentication failed for user: admin@example.com
            """
            
            analysis_prompt = f"Analyze this log and suggest solutions:\n{log_test}"
            analysis_response = model.generate_content(analysis_prompt)
            
            if analysis_response and analysis_response.text:
                print("✅ Log analysis test successful!")
                print(f"📊 Analysis: {analysis_response.text[:200]}...")
            else:
                print("⚠️ Log analysis test returned empty response")
            
            return True
        else:
            print("❌ API test failed: Empty response")
            return False
            
    except Exception as e:
        error_str = str(e)
        print(f"❌ API Error: {error_str}")
        
        # Provide specific troubleshooting
        if "API key not valid" in error_str or "API_KEY_INVALID" in error_str:
            print("\n🔧 API Key Issues:")
            print("1. Your API key may be invalid or expired")
            print("2. Make sure you copied the full key correctly")
            print("3. Generate a new key at: https://aistudio.google.com/app/apikey")
            
        elif "permission" in error_str.lower() or "403" in error_str:
            print("\n🔧 Permission Issues:")
            print("1. Enable the Generative Language API at:")
            print("   https://console.cloud.google.com/apis/library/generativelanguage.googleapis.com")
            print("2. Make sure billing is enabled (even for free tier)")
            
        elif "quota" in error_str.lower() or "429" in error_str:
            print("\n🔧 Quota Issues:")
            print("1. You may have exceeded rate limits")
            print("2. Wait a few minutes and try again")
            print("3. Check your quota at: https://console.cloud.google.com/apis/dashboard")
            
        elif "model" in error_str.lower():
            print("\n🔧 Model Issues:")
            print("1. Gemini 1.5 Flash might not be available in your region")
            print("2. Try using 'gemini-pro' instead")
            print("3. Check available models in Google AI Studio")
            
        else:
            print(f"\n🔧 General Error: {error_str}")
            print("1. Check your internet connection")
            print("2. Verify the API key is recent and valid")
            print("3. Try regenerating the API key")
        
        return False

def test_ai_assistant_integration():
    """Test integration with AI assistant"""
    print("\n🤖 Testing AI Assistant Integration...")
    
    try:
        from ai_assistant import AITroubleshootingAssistant
        from gemini_config import GEMINI_API_KEY
        
        # Create assistant with Flash model
        assistant = AITroubleshootingAssistant(api_key=GEMINI_API_KEY, provider="gemini")
        print("✅ AI assistant created successfully")
        print(f"🔧 Provider: {assistant.provider}")
        print(f"🔑 Has API key: {bool(assistant.api_key)}")
        print(f"🤖 Model initialized: {assistant.gemini_model is not None}")
        
        return True
        
    except Exception as e:
        print(f"❌ AI assistant integration failed: {e}")
        return False

def main():
    """Main test function"""
    print("🧪 Gemini 1.5 Flash Integration Test")
    print("🔑 API Key: AIzaSyBqTtJgCAfK6b3AMJljUv-FG-MuWTE68JY")
    print("🆔 Model: gemini-1.5-flash")
    print("=" * 60)
    
    # Run tests
    api_test_passed = test_gemini_flash()
    integration_test_passed = test_ai_assistant_integration()
    
    # Summary
    print("\n" + "=" * 60)
    print("📋 TEST SUMMARY")
    print("=" * 60)
    
    if api_test_passed:
        print("✅ Gemini Flash API: WORKING")
    else:
        print("❌ Gemini Flash API: FAILED")
    
    if integration_test_passed:
        print("✅ AI Assistant Integration: WORKING")
    else:
        print("❌ AI Assistant Integration: FAILED")
    
    if api_test_passed and integration_test_passed:
        print("\n🎉 ALL TESTS PASSED!")
        print("🚀 Your Gemini Flash integration is ready!")
        print("\n📋 Next steps:")
        print("1. Run: streamlit run app.py")
        print("2. Select 'Gemini' as AI provider")
        print("3. Upload a log file and test AI suggestions")
    else:
        print("\n⚠️ SOME TESTS FAILED")
        print("🔧 Please fix the issues above before using the app")
    
    print(f"\n🌟 Gemini 1.5 Flash Benefits:")
    print("- ⚡ Faster response times")
    print("- 💰 Lower cost per request")
    print("- 🆓 Better free tier compatibility")
    print("- 🧠 Same quality analysis as Pro")

if __name__ == "__main__":
    main()
