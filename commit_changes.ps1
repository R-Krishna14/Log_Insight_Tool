# PowerShell script to commit and push Enhanced Log Insight Assistant changes
# Run this script after installing Git

Write-Host "🚀 Enhanced Log Insight Assistant - Git Commit Helper" -ForegroundColor Green
Write-Host "=" * 60

# Check if Git is available
try {
    $gitVersion = & git --version 2>&1
    Write-Host "✅ Git found: $gitVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Git not found. Please install Git first:" -ForegroundColor Red
    Write-Host "   https://git-scm.com/download/win" -ForegroundColor Yellow
    Write-Host "   Or run: winget install --id Git.Git -e --source winget" -ForegroundColor Yellow
    exit 1
}

# Check if we're in a Git repository
if (-not (Test-Path ".git")) {
    Write-Host "❌ Not a Git repository. Initializing..." -ForegroundColor Yellow
    git init
    Write-Host "✅ Git repository initialized" -ForegroundColor Green
    
    $remoteUrl = Read-Host "Enter your GitHub repository URL (e.g., https://github.com/username/repo.git)"
    if ($remoteUrl) {
        git remote add origin $remoteUrl
        Write-Host "✅ Remote origin added: $remoteUrl" -ForegroundColor Green
    }
}

# Check Git configuration
$userName = & git config user.name 2>$null
$userEmail = & git config user.email 2>$null

if (-not $userName -or -not $userEmail) {
    Write-Host "⚙️ Git configuration needed" -ForegroundColor Yellow
    
    if (-not $userName) {
        $userName = Read-Host "Enter your name for Git commits"
        git config --global user.name $userName
    }
    
    if (-not $userEmail) {
        $userEmail = Read-Host "Enter your email for Git commits"
        git config --global user.email $userEmail
    }
    
    Write-Host "✅ Git configured: $userName <$userEmail>" -ForegroundColor Green
}

# Show current status
Write-Host "`n📊 Current Git Status:" -ForegroundColor Cyan
git status --short

# List new and modified files
Write-Host "`n📝 New Enhanced Features to be committed:" -ForegroundColor Cyan
$newFiles = @(
    "image_processor.py",
    "chat_interface.py", 
    "MULTI_INPUT_SETUP_GUIDE.md",
    "test_enhanced_features.py",
    "quick_test.py",
    "GIT_COMMIT_GUIDE.md",
    "commit_changes.ps1"
)

$modifiedFiles = @(
    "app.py",
    "requirements.txt",
    "index.html"
)

Write-Host "🆕 New files:" -ForegroundColor Green
foreach ($file in $newFiles) {
    if (Test-Path $file) {
        Write-Host "   ✅ $file" -ForegroundColor Green
    } else {
        Write-Host "   ⚠️ $file (not found)" -ForegroundColor Yellow
    }
}

Write-Host "`n📝 Modified files:" -ForegroundColor Blue
foreach ($file in $modifiedFiles) {
    if (Test-Path $file) {
        Write-Host "   ✅ $file" -ForegroundColor Blue
    } else {
        Write-Host "   ⚠️ $file (not found)" -ForegroundColor Yellow
    }
}

# Confirm before proceeding
Write-Host "`n🤔 Do you want to commit all these changes?" -ForegroundColor Yellow
$response = Read-Host "Type 'yes' to continue, anything else to cancel"

if ($response -ne "yes") {
    Write-Host "❌ Cancelled by user" -ForegroundColor Red
    exit 0
}

# Add all files
Write-Host "`n📦 Adding files to Git..." -ForegroundColor Cyan
git add .

# Show what will be committed
Write-Host "`n📋 Files staged for commit:" -ForegroundColor Cyan
git status --short --cached

# Commit with detailed message
$commitMessage = @"
🚀 Add multi-input support: Image OCR, Chat Interface, Enhanced UI

✨ New Features:
- 🖼️ Image/Screenshot upload with OCR text extraction
- 💬 Chat interface for direct log input and clipboard paste  
- 📄 Enhanced file upload with more formats (.csv support)
- 🎨 Modern tabbed UI with input method selection

🔧 Technical Enhancements:
- Multi-engine OCR support (EasyOCR, Tesseract, OpenCV)
- Real-time image preprocessing for better text extraction
- Incremental log building with chat history
- Improved error handling and user feedback

📚 Documentation:
- Comprehensive setup guide for new features
- Feature testing scripts and status verification
- Enhanced welcome screen with feature showcase

🐛 Bug Fixes:
- Fixed UnboundLocalError in sidebar variable scope
- Improved temporary file cleanup
- Better type handling for API keys
"@

Write-Host "`n💾 Committing changes..." -ForegroundColor Cyan
git commit -m $commitMessage

# Check if we have a remote
$remotes = & git remote 2>$null
if ($remotes -contains "origin") {
    Write-Host "`n🌐 Pushing to GitHub..." -ForegroundColor Cyan
    
    # Check current branch
    $currentBranch = & git branch --show-current 2>$null
    if (-not $currentBranch) {
        $currentBranch = "main"
        git checkout -b main
    }
    
    try {
        git push origin $currentBranch
        Write-Host "✅ Successfully pushed to GitHub!" -ForegroundColor Green
        
        # Show repository info
        $remoteUrl = & git config --get remote.origin.url
        Write-Host "`n🎉 Your enhanced Log Insight Assistant is now on GitHub:" -ForegroundColor Green
        Write-Host "   $remoteUrl" -ForegroundColor Cyan
        
    } catch {
        Write-Host "❌ Push failed. You may need to:" -ForegroundColor Red
        Write-Host "   1. Set up authentication (GitHub token or SSH)" -ForegroundColor Yellow
        Write-Host "   2. Create the repository on GitHub first" -ForegroundColor Yellow
        Write-Host "   3. Check your internet connection" -ForegroundColor Yellow
    }
} else {
    Write-Host "`n⚠️ No remote repository configured." -ForegroundColor Yellow
    Write-Host "To push to GitHub:" -ForegroundColor Yellow
    Write-Host "1. Create a repository on GitHub.com" -ForegroundColor Yellow
    Write-Host "2. Run: git remote add origin <your-repo-url>" -ForegroundColor Yellow
    Write-Host "3. Run: git push -u origin main" -ForegroundColor Yellow
}

Write-Host "`n✅ Git operations completed!" -ForegroundColor Green
Write-Host "📚 See GIT_COMMIT_GUIDE.md for detailed instructions" -ForegroundColor Cyan
