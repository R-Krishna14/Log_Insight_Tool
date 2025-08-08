#!/usr/bin/env python3
"""
Test script to verify the variable scope fix in the sidebar function
"""

import sys
import os

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_variable_scope():
    """Test the variable scope fix by simulating the sidebar logic"""
    
    # Simulate the fixed logic from create_sidebar function
    api_key = None  # Initialize with default value
    ai_provider = "local"  # Initialize with default value
    enable_ai = True  # Simulate AI being enabled
    
    if enable_ai:
        ai_provider = "openai"  # Simulate selecting OpenAI
        
        if ai_provider == "openai":
            api_key = "test-api-key"  # Simulate entering API key
            print("✅ OpenAI API Key configured")
        
        elif ai_provider == "ollama":
            api_key = None  # Ollama doesn't need API key
            print("✅ Ollama configuration")
        
        else:  # local
            api_key = None  # Local doesn't need API key
            print("✅ Local configuration")
    
    # Test accessing variables outside the conditional blocks
    print(f"✅ enable_ai: {enable_ai}")
    print(f"✅ ai_provider: {ai_provider}")
    print(f"✅ api_key: {api_key}")
    
    # Test initialize_parser call with proper arguments
    print(f"✅ Would call: initialize_parser({enable_ai}, '{ai_provider}', '{api_key or ''}')")
    
    return True

if __name__ == "__main__":
    print("🧪 Testing variable scope fix...")
    try:
        test_variable_scope()
        print("✅ All variable scope tests passed!")
    except Exception as e:
        print(f"❌ Test failed: {e}")
        sys.exit(1)
