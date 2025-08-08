"""
AI-Powered Troubleshooting Assistant
Provides intelligent, context-aware troubleshooting suggestions using AI
Supports OpenAI, Anthropic, Google Gemini, Ollama, and local analysis
"""

import os
import json
import re
import requests
from typing import List, Dict, Optional, Union
from datetime import datetime
import logging

# Try to import AI libraries
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

try:
    import anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False

logger = logging.getLogger(__name__)

class AITroubleshootingAssistant:
    """AI-powered troubleshooting assistant for log analysis"""
    
    def __init__(self, api_key: Optional[str] = None, provider: str = "gemini"):
        """
        Initialize the AI assistant
        
        Args:
            api_key: API key for the AI service
            provider: AI provider ('gemini', 'openai', 'anthropic', 'local', 'ollama')
        """
        self.api_key = api_key or self._get_default_api_key(provider)
        self.provider = provider
        self.base_url = self._get_base_url()
        self._initialize_gemini()
        
    def _get_default_api_key(self, provider: str) -> Optional[str]:
        """Get default API key from environment variables"""
        if provider == "gemini":
            return os.getenv('GEMINI_API_KEY') or os.getenv('GOOGLE_API_KEY')
        elif provider == "openai":
            return os.getenv('OPENAI_API_KEY')
        elif provider == "anthropic":
            return os.getenv('ANTHROPIC_API_KEY')
        return None
    
    def _initialize_gemini(self):
        """Initialize Gemini AI if using Gemini provider"""
        if self.provider == "gemini" and GEMINI_AVAILABLE and self.api_key:
            try:
                if GEMINI_AVAILABLE:
                    genai.configure(api_key=self.api_key)
                    self.gemini_model = genai.GenerativeModel('gemini-1.5-flash')
                    logger.info("Gemini AI (Flash model) initialized successfully")
                else:
                    self.gemini_model = None
            except Exception as e:
                logger.error(f"Failed to initialize Gemini: {e}")
                self.gemini_model = None
        else:
            self.gemini_model = None
        
    def _get_base_url(self) -> str:
        """Get the appropriate base URL for the AI service"""
        if self.provider == "openai":
            return "https://api.openai.com/v1"
        elif self.provider == "anthropic":
            return "https://api.anthropic.com/v1"
        elif self.provider == "ollama":
            return "http://localhost:11434/api"
        else:
            return ""
    
    def get_intelligent_suggestions(self, log_entry, context: Optional[Dict] = None) -> List[str]:
        """
        Get AI-powered troubleshooting suggestions for a log entry
        
        Args:
            log_entry: LogEntry object containing error details
            context: Additional context about the system/application
            
        Returns:
            List of intelligent troubleshooting suggestions
        """
        if not self.api_key and self.provider in ["openai", "anthropic", "gemini"]:
            logger.warning("No API key provided, falling back to enhanced static suggestions")
            return self._get_enhanced_static_suggestions(log_entry)
        
        try:
            if self.provider == "gemini":
                return self._get_gemini_suggestions(log_entry, context)
            elif self.provider == "openai":
                return self._get_openai_suggestions(log_entry, context)
            elif self.provider == "anthropic":
                return self._get_anthropic_suggestions(log_entry, context)
            elif self.provider == "ollama":
                return self._get_ollama_suggestions(log_entry, context)
            else:
                return self._get_enhanced_static_suggestions(log_entry)
        except Exception as e:
            logger.error(f"Error getting AI suggestions: {e}")
            return self._get_enhanced_static_suggestions(log_entry)
    
    def _get_openai_suggestions(self, log_entry, context: Optional[Dict] = None) -> List[str]:
        """Get suggestions using OpenAI GPT"""
        prompt = self._build_analysis_prompt(log_entry, context)
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": "gpt-3.5-turbo",
            "messages": [
                {"role": "system", "content": self._get_system_prompt()},
                {"role": "user", "content": prompt}
            ],
            "max_tokens": 500,
            "temperature": 0.7
        }
        
        response = requests.post(
            f"{self.base_url}/chat/completions",
            headers=headers,
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            suggestions_text = result['choices'][0]['message']['content']
            return self._parse_suggestions(suggestions_text)
        else:
            logger.error(f"OpenAI API error: {response.status_code}")
            return self._get_enhanced_static_suggestions(log_entry)
    
    def _get_ollama_suggestions(self, log_entry, context: Optional[Dict] = None) -> List[str]:
        """Get suggestions using local Ollama model"""
        prompt = self._build_analysis_prompt(log_entry, context)
        
        payload = {
            "model": "llama2",  # or another model you have installed
            "prompt": f"{self._get_system_prompt()}\n\n{prompt}",
            "stream": False
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/generate",
                json=payload,
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                suggestions_text = result.get('response', '')
                return self._parse_suggestions(suggestions_text)
        except requests.RequestException:
            logger.warning("Ollama not available, using enhanced static suggestions")
        
        return self._get_enhanced_static_suggestions(log_entry)
    
    def _get_gemini_suggestions(self, log_entry, context: Optional[Dict] = None) -> List[str]:
        """Get suggestions using Google Gemini AI"""
        if not GEMINI_AVAILABLE:
            logger.warning("Google Generative AI not available, falling back to static suggestions")
            return self._get_enhanced_static_suggestions(log_entry)
        
        if not self.gemini_model:
            logger.warning("Gemini model not initialized, falling back to static suggestions")
            return self._get_enhanced_static_suggestions(log_entry)
        
        try:
            prompt = self._build_gemini_prompt(log_entry, context)
            
            # Generate content using Gemini
            response = self.gemini_model.generate_content(prompt)
            
            if response and response.text:
                # Parse the response to extract suggestions
                suggestions = self._parse_ai_response(response.text)
                if suggestions:
                    return suggestions
                    
        except Exception as e:
            logger.error(f"Gemini API error: {e}")
        
        return self._get_enhanced_static_suggestions(log_entry)
    
    def _build_analysis_prompt(self, log_entry, context: Optional[Dict] = None) -> str:
        """Build the analysis prompt for the AI"""
        context_info = ""
        if context:
            context_info = f"""
Additional Context:
- System Type: {context.get('system_type', 'Unknown')}
- Application: {context.get('application', 'Unknown')}
- Environment: {context.get('environment', 'Unknown')}
- Recent Changes: {context.get('recent_changes', 'None reported')}
"""
        
        return f"""
Analyze this log error and provide specific, actionable troubleshooting steps:

Error Details:
- Timestamp: {log_entry.timestamp}
- Severity: {log_entry.severity.value}
- Category: {log_entry.category}
- Message: {log_entry.message}
- Source: {log_entry.source}
{context_info}

Please provide 3-5 specific, actionable troubleshooting steps that directly address this error. 
Focus on:
1. Immediate diagnostic steps
2. Common causes and solutions
3. Prevention measures
4. When to escalate

Format as a numbered list.
"""
    
    def _build_gemini_prompt(self, log_entry, context: Optional[Dict] = None) -> str:
        """Build a specialized prompt for Gemini AI"""
        
        # Extract log details
        severity = getattr(log_entry, 'severity', 'UNKNOWN')
        message = getattr(log_entry, 'message', str(log_entry))
        timestamp = getattr(log_entry, 'timestamp', 'Unknown time')
        category = getattr(log_entry, 'category', 'General')
        
        # Build context information
        context_info = ""
        if context:
            if context.get('total_errors'):
                context_info += f"- Total errors in log: {context.get('total_errors')}\n"
            if context.get('most_common_errors'):
                context_info += f"- Most common error pattern: {context.get('most_common_errors')[0] if context.get('most_common_errors') else 'N/A'}\n"
            if context.get('time_range'):
                context_info += f"- Time range: {context.get('time_range')}\n"
        
        prompt = f"""You are an expert system administrator and troubleshooting specialist. 
Analyze this log entry and provide specific, actionable troubleshooting steps.

LOG ENTRY DETAILS:
- Timestamp: {timestamp}
- Severity: {severity}
- Category: {category}
- Message: {message}

CONTEXT:
{context_info if context_info else "- No additional context provided"}

Please provide:
1. Root cause analysis of the issue
2. Immediate action steps to resolve the problem
3. Prevention measures for the future
4. Relevant commands or tools to investigate further

Format your response as a numbered list of specific, actionable suggestions.
Focus on practical solutions that a system administrator can implement immediately.
Avoid generic advice - be specific to this exact error type and context."""

        return prompt

    def _get_system_prompt(self) -> str:
        """Get the system prompt for the AI assistant"""
        return """You are an expert system administrator and DevOps engineer specializing in log analysis and troubleshooting. 
        
Your role is to analyze log errors and provide specific, actionable troubleshooting steps. You should:
- Provide concrete, step-by-step instructions
- Include specific commands when helpful
- Consider the error context and severity
- Suggest both immediate fixes and preventive measures
- Be concise but thorough
- Focus on the most likely causes first

Always format your response as a numbered list of actionable steps."""
    
    def _parse_suggestions(self, suggestions_text: str) -> List[str]:
        """Parse the AI response into a list of suggestions"""
        suggestions = []
        
        # Split by numbers or bullet points
        lines = suggestions_text.strip().split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Remove numbering and bullet points
            cleaned = re.sub(r'^\d+\.?\s*', '', line)
            cleaned = re.sub(r'^[-*•]\s*', '', cleaned)
            
            if cleaned and len(cleaned) > 10:  # Filter out very short lines
                suggestions.append(cleaned)
        
        return suggestions[:5]  # Limit to 5 suggestions
    
    def _parse_ai_response(self, response_text: str) -> List[str]:
        """Parse the raw AI response text into structured suggestions"""
        suggestions = []
        
        # Split by new lines and bullet points
        lines = re.split(r'\n|•', response_text)
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Heuristic: if the line starts with a number and a period, consider it a suggestion
            if re.match(r'^\d+\.', line):
                # Remove the number and period
                line = re.sub(r'^\d+\.?\s*', '', line)
            
            # Add the cleaned line as a suggestion
            suggestions.append(line)
        
        return suggestions
    
    def _get_enhanced_static_suggestions(self, log_entry) -> List[str]:
        """Enhanced static suggestions based on error pattern analysis"""
        message = log_entry.message.lower()
        category = log_entry.category
        severity = log_entry.severity.value
        
        # Pattern-based suggestions
        pattern_suggestions = self._analyze_error_patterns(message)
        
        # Base suggestions from category
        base_suggestions = {
            'Database': [
                f"Check database connectivity: telnet <db_host> <db_port>",
                f"Verify database service status: systemctl status postgresql/mysql",
                f"Review database logs for connection issues",
                f"Check database user permissions and authentication",
                f"Monitor database resource usage (CPU, memory, disk)"
            ],
            'Network': [
                f"Test network connectivity: ping <target_host>",
                f"Check port accessibility: telnet <host> <port>",
                f"Verify DNS resolution: nslookup <hostname>",
                f"Review firewall rules and iptables",
                f"Check network interface status: ip addr show"
            ],
            'Authentication': [
                f"Verify user credentials and account status",
                f"Check authentication logs: tail -f /var/log/auth.log",
                f"Review token expiration and refresh mechanisms",
                f"Validate authentication service connectivity",
                f"Check for account lockouts or policy violations"
            ],
            'File System': [
                f"Check disk space: df -h",
                f"Verify file/directory permissions: ls -la <path>",
                f"Check file system mount status: mount | grep <filesystem>",
                f"Review inode usage: df -i",
                f"Check for file locks: lsof <filename>"
            ],
            'Memory': [
                f"Check memory usage: free -h",
                f"Review process memory consumption: top -o %MEM",
                f"Analyze memory allocation: cat /proc/meminfo",
                f"Check for memory leaks in application logs",
                f"Consider increasing heap size or memory limits"
            ],
            'Application': [
                f"Check application service status: systemctl status <service>",
                f"Review application configuration files",
                f"Verify application dependencies and versions",
                f"Check recent deployments or configuration changes",
                f"Analyze stack traces and error patterns"
            ]
        }.get(category, [
            f"Review error message details for specific clues",
            f"Check system logs for related errors: journalctl -f",
            f"Verify system resources (CPU, memory, disk): top, df -h",
            f"Check service status and restart if needed",
            f"Contact system administrator if issue persists"
        ])
        
        # Combine pattern-based and category-based suggestions
        all_suggestions = pattern_suggestions + base_suggestions
        
        # Remove duplicates while preserving order
        seen = set()
        unique_suggestions = []
        for suggestion in all_suggestions:
            if suggestion.lower() not in seen:
                seen.add(suggestion.lower())
                unique_suggestions.append(suggestion)
        
        return unique_suggestions[:5]
    
    def _analyze_error_patterns(self, message: str) -> List[str]:
        """Analyze error message patterns for specific suggestions"""
        suggestions = []
        
        # Common error patterns and their specific suggestions
        patterns = {
            r'connection.*refused|connection.*timeout': [
                "Check if the target service is running and listening on the correct port",
                "Verify network connectivity between source and destination",
                "Check firewall rules blocking the connection"
            ],
            r'permission.*denied|access.*denied': [
                "Check file/directory permissions with 'ls -la'",
                "Verify user has appropriate access rights",
                "Review SELinux or AppArmor policies if applicable"
            ],
            r'out of memory|memory.*exhausted|oom': [
                "Check available memory with 'free -h'",
                "Identify memory-consuming processes with 'ps aux --sort=-%mem'",
                "Consider increasing system memory or application heap size"
            ],
            r'disk.*full|no space.*device': [
                "Check disk usage with 'df -h'",
                "Clean up temporary files and logs",
                "Move or archive old data to free up space"
            ],
            r'certificate.*expired|ssl.*error|tls.*error': [
                "Check certificate validity: openssl x509 -in cert.pem -text -noout",
                "Verify certificate chain and trust store",
                "Ensure system clock is synchronized"
            ],
            r'timeout|timed out': [
                "Increase timeout values in configuration",
                "Check network latency and stability",
                "Review server performance and load"
            ]
        }
        
        for pattern, pattern_suggestions in patterns.items():
            if re.search(pattern, message, re.IGNORECASE):
                suggestions.extend(pattern_suggestions)
        
        return suggestions
