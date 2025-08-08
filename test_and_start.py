#!/usr/bin/env python3
"""
Simple test to verify Streamlit installation and start the app
"""

import sys
import os
import subprocess

def test_streamlit():
    """Test Streamlit installation"""
    try:
        import streamlit as st
        print(f"✅ Streamlit {st.__version__} is installed")
        return True
    except ImportError as e:
        print(f"❌ Streamlit not installed: {e}")
        return False

def test_dependencies():
    """Test if all required packages are available"""
    required_packages = [
        'streamlit', 'pandas', 'plotly', 'openai', 'anthropic'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - NOT FOUND")
            missing.append(package)
    
    return len(missing) == 0

def start_app():
    """Start the Streamlit app"""
    print("\n🚀 Starting Log Insight Assistant...")
    print("📍 URL: http://localhost:8501")
    print("🛑 Press Ctrl+C to stop\n")
    
    try:
        # Use sys.executable to get the current Python interpreter
        cmd = [sys.executable, "-m", "streamlit", "run", "app.py", "--server.port", "8501"]
        subprocess.run(cmd, check=True)
    except KeyboardInterrupt:
        print("\n👋 Shutting down...")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error starting app: {e}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    print("🧪 Testing Log Insight Assistant Setup...")
    print("=" * 50)
    
    if test_streamlit() and test_dependencies():
        print("\n✅ All dependencies are available!")
        print("=" * 50)
        start_app()
    else:
        print("\n❌ Some dependencies are missing!")
        print("Please install missing packages using:")
        print('pip install streamlit pandas plotly openai anthropic')
