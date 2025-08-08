"""
Start script for Log Insight Tool
This script ensures the correct Python environment and dependencies
"""
import subprocess
import sys
import os

def main():
    """Start the Log Insight Tool application"""
    print("Starting Log Insight Tool...")
    
    # First ensure all dependencies are installed
    print("Checking dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencies installed")
    except Exception as e:
        print(f"⚠️ Warning: Could not install dependencies: {e}")
    
    # Then try to start the Streamlit app
    print("Launching Streamlit app...")
    try:
        # Start Streamlit directly
        subprocess.call([sys.executable, "-m", "streamlit", "run", "app.py"])
    except Exception as e:
        print(f"❌ Error starting app: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure Streamlit is installed: pip install streamlit")
        print("2. Check if Python is in your PATH")
        print("3. Try running: python -m streamlit run app.py")
        
        # Prompt to install Streamlit if needed
        choice = input("\nWould you like to install Streamlit now? (y/n): ")
        if choice.lower() == 'y':
            try:
                subprocess.check_call([sys.executable, "-m", "pip", "install", "streamlit"])
                print("✅ Streamlit installed. Trying to start app again...")
                subprocess.call([sys.executable, "-m", "streamlit", "run", "app.py"])
            except Exception as e2:
                print(f"❌ Could not install Streamlit: {e2}")

if __name__ == "__main__":
    main()
