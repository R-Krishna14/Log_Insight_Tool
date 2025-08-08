#!/usr/bin/env python3
"""
Quick test script for the new Gemini API key
"""

import sys
import os

# Add the current directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    # Import the Gemini configuration
    from gemini_config import GEMINI_API_KEY
    print(f"✅ Gemini API key loaded: {GEMINI_API_KEY[:10]}...{GEMINI_API_KEY[-4:]}")
    
    # Test the Gemini API
    import google.generativeai as genai
    
    # Configure the API
    genai.configure(api_key=GEMINI_API_KEY)        # Test with a simple prompt
        model = genai.GenerativeModel('gemini-1.5-flash')
    
    print("🧪 Testing Gemini API connection...")
    
    # Simple test prompt
    test_prompt = "Hello! Can you help me analyze log files? Please respond with 'Yes, I can help with log analysis.'"
    
    response = model.generate_content(test_prompt)
    
    print("🎉 SUCCESS! Gemini API is working!")
    print(f"📝 Response: {response.text}")
    
    # Test with a log analysis prompt
    print("\n🔍 Testing log analysis capabilities...")
    
    log_sample = """
    2024-01-15 10:30:45 ERROR [DatabaseConnection] Connection timeout after 30 seconds
    2024-01-15 10:30:46 WARN [UserService] User authentication failed for user: john@example.com
    2024-01-15 10:30:47 INFO [Application] Retrying database connection...
    """
    
    analysis_prompt = f"""
    Analyze this log sample and provide insights:
    
    {log_sample}
    
    Please identify:
    1. Issues found
    2. Potential causes
    3. Recommended actions
    """
    
    analysis_response = model.generate_content(analysis_prompt)
    print("📊 Log Analysis Response:")
    print(analysis_response.text)
    
    print("\n✅ All tests passed! Gemini integration is ready!")
    
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("💡 Make sure you've installed: pip install google-generativeai")
    
except Exception as e:
    print(f"❌ Error testing Gemini API: {e}")
    print("🔧 Troubleshooting steps:")
    print("1. Check if your API key is valid")
    print("2. Ensure the Generative Language API is enabled in Google Cloud")
    print("3. Verify your internet connection")
    print("4. Check API quotas and billing")
