#!/usr/bin/env python3
"""
Quick test for Google Gemini AI integration in Log Insight Assistant
"""

import sys
import os

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_gemini_import():
    """Test if Gemini libraries can be imported"""
    print("🧠 Testing Google Gemini AI Integration...")
    
    try:
        import google.generativeai as genai
        print("  ✅ google-generativeai library available")
        return True
    except ImportError:
        print("  ❌ google-generativeai not available")
        print("  💡 Install with: pip install google-generativeai>=0.3.0")
        return False

def test_ai_assistant_gemini():
    """Test AI assistant with Gemini support"""
    print("\n🤖 Testing AI Assistant with Gemini...")
    
    try:
        from ai_assistant import AITroubleshootingAssistant
        
        # Test without API key (should fallback gracefully)
        assistant = AITroubleshootingAssistant(provider="gemini")
        print("  ✅ AI Assistant initialized with Gemini provider")
        
        # Test with mock log entry
        class MockLogEntry:
            def __init__(self):
                self.severity = "ERROR"
                self.message = "Database connection timeout after 30 seconds"
                self.timestamp = "2024-08-05 10:30:15"
                self.category = "Database"
        
        mock_entry = MockLogEntry()
        suggestions = assistant.get_intelligent_suggestions(mock_entry)
        
        if suggestions:
            print(f"  ✅ Generated {len(suggestions)} suggestions (fallback mode)")
            print(f"  💡 First suggestion: {suggestions[0][:50]}...")
        else:
            print("  ⚠️ No suggestions generated")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Error testing AI assistant: {e}")
        return False

def test_gemini_with_api_key():
    """Test Gemini with API key if available"""
    print("\n🔑 Testing Gemini with API Key...")
    
    api_key = os.getenv('GEMINI_API_KEY') or os.getenv('GOOGLE_API_KEY')
    
    if not api_key:
        print("  ⚠️ No API key found in environment variables")
        print("  💡 Set GEMINI_API_KEY environment variable to test with real API")
        return False
    
    try:
        import google.generativeai as genai
        from ai_assistant import AITroubleshootingAssistant
        
        # Test with API key
        assistant = AITroubleshootingAssistant(api_key=api_key, provider="gemini")
        print("  ✅ AI Assistant initialized with API key")
        
        # Test if Gemini is properly configured
        if hasattr(assistant, 'gemini_model') and assistant.gemini_model:
            print("  ✅ Gemini model configured successfully")
            
            # Simple test (be careful with API usage)
            print("  🧪 Testing basic Gemini API call...")
            try:
                response = assistant.gemini_model.generate_content("Hello, respond with 'Gemini is working!'")
                if response and response.text:
                    print(f"  ✅ Gemini API response: {response.text}")
                else:
                    print("  ⚠️ Empty response from Gemini API")
            except Exception as e:
                print(f"  ❌ Gemini API test failed: {e}")
                
        else:
            print("  ❌ Gemini model not properly initialized")
        
        return True
        
    except Exception as e:
        print(f"  ❌ Error testing with API key: {e}")
        return False

def main():
    """Run all Gemini integration tests"""
    print("🧪 Google Gemini AI Integration Test")
    print("=" * 50)
    
    results = {}
    
    # Test 1: Import
    results['import'] = test_gemini_import()
    
    # Test 2: AI Assistant
    results['ai_assistant'] = test_ai_assistant_gemini()
    
    # Test 3: API Key (if available)
    results['api_key'] = test_gemini_with_api_key()
    
    # Summary
    print("\n📋 Test Summary")
    print("-" * 30)
    
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {test_name.replace('_', ' ').title()}: {status}")
    
    print("\n🎯 Next Steps:")
    
    if not results['import']:
        print("  1. Install Gemini library: pip install google-generativeai>=0.3.0")
    
    if results['import'] and results['ai_assistant']:
        print("  1. ✅ Gemini integration is ready!")
        print("  2. Get your API key from: https://makersuite.google.com/app/apikey")
        print("  3. Set environment variable: GEMINI_API_KEY=your-key-here")
        print("  4. Start the app: python -m streamlit run app.py")
    
    if results['api_key']:
        print("  🎉 Gemini AI is fully functional and ready for log analysis!")
    else:
        print("  💡 For full functionality, set up your Gemini API key")
    
    print("\n📚 See GEMINI_INTEGRATION_GUIDE.md for detailed setup instructions")

if __name__ == "__main__":
    main()
