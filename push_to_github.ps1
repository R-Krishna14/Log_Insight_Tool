# PowerShell script to push Log Insight Tool to GitHub
# Run this script from the log_insight_tool directory

Write-Host "=== Log Insight Tool - GitHub Push Script ===" -ForegroundColor Green
Write-Host "Repository: https://github.com/R-Krishna14/Log_Insight_Tool.git" -ForegroundColor Cyan
Write-Host ""

# Set the working directory
$projectPath = "C:\Users\2168556\OneDrive - Cognizant\Desktop\VibeCoding\log_insight_tool"
Set-Location $projectPath

Write-Host "Current directory: $(Get-Location)" -ForegroundColor Yellow

# Initialize git repository if not already done
if (-not (Test-Path ".git")) {
    Write-Host "Initializing Git repository..." -ForegroundColor Yellow
    git init
    git branch -M main
} else {
    Write-Host "Git repository already exists." -ForegroundColor Green
}

# Add remote if not already added
$remoteUrl = "https://github.com/R-Krishna14/Log_Insight_Tool.git"
$existingRemote = git remote get-url origin 2>$null
if ($existingRemote -ne $remoteUrl) {
    Write-Host "Adding GitHub remote..." -ForegroundColor Yellow
    git remote remove origin 2>$null
    git remote add origin $remoteUrl
} else {
    Write-Host "GitHub remote already configured." -ForegroundColor Green
}

# Check git status
Write-Host "`nChecking git status..." -ForegroundColor Yellow
git status

# Stage all files
Write-Host "`nStaging all files..." -ForegroundColor Yellow
git add .

# Show what's staged
Write-Host "`nStaged files:" -ForegroundColor Yellow
git status --porcelain

# Create commit
$commitMessage = "Initial commit: Log Insight Tool v2.0 with Gemini Flash integration

Features:
- Updated to Gemini 1.5 Flash model for improved performance
- Comprehensive log analysis and insights generation
- Multiple output formats (HTML, Markdown, PDF)
- Interactive chat interface for log queries
- Image processing capabilities for screenshots/charts
- Batch processing for multiple log files
- Enhanced error handling and validation
- Docker support for containerized deployment
- Comprehensive documentation and setup guides

Technical Updates:
- Migrated from gemini-pro to gemini-1.5-flash model
- Updated API integration and configuration
- Enhanced parsing and analysis algorithms
- Improved user interface and experience
- Added comprehensive test suite
- Documentation for presentation and deployment"

Write-Host "`nCreating commit..." -ForegroundColor Yellow
git commit -m "$commitMessage"

# Push to GitHub
Write-Host "`nPushing to GitHub..." -ForegroundColor Yellow
Write-Host "Pushing to: $remoteUrl" -ForegroundColor Cyan

try {
    git push -u origin main
    Write-Host "`n✅ SUCCESS: Code pushed to GitHub successfully!" -ForegroundColor Green
    Write-Host "Repository URL: https://github.com/R-Krishna14/Log_Insight_Tool" -ForegroundColor Cyan
    Write-Host "`nNext steps:" -ForegroundColor Yellow
    Write-Host "1. Visit your GitHub repository to verify the upload"
    Write-Host "2. Add repository description and topics"
    Write-Host "3. Configure repository settings as needed"
    Write-Host "4. Share the repository link with your team"
} catch {
    Write-Host "`n❌ ERROR: Failed to push to GitHub" -ForegroundColor Red
    Write-Host "Error details: $_" -ForegroundColor Red
    Write-Host "`nTroubleshooting steps:" -ForegroundColor Yellow
    Write-Host "1. Verify your GitHub credentials"
    Write-Host "2. Check your internet connection"
    Write-Host "3. Ensure the repository exists on GitHub"
    Write-Host "4. Try running: git push -u origin main --verbose"
}

Write-Host "`n=== Push Script Complete ===" -ForegroundColor Green
