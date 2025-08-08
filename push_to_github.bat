@echo off
echo === Log Insight Tool - GitHub Push Script ===
echo Repository: https://github.com/R-Krishna14/Log_Insight_Tool.git
echo.

cd /d "C:\Users\2168556\OneDrive - Cognizant\Desktop\VibeCoding\log_insight_tool"

echo Current directory: %CD%
echo.

echo Initializing Git repository...
git init
git branch -M main

echo Adding GitHub remote...
git remote remove origin 2>nul
git remote add origin https://github.com/R-Krishna14/Log_Insight_Tool.git

echo.
echo Checking git status...
git status

echo.
echo Staging all files...
git add .

echo.
echo Creating commit...
git commit -m "Initial commit: Log Insight Tool v2.0 with Gemini Flash integration - Updated to Gemini 1.5 Flash model for improved performance - Comprehensive log analysis and insights generation - Multiple output formats (HTML, Markdown, PDF) - Interactive chat interface and batch processing - Enhanced error handling and Docker support"

echo.
echo Pushing to GitHub...
git push -u origin main

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ✅ SUCCESS: Code pushed to GitHub successfully!
    echo Repository URL: https://github.com/R-Krishna14/Log_Insight_Tool
    echo.
    echo Next steps:
    echo 1. Visit your GitHub repository to verify the upload
    echo 2. Add repository description and topics
    echo 3. Configure repository settings as needed
    echo 4. Share the repository link with your team
) else (
    echo.
    echo ❌ ERROR: Failed to push to GitHub
    echo Please check your GitHub credentials and internet connection
    echo Try running the commands manually if needed
)

echo.
echo === Push Script Complete ===
pause
