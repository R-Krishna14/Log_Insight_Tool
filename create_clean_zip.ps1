# Clean Source Code ZIP Creator
# Creates a clean ZIP file with only essential project files

$ProjectName = "Log_Insight_Tool"
$SourceDir = "c:\Users\2168556\OneDrive - Cognizant\Desktop\VibeCoding\log_insight_tool"
$DesktopPath = [Environment]::GetFolderPath("Desktop")
$ZipPath = "$DesktopPath\$ProjectName.zip"
$TempDir = "$env:TEMP\$ProjectName"

Write-Host "🗂️  Creating clean source code package..." -ForegroundColor Green
Write-Host "📁 Source: $SourceDir" -ForegroundColor Yellow
Write-Host "📦 Destination: $ZipPath" -ForegroundColor Yellow

# Remove existing ZIP if it exists
if (Test-Path $ZipPath) {
    Remove-Item $ZipPath -Force
    Write-Host "🗑️  Removed existing ZIP file" -ForegroundColor Yellow
}

# Remove temp directory if it exists
if (Test-Path $TempDir) {
    Remove-Item $TempDir -Recurse -Force
}

# Create temp directory
New-Item -ItemType Directory -Path $TempDir -Force | Out-Null

# Define essential files to include
$EssentialFiles = @(
    "app.py",
    "parser_utils.py", 
    "ai_assistant.py",
    "image_processor.py",
    "chat_interface.py",
    "requirements.txt",
    "README.md",
    "Dockerfile",
    "LICENSE",
    "start_app.bat",
    "Start_LIA.bat"
)

# Define essential directories to include (with their contents)
$EssentialDirs = @(
    "sample_logs",
    "templates",
    "outputs"
)

# Define documentation files
$DocumentationFiles = @(
    "GEMINI_INTEGRATION_COMPLETE.md",
    "GEMINI_FLASH_UPDATE.md", 
    "MULTI_INPUT_SETUP_GUIDE.md",
    "GEMINI_INTEGRATION_GUIDE.md",
    "API_KEY_TROUBLESHOOTING.md"
)

Write-Host "📋 Copying essential files..." -ForegroundColor Cyan

# Copy essential Python files
foreach ($file in $EssentialFiles) {
    $sourcePath = Join-Path $SourceDir $file
    $destPath = Join-Path $TempDir $file
    
    if (Test-Path $sourcePath) {
        Copy-Item $sourcePath $destPath -Force
        Write-Host "   ✅ $file" -ForegroundColor Green
    } else {
        Write-Host "   ⚠️  $file (not found)" -ForegroundColor Yellow
    }
}

# Copy essential directories
foreach ($dir in $EssentialDirs) {
    $sourcePath = Join-Path $SourceDir $dir
    $destPath = Join-Path $TempDir $dir
    
    if (Test-Path $sourcePath) {
        Copy-Item $sourcePath $destPath -Recurse -Force
        Write-Host "   ✅ $dir/ (directory)" -ForegroundColor Green
    } else {
        Write-Host "   ⚠️  $dir/ (not found)" -ForegroundColor Yellow
    }
}

# Copy documentation files
Write-Host "📚 Copying documentation..." -ForegroundColor Cyan
$docsDir = Join-Path $TempDir "docs"
New-Item -ItemType Directory -Path $docsDir -Force | Out-Null

foreach ($file in $DocumentationFiles) {
    $sourcePath = Join-Path $SourceDir $file
    $destPath = Join-Path $docsDir $file
    
    if (Test-Path $sourcePath) {
        Copy-Item $sourcePath $destPath -Force
        Write-Host "   ✅ docs/$file" -ForegroundColor Green
    }
}

# Create a clean project structure info file
$projectInfo = @"
# Log Insight Assistant - Source Code Package

## 📁 Project Structure

### Core Application Files:
- app.py                    # Main Streamlit application
- parser_utils.py           # Log parsing utilities
- ai_assistant.py           # AI integration (Gemini, OpenAI, etc.)
- image_processor.py        # OCR and image processing
- chat_interface.py         # Chat-based log input

### Configuration & Setup:
- requirements.txt          # Python dependencies
- start_app.bat            # Windows launch script
- Dockerfile              # Container deployment

### Sample Data:
- sample_logs/             # Sample log files for testing
- templates/              # Report templates
- outputs/               # Generated reports location

### Documentation:
- docs/                   # Complete documentation
- README.md              # Project overview

## 🚀 Quick Start:

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Run the application:
   ```
   streamlit run app.py
   ```
   OR double-click: start_app.bat

3. Configure AI (optional):
   - Enable AI in sidebar
   - Add Gemini API key for intelligent suggestions

## 🧠 AI Features:
- Google Gemini 1.5 Flash integration
- Multi-provider support (OpenAI, Anthropic, Ollama)
- Context-aware troubleshooting suggestions

## 📊 Input Methods:
- File upload (.txt, .log, .json, .csv)
- Image/Screenshot upload with OCR
- Chat-based log input

Generated: $(Get-Date -Format "yyyy-MM-dd HH:mm:ss")
Package: Clean source code only (no cache/temp files)
"@

$projectInfo | Out-File -FilePath (Join-Path $TempDir "PROJECT_INFO.md") -Encoding UTF8

# Create the ZIP file
Write-Host "📦 Creating ZIP archive..." -ForegroundColor Cyan
try {
    Compress-Archive -Path "$TempDir\*" -DestinationPath $ZipPath -Force
    Write-Host "✅ ZIP file created successfully!" -ForegroundColor Green
    
    # Get file size
    $zipSize = (Get-Item $ZipPath).Length
    $zipSizeMB = [math]::Round($zipSize / 1MB, 2)
    
    Write-Host "📊 Package Information:" -ForegroundColor Cyan
    Write-Host "   📦 File: $ZipPath" -ForegroundColor White
    Write-Host "   📏 Size: $zipSizeMB MB" -ForegroundColor White
    
    # Count files in ZIP
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $zip = [System.IO.Compression.ZipFile]::OpenRead($ZipPath)
    $fileCount = $zip.Entries.Count
    $zip.Dispose()
    
    Write-Host "   📁 Files: $fileCount items" -ForegroundColor White
    
} catch {
    Write-Host "❌ Error creating ZIP file: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

# Clean up temp directory
Remove-Item $TempDir -Recurse -Force

Write-Host "`n🎉 Clean source code package created!" -ForegroundColor Green
Write-Host "📍 Location: $ZipPath" -ForegroundColor Yellow
Write-Host "📋 Contents: Essential source code only (no cache, temp, or test files)" -ForegroundColor Yellow

# Ask if user wants to open the desktop folder
Write-Host "`n🗂️  Would you like to open the Desktop folder? (Y/N): " -ForegroundColor Cyan -NoNewline
# Note: In automation, we'll just show the completion message
Write-Host "`n✅ Package ready for upload to company portal!" -ForegroundColor Green
