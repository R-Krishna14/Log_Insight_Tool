#!/usr/bin/env python3
"""
App.py Diagnostic Tool
Checks for common issues that prevent the Streamlit app from running
"""

import sys
import os
import importlib.util
import traceback

def check_imports():
    """Check if all required modules can be imported"""
    print("🔍 Checking imports...")
    
    required_modules = [
        ('streamlit', 'streamlit'),
        ('pandas', 'pandas'), 
        ('json', 'json'),
        ('datetime', 'datetime'),
        ('tempfile', 'tempfile'),
        ('plotly.graph_objects', 'plotly'),
        ('plotly.express', 'plotly')
    ]
    
    optional_modules = [
        ('image_processor', 'Image processing features'),
        ('chat_interface', 'Chat interface features'),
        ('google.generativeai', 'Gemini AI integration'),
        ('PIL', 'Image processing (Pillow)')
    ]
    
    missing_required = []
    missing_optional = []
    
    # Check required modules
    for module_name, package_name in required_modules:
        try:
            __import__(module_name)
            print(f"✅ {module_name} - OK")
        except ImportError as e:
            print(f"❌ {module_name} - MISSING")
            missing_required.append(package_name)
    
    # Check optional modules
    for module_name, description in optional_modules:
        try:
            __import__(module_name)
            print(f"✅ {module_name} - OK ({description})")
        except ImportError:
            print(f"⚠️  {module_name} - OPTIONAL ({description})")
            missing_optional.append(module_name)
    
    return missing_required, missing_optional

def check_project_files():
    """Check if required project files exist"""
    print("\n📁 Checking project files...")
    
    required_files = [
        'app.py',
        'parser_utils.py',
        'requirements.txt'
    ]
    
    optional_files = [
        'image_processor.py',
        'chat_interface.py', 
        'ai_assistant.py',
        'gemini_config.py'
    ]
    
    missing_files = []
    
    for file_name in required_files:
        if os.path.exists(file_name):
            print(f"✅ {file_name} - Found")
        else:
            print(f"❌ {file_name} - MISSING")
            missing_files.append(file_name)
    
    for file_name in optional_files:
        if os.path.exists(file_name):
            print(f"✅ {file_name} - Found (optional)")
        else:
            print(f"⚠️  {file_name} - Not found (optional)")
    
    return missing_files

def check_syntax():
    """Check if app.py has syntax errors"""
    print("\n🔧 Checking app.py syntax...")
    
    try:
        with open('app.py', 'r', encoding='utf-8') as f:
            source_code = f.read()
        
        # Try to compile the code
        compile(source_code, 'app.py', 'exec')
        print("✅ app.py - No syntax errors found")
        return True
        
    except SyntaxError as e:
        print(f"❌ app.py - Syntax error found:")
        print(f"   Line {e.lineno}: {e.text}")
        print(f"   Error: {e.msg}")
        return False
    except Exception as e:
        print(f"❌ app.py - Error reading file: {e}")
        return False

def check_streamlit_config():
    """Check Streamlit configuration"""
    print("\n⚙️ Checking Streamlit configuration...")
    
    try:
        import streamlit as st
        print("✅ Streamlit import - OK")
        
        # Check if we can run basic Streamlit commands
        print("✅ Streamlit is properly installed")
        return True
        
    except Exception as e:
        print(f"❌ Streamlit configuration error: {e}")
        return False

def main():
    """Main diagnostic function"""
    print("🩺 Log Insight Assistant - App Diagnostic Tool")
    print("=" * 60)
    
    # Check current directory
    print(f"📂 Working directory: {os.getcwd()}")
    print(f"🐍 Python version: {sys.version}")
    
    # Run checks
    missing_required, missing_optional = check_imports()
    missing_files = check_project_files()
    syntax_ok = check_syntax()
    streamlit_ok = check_streamlit_config()
    
    # Summary
    print("\n" + "=" * 60)
    print("📋 DIAGNOSTIC SUMMARY")
    print("=" * 60)
    
    if missing_required:
        print("❌ BLOCKING ISSUES:")
        print("   Missing required packages:")
        for package in missing_required:
            print(f"   - {package}")
        print("   💡 Install with: pip install " + " ".join(missing_required))
    
    if missing_files:
        print("❌ MISSING FILES:")
        for file in missing_files:
            print(f"   - {file}")
    
    if not syntax_ok:
        print("❌ SYNTAX ERRORS: Fix syntax errors in app.py")
    
    if not streamlit_ok:
        print("❌ STREAMLIT ISSUES: Check Streamlit installation")
    
    if missing_optional:
        print("\n⚠️  OPTIONAL FEATURES UNAVAILABLE:")
        for module in missing_optional:
            print(f"   - {module}")
    
    # Final verdict
    all_ok = not missing_required and not missing_files and syntax_ok and streamlit_ok
    
    if all_ok:
        print("\n🎉 ALL CHECKS PASSED!")
        print("✅ Your app should run successfully")
        print("🚀 Try: streamlit run app.py")
    else:
        print("\n⚠️  ISSUES FOUND")
        print("🔧 Fix the issues above before running the app")
    
    return all_ok

if __name__ == "__main__":
    main()
