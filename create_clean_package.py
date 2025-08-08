#!/usr/bin/env python3
"""
Clean ZIP Creator for Log Insight Tool
Creates a production-ready ZIP package for company portal submission
"""

import os
import zipfile
import shutil
from pathlib import Path

def create_clean_zip():
    """Create a clean ZIP file with only essential source code"""
    
    # Define paths
    current_dir = Path.cwd()
    desktop = Path.home() / "Desktop"
    zip_name = "Log_Insight_Tool.zip"
    zip_path = desktop / zip_name
    
    print("📦 Creating Log Insight Tool ZIP Package")
    print("=" * 50)
    print(f"📁 Source: {current_dir}")
    print(f"📦 Destination: {zip_path}")
    
    # Essential files to include
    essential_files = [
        "app.py",                    # Main Streamlit application
        "parser_utils.py",           # Log parsing utilities  
        "ai_assistant.py",           # AI integration
        "image_processor.py",        # OCR and image processing
        "chat_interface.py",         # Chat interface
        "requirements.txt",          # Dependencies
        "README.md",                # Documentation
        "gemini_config.py",         # Gemini configuration
        "start_app.bat",            # Windows launcher
        "Start_LIA.bat",            # Alternative launcher
        "Dockerfile",               # Container deployment
        "LICENSE"                   # License file
    ]
    
    # Essential directories
    essential_dirs = [
        "sample_logs",              # Sample log files
        "templates",                # Report templates
        "outputs"                   # Output directory (if exists)
    ]
    
    # Remove existing ZIP if it exists
    if zip_path.exists():
        zip_path.unlink()
        print("🗑️  Removed existing ZIP file")
    
    print("\n📋 Adding files to ZIP...")
    
    # Create ZIP file
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        
        # Add essential files
        files_added = 0
        for file_name in essential_files:
            file_path = current_dir / file_name
            if file_path.exists():
                zipf.write(file_path, file_name)
                print(f"   ✅ {file_name}")
                files_added += 1
            else:
                print(f"   ⚠️  {file_name} (not found)")
        
        # Add essential directories
        dirs_added = 0
        for dir_name in essential_dirs:
            dir_path = current_dir / dir_name
            if dir_path.exists() and dir_path.is_dir():
                for file_path in dir_path.rglob('*'):
                    if file_path.is_file():
                        # Create relative path for ZIP
                        relative_path = file_path.relative_to(current_dir)
                        zipf.write(file_path, str(relative_path))
                print(f"   ✅ {dir_name}/ (directory)")
                dirs_added += 1
            else:
                print(f"   ⚠️  {dir_name}/ (not found)")
        
        # Add project info
        project_info = f"""# Log Insight Assistant - Clean Source Package

## 📁 Package Contents

This ZIP contains only the essential source code files for the Log Insight Assistant project.

### Core Files:
- app.py: Main Streamlit application
- parser_utils.py: Log parsing utilities
- ai_assistant.py: AI integration (Gemini Flash)
- image_processor.py: OCR and image processing
- chat_interface.py: Chat-based log input
- requirements.txt: Python dependencies

### Configuration:
- gemini_config.py: Gemini AI configuration
- start_app.bat: Windows launcher script
- Dockerfile: Container deployment

### Sample Data:
- sample_logs/: Example log files
- templates/: Report templates

## 🚀 Quick Start:

1. Extract all files
2. Install dependencies: `pip install -r requirements.txt`  
3. Run application: `streamlit run app.py`

## 🧠 AI Features:
- Gemini 1.5 Flash integration for fast, intelligent analysis
- Multi-provider AI support
- Context-aware troubleshooting suggestions

Package created: {zip_path.name}
Files included: Clean source code only (no cache/temp files)
"""
        
        # Add project info to ZIP
        zipf.writestr("PROJECT_INFO.md", project_info)
        print("   ✅ PROJECT_INFO.md (generated)")
    
    # Get ZIP file info
    zip_size = zip_path.stat().st_size
    zip_size_mb = zip_size / (1024 * 1024)
    
    print(f"\n📊 Package Summary:")
    print(f"   📦 File: {zip_path.name}")
    print(f"   📍 Location: {zip_path}")
    print(f"   📏 Size: {zip_size_mb:.2f} MB")
    print(f"   📁 Files: {files_added} files + {dirs_added} directories")
    
    print(f"\n🎉 Clean source code package created successfully!")
    print(f"✅ Ready for company portal upload!")
    
    return str(zip_path)

if __name__ == "__main__":
    try:
        zip_path = create_clean_zip()
        print(f"\n📍 ZIP Location: {zip_path}")
    except Exception as e:
        print(f"❌ Error creating ZIP: {e}")
