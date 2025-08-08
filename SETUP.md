# Setup Guide for Log Insight Assistant

## Quick Setup Instructions

### Method 1: Using Command Line
1. Open terminal/command prompt
2. Navigate to the project directory
3. Install dependencies: `pip install -r requirements.txt`
4. Run the app: `streamlit run app.py`
5. Open browser to `http://localhost:8501`

### Method 2: Using Python Directly
1. Ensure Python 3.8+ is installed
2. Double-click on `app.py` (if Python is associated) or run:
   ```
   python -m streamlit run app.py
   ```

## Troubleshooting

### Common Issues:
1. **Module not found errors**: Run `pip install -r requirements.txt`
2. **Port already in use**: Use `streamlit run app.py --server.port 8502`
3. **Python not found**: Ensure Python is installed and in PATH

### System Requirements:
- Python 3.8 or higher
- 2GB RAM minimum
- Internet connection for initial package installation

## Usage Tips:
- Upload .txt, .log, or .json files for analysis
- Use custom patterns for specific error detection
- Export results for further analysis or reporting
- Check sample_logs/ directory for test files
