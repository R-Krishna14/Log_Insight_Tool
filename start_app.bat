@echo off
echo 🚀 Starting Log Insight Tool with Gemini Integration
echo.
echo 📋 Configuration Check:
python -c "from gemini_config import GEMINI_API_KEY; print(f'✅ API Key: {GEMINI_API_KEY[:10]}...{GEMINI_API_KEY[-4:]}')" 2>nul || echo "⚠️ Configuration check failed"
echo.
echo 🌐 Starting Streamlit app...
echo Open your browser and go to: http://localhost:8501
echo.
echo 📖 Gemini Integration Instructions:
echo 1. Select "Gemini" as AI provider in the sidebar
echo 2. Upload a log file or paste log content  
echo 3. Click "Analyze Logs" to see AI-powered suggestions
echo.

"C:\Program Files\Python313\python.exe" -m streamlit run app.py --server.port 8501

pause
