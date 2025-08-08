# Configuration file for Log Insight Assistant
# Copy this to config.py and customize as needed

# AI Assistant Configuration
AI_CONFIG = {
    # Enable AI-powered suggestions (requires API key or local model)
    "enable_ai": True,
    
    # AI Provider: "openai", "anthropic", "ollama", "local"
    "ai_provider": "openai",
    
    # API Keys (keep these secure!)
    "openai_api_key": "",  # Your OpenAI API key
    "anthropic_api_key": "",  # Your Anthropic API key
    
    # Local AI settings
    "ollama_url": "http://localhost:11434",
    "ollama_model": "llama2",
    
    # AI behavior settings
    "max_suggestions": 5,
    "suggestion_timeout": 30,  # seconds
    "fallback_to_static": True,
}

# Application Settings
APP_CONFIG = {
    "default_port": 8501,
    "max_file_size_mb": 100,
    "enable_caching": True,
    "log_level": "INFO"
}

# System Context (helps AI provide better suggestions)
SYSTEM_CONTEXT = {
    "system_type": "Linux Server",  # Linux Server, Windows Server, Container, etc.
    "application_type": "Web Application",  # Web App, Database, Microservice, etc.
    "environment": "Production",  # Development, Staging, Production
    "monitoring_tools": ["Prometheus", "Grafana"],  # Tools available for monitoring
    "deployment_method": "Docker",  # Docker, Kubernetes, Bare Metal, etc.
}

# Custom Error Patterns
CUSTOM_PATTERNS = {
    "api_errors": [
        r"HTTP.*[45]\d{2}",
        r"API.*timeout",
        r"rate.*limit.*exceeded"
    ],
    "security_events": [
        r"authentication.*failed",
        r"unauthorized.*access",
        r"permission.*denied"
    ]
}
