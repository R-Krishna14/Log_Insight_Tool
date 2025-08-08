# 🔍 Log Insight Assistant (LIA)

A powerful Python tool for analyzing log files, extracting errors and warnings, categorizing issues by severity, and providing **AI-powered intelligent troubleshooting suggestions** with an intuitive web interface.

## ✨ Features

### Core Features
- **Multi-format Support**: Analyze `.txt`, `.log`, and `.json` log files
- **Intelligent Parsing**: Automatic detection of timestamps, severity levels, and error patterns
- **Error Categorization**: Classify errors into categories (Database, Network, Authentication, File System, Memory, Application)
- **Severity Analysis**: Identify Critical, Error, Warning, and Info level messages
- **Interactive Web UI**: Modern Streamlit-based interface for easy file uploads and analysis
- **Real-time Analysis**: Instant parsing and visualization of log data
- **Export Options**: Export results to CSV, JSON, and formatted reports
- **Sample Data**: Includes sample log files for testing and demonstration
- **Custom Patterns**: Support for custom error pattern detection

### 🤖 NEW: AI-Powered Features
- **Intelligent Troubleshooting**: Context-aware suggestions using AI (OpenAI GPT, Ollama, or local models)
- **Deep Error Analysis**: Goes beyond pattern matching to understand error context
- **Actionable Solutions**: Specific commands and steps tailored to your exact error
- **Multiple AI Providers**: Support for OpenAI, Anthropic, Ollama (local), and enhanced static analysis
- **Privacy Options**: Use local AI models for sensitive environments
- **Smart Fallback**: Automatically falls back to enhanced static suggestions if AI is unavailable

## �️ What You Get

### Traditional vs AI-Enhanced Suggestions

**Before (Static Rules):**
```
1. Check database server status and connectivity
2. Verify database credentials and permissions  
3. Review database logs for additional errors
```

**After (AI-Powered):**
```
1. Test database connectivity: telnet db.example.com 5432
2. Check PostgreSQL service: systemctl status postgresql
3. Review connection pool settings in /etc/postgresql/postgresql.conf
4. Monitor active connections: SELECT * FROM pg_stat_activity;
5. Check for disk space issues: df -h /var/lib/postgresql/
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Installation

1. **Clone or download the project**:
   ```bash
   cd log_insight_tool
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   streamlit run app.py
   ```

4. **Open your browser** to `http://localhost:8501`

## 📁 Project Structure

```
log_insight_tool/
├── app.py                 # Main Streamlit application
├── parser_utils.py        # Core log parsing logic and utilities
├── search_articles.py     # Knowledge base and article search functionality
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── sample_logs/          # Sample log files for testing
│   ├── application.log   # Standard application logs
│   ├── microservices.json # JSON format logs
│   └── system_errors.log # Custom format logs
├── templates/            # Report templates
│   ├── report_template.md   # Markdown report template
│   └── report_template.html # HTML report template
└── outputs/              # Generated reports and exports
    └── README.md         # Output directory documentation
```

## 🎯 Usage

### Web Interface

1. **Start the application**:
   ```bash
   streamlit run app.py
   ```

2. **Upload a log file** using the file uploader in the sidebar

3. **Configure parsing options**:
   - Enable custom error patterns if needed
   - Choose display preferences

4. **View results**:
   - Summary dashboard with key metrics
   - Severity and category breakdowns
   - Detailed error analysis with troubleshooting suggestions

5. **Export results**:
   - Download CSV data
   - Export JSON summaries
   - Generate formatted reports

### Command Line Interface

You can also use the parsing utilities directly in Python:

```python
from parser_utils import LogParser
from search_articles import ArticleSearcher

# Initialize parser
parser = LogParser()

# Parse a log file
log_entries = parser.parse_log_file('path/to/your/logfile.log')

# Generate summary
summary = parser.generate_summary(log_entries)

# Get troubleshooting suggestions
searcher = ArticleSearcher()
for entry in log_entries:
    if entry.severity.value in ['CRITICAL', 'ERROR']:
        articles = searcher.search_articles(entry)
        print(f"Suggestions for: {entry.message}")
        for article in articles:
            print(f"  - {article.title}: {article.url}")
```

## 📋 Supported Log Formats

### Standard Text Logs
```
2025-01-12 08:30:15 ERROR Failed to connect to database
2025-01-12 08:30:16 WARN Connection timeout increased
2025-01-12 08:30:17 INFO Application started successfully
```

