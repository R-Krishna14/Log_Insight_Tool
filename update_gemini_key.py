#!/usr/bin/env python3
"""
Manual Gemini API Key Update Script
Use this to quickly update and test your Gemini API key
"""

def update_gemini_api_key():
    """Update the Gemini API key in gemini_config.py"""
    
    print("🔑 Gemini API Key Updater")
    print("=" * 40)
    
    # Get the new API key from user
    print("\n📝 Please provide your Gemini API key:")
    print("(You can get one from: https://aistudio.google.com/app/apikey)")
    
    # For this script, we'll use the key you provided
    # You can modify this line with your actual working API key
    new_api_key = "AIzaSyBqTtJgCAfK6b3AMJljUv-FG-MuWTE68JY"  # Replace with your actual key
    
    print(f"📋 Using API key: {new_api_key[:10]}...{new_api_key[-4:]}")
    
    # Update the gemini_config.py file
    config_content = f'''# Gemini API Configuration
# IMPORTANT: Keep this file secure and never commit to version control

# Your Google Gemini API Key (updated manually)
GEMINI_API_KEY = "{new_api_key}"

# Optional: Set as environment variable for the session
import os
os.environ['GEMINI_API_KEY'] = GEMINI_API_KEY
os.environ['GOOGLE_API_KEY'] = GEMINI_API_KEY  # Alternative name

print("🧠 Gemini API key configured successfully!")
print(f"🔑 Key format: {{GEMINI_API_KEY[:10]}}...{{GEMINI_API_KEY[-4:]}}")
print("✅ Ready for intelligent log analysis!")
'''
    
    try:
        with open('gemini_config.py', 'w') as f:
            f.write(config_content)
        print("✅ gemini_config.py updated successfully!")
        
        # Test the import
        try:
            import importlib
            import sys
            if 'gemini_config' in sys.modules:
                importlib.reload(sys.modules['gemini_config'])
            else:
                import gemini_config
            print("✅ Configuration imported successfully!")
        except Exception as e:
            print(f"⚠️  Warning: Could not import config: {e}")
            
    except Exception as e:
        print(f"❌ Error updating config: {e}")
        return False
    
    return True

def test_api_key():
    """Quick test of the API key"""
    print("\n🧪 Testing API key...")
    
    try:
        import google.generativeai as genai
        from gemini_config import GEMINI_API_KEY
        
        # Configure and test
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel('gemini-1.5-flash')
        response = model.generate_content("Hello! Are you working?")
        
        print("✅ API test successful!")
        print(f"📝 Response: {response.text[:100]}...")
        return True
        
    except Exception as e:
        print(f"❌ API test failed: {e}")
        return False

def main():
    """Main function"""
    print("🚀 Gemini API Integration Tool")
    print("=" * 50)
    
    # Update the API key
    if update_gemini_api_key():
        print("\n" + "="*50)
        
        # Test the API key
        if test_api_key():
            print("\n🎉 SUCCESS!")
            print("Your Gemini API key is configured and working!")
            print("\n📋 Next steps:")
            print("1. Run: streamlit run app.py")
            print("2. Open the web interface")
            print("3. Select 'Gemini' as AI provider")
            print("4. Test log analysis with AI assistance")
        else:
            print("\n❌ API key test failed.")
            print("📋 Please check:")
            print("1. API key is valid and active")
            print("2. Generative Language API is enabled")
            print("3. Billing is set up in Google Cloud")
            print("4. Internet connection is working")
    
    print("\n📖 For detailed setup instructions, see:")
    print("   GEMINI_API_KEY_SETUP.md")

if __name__ == "__main__":
    main()
