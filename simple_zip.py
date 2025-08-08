import zipfile
import os
from pathlib import Path

print("Creating ZIP package...")

# Get desktop path
desktop = Path.home() / "Desktop"
zip_path = desktop / "Log_Insight_Tool.zip"

print(f"ZIP will be created at: {zip_path}")

# Essential files
files = ["app.py", "parser_utils.py", "ai_assistant.py", "requirements.txt", "README.md", "gemini_config.py"]

# Create ZIP
with zipfile.ZipFile(zip_path, 'w') as zipf:
    for file in files:
        if os.path.exists(file):
            zipf.write(file)
            print(f"Added: {file}")
    
    # Add sample_logs directory if it exists
    if os.path.exists("sample_logs"):
        for root, dirs, files_in_dir in os.walk("sample_logs"):
            for file in files_in_dir:
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path)
                zipf.write(file_path, arcname)
        print("Added: sample_logs/")

print(f"ZIP created successfully at: {zip_path}")
print(f"Size: {os.path.getsize(zip_path)} bytes")