### JSON Logs
```json
{
  "timestamp": "2025-01-12T08:30:15Z",
  "level": "ERROR",
  "service": "database",
  "message": "Connection failed",
  "error_code": "DB001"
}
```

### Custom Format Logs
```
[ERROR] 2025-01-12 08:30:15 - WebServer: Failed to start on port 80
[WARN]  2025-01-12 08:30:16 - Database: Connection pool exhausted
[INFO]  2025-01-12 08:30:17 - Cache: Refreshed user session cache
```

## 🔧 Configuration

### Custom Error Patterns

You can add custom regex patterns to detect specific errors:

```python
parser = LogParser()
parser.patterns.add_custom_pattern('CUSTOM_ERROR', r'FATAL.*application.*crash')
```

### Troubleshooting Rules

Extend the troubleshooting knowledge base:

```python
from parser_utils import TroubleshootingRules

rules = TroubleshootingRules()
rules.add_rule(
    pattern=r'custom.*error.*pattern',
    suggestions=[
        "Check custom configuration",
        "Restart the custom service",
        "Review custom logs for details"
    ]
)
```

## 📊 Sample Analysis Output

### Summary Dashboard
- **Total Entries**: 1,247
- **Critical Errors**: 5
- **Errors**: 23
- **Warnings**: 67
- **Info Messages**: 1,152

### Top Error Categories
1. **Database**: 12 errors
2. **Network**: 8 errors
3. **Authentication**: 5 errors
4. **File System**: 3 errors

### Example Troubleshooting Suggestions

**Error**: `Database connection timeout`
**Suggestions**:
- Check database server status and connectivity
- Verify connection pool configuration
- Review network latency between application and database
- Consider increasing connection timeout values

## 🧪 Testing

### Using Sample Logs

The project includes sample log files in the `sample_logs/` directory:

1. **application.log**: Standard application logs with various error types
2. **microservices.json**: JSON-formatted microservice logs
3. **system_errors.log**: Custom format system error logs

### Running Tests

```bash
# Test with sample application log
streamlit run app.py
# Upload sample_logs/application.log

# Test with JSON logs
# Upload sample_logs/microservices.json

# Test with custom format
# Upload sample_logs/system_errors.log
```

## 🎨 Customization

### Adding New Error Categories

```python
# In parser_utils.py, extend the categorize_log_entry method
def categorize_log_entry(self, message: str) -> str:
    message_lower = message.lower()
    
    # Add your custom categories
    if 'payment' in message_lower or 'billing' in message_lower:
        return 'Payment'
    elif 'cache' in message_lower or 'redis' in message_lower:
        return 'Cache'
    
    # ... existing categorization logic
```

### Custom Report Templates

1. Create new templates in the `templates/` directory
2. Use the existing templates as a starting point
3. Implement template rendering in your custom code

## 🔍 Advanced Features

### Knowledge Base Integration

The tool includes a built-in knowledge base of common issues and solutions. You can extend this by:

1. Adding articles to `search_articles.py`
2. Implementing external search API integration (Bing, Google, etc.)
3. Creating custom troubleshooting rules

### Export and Reporting

- **CSV Export**: Structured data for further analysis
- **JSON Export**: Machine-readable format for integration
- **HTML Reports**: Rich, formatted reports for sharing
- **Markdown Reports**: Documentation-friendly format

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📝 License

This project is open source. See the LICENSE file for details.

## 🐛 Troubleshooting

### Common Issues

**Import Errors**:
```bash
pip install -r requirements.txt
```

**Port Already in Use**:
```bash
streamlit run app.py --server.port 8502
```

**File Upload Issues**:
- Ensure file format is supported (.txt, .log, .json)
- Check file encoding (UTF-8 recommended)
- Verify file size is reasonable (< 100MB)

### Getting Help

1. Check the sample logs for format examples
2. Review error messages in the Streamlit interface
3. Enable debug mode for detailed logging
4. Refer to the troubleshooting knowledge base

## 🚀 Roadmap

- [ ] Real-time log monitoring
- [ ] Machine learning-based error prediction
- [ ] Integration with popular logging platforms
- [ ] Advanced visualization and dashboards
- [ ] Multi-language support
- [ ] Docker containerization
- [ ] API endpoints for programmatic access

---

**Log Insight Assistant (LIA)** - Making log analysis intelligent and actionable! 🔍✨
