"""
Log Insight Assistant - Parser Utilities
Handles log file parsing, error detection, and categorization
"""

import re
import json
import csv
import os
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, asdict
from enum import Enum
import chardet
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import AI assistant if available
try:
    from ai_assistant import AITroubleshootingAssistant
    AI_AVAILABLE = True
except ImportError:
    AI_AVAILABLE = False
    logger.warning("AI assistant not available, using static suggestions")

class Severity(Enum):
    """Log severity levels"""
    CRITICAL = "CRITICAL"
    ERROR = "ERROR" 
    WARNING = "WARNING"
    INFO = "INFO"
    DEBUG = "DEBUG"
    UNKNOWN = "UNKNOWN"

@dataclass
class LogEntry:
    """Represents a parsed log entry"""
    timestamp: Optional[datetime]
    severity: Severity
    message: str
    source: str
    line_number: int
    raw_line: str
    category: str = ""
    suggestions: List[str] = None
    
    def __post_init__(self):
        if self.suggestions is None:
            self.suggestions = []

class LogPatterns:
    """Predefined patterns for common log formats and errors"""
    
    # Common timestamp patterns
    TIMESTAMP_PATTERNS = [
        r'(\d{4}-\d{2}-\d{2}[\sT]\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})?)',  # ISO format
        r'(\d{2}/\d{2}/\d{4}\s+\d{2}:\d{2}:\d{2})',  # MM/DD/YYYY HH:MM:SS
        r'(\d{2}-\d{2}-\d{4}\s+\d{2}:\d{2}:\d{2})',  # MM-DD-YYYY HH:MM:SS
        r'(\w{3}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2})',    # Mon DD HH:MM:SS
        r'(\d{2}:\d{2}:\d{2})',                       # HH:MM:SS only
    ]
    
    # Severity patterns
    SEVERITY_PATTERNS = {
        Severity.CRITICAL: [
            r'\b(?:CRITICAL|FATAL|PANIC|CRIT)\b',
            r'\bSystem\s+(?:crash|failure|halt)\b',
            r'\bOut\s+of\s+memory\b',
            r'\bDisk\s+full\b'
        ],
        Severity.ERROR: [
            r'\b(?:ERROR|ERR|EXCEPTION|FAIL|FAILED|FAILURE)\b',
            r'\bStack\s+trace\b',
            r'\bCannot\s+connect\b',
            r'\bAccess\s+denied\b',
            r'\bFile\s+not\s+found\b',
            r'\bConnection\s+refused\b',
            r'\bTimeout\b',
            r'\b(?:HTTP|Status)\s+[45]\d{2}\b'
        ],
        Severity.WARNING: [
            r'\b(?:WARNING|WARN|CAUTION)\b',
            r'\bDeprecated\b',
            r'\bRetrying\b',
            r'\bSlow\s+query\b',
            r'\bHigh\s+memory\s+usage\b',
            r'\bDisk\s+space\s+low\b'
        ],
        Severity.INFO: [
            r'\b(?:INFO|INFORMATION)\b',
            r'\bStarted\b',
            r'\bStopped\b',
            r'\bConnected\b',
            r'\bLogin\b',
            r'\bLogout\b'
        ],
        Severity.DEBUG: [
            r'\b(?:DEBUG|TRACE)\b',
            r'\bVerbose\b'
        ]
    }
    
    # Common error categories and their patterns
    ERROR_CATEGORIES = {
        'Database': [
            r'(?i)\b(?:sql|database|mysql|postgresql|oracle|mongodb)\b.*(?:error|exception|timeout)',
            r'(?i)\bConnection\s+(?:timeout|refused|lost).*(?:database|db)\b',
            r'(?i)\bTable\s+(?:not\s+found|doesn\'t\s+exist)',
            r'(?i)\bDeadlock\s+detected',
            r'(?i)\bQuery\s+execution\s+failed'
        ],
        'Network': [
            r'(?i)\b(?:network|connection|socket)\s+(?:error|timeout|refused|reset)',
            r'(?i)\bDNS\s+(?:resolution\s+)?(?:failed|error)',
            r'(?i)\b(?:HTTP|HTTPS)\s+(?:error|timeout)',
            r'(?i)\bCannot\s+reach\s+(?:host|server)',
            r'(?i)\bPort\s+\d+\s+(?:closed|blocked|filtered)'
        ],
        'Authentication': [
            r'(?i)\b(?:authentication|auth|login)\s+(?:failed|error|denied)',
            r'(?i)\bInvalid\s+(?:credentials|password|username)',
            r'(?i)\bAccess\s+denied',
            r'(?i)\bUnauthorized\s+access',
            r'(?i)\bToken\s+(?:expired|invalid)'
        ],
        'File System': [
            r'(?i)\bFile\s+(?:not\s+found|missing|corrupted)',
            r'(?i)\bDirectory\s+(?:not\s+found|missing)',
            r'(?i)\bDisk\s+(?:full|space|quota)',
            r'(?i)\bPermission\s+denied',
            r'(?i)\bI/O\s+error'
        ],
        'Memory': [
            r'(?i)\bOut\s+of\s+memory',
            r'(?i)\bMemory\s+(?:leak|allocation\s+failed)',
            r'(?i)\bHeap\s+(?:space|overflow)',
            r'(?i)\bStack\s+overflow',
            r'(?i)\bGarbage\s+collection\s+overhead'
        ],
        'Application': [
            r'(?i)\bApplication\s+(?:error|crash|exception)',
            r'(?i)\bNull\s+pointer\s+exception',
            r'(?i)\bIndex\s+out\s+of\s+bounds',
            r'(?i)\bConfiguration\s+error',
            r'(?i)\bService\s+(?:unavailable|down)'
        ]
    }

class TroubleshootingRules:
    """Mapping of error patterns to troubleshooting suggestions"""
    
    SUGGESTIONS = {
        'Database': [
            "Check database server status and connectivity",
            "Verify database credentials and permissions",
            "Review database logs for additional errors",
            "Check for database locks or blocking queries",
            "Verify database disk space and memory usage",
            "Consider connection pool settings"
        ],
        'Network': [
            "Check network connectivity with ping/telnet",
            "Verify firewall rules and port accessibility",
            "Check DNS resolution (nslookup/dig)",
            "Review network interface status",
            "Validate proxy settings if applicable",
            "Check for network congestion or packet loss"
        ],
        'Authentication': [
            "Verify username and password credentials",
            "Check user account status (locked/disabled)",
            "Review authentication server logs",
            "Verify token expiration and refresh mechanisms",
            "Check LDAP/AD connectivity if applicable",
            "Review multi-factor authentication settings"
        ],
        'File System': [
            "Check file/directory existence and permissions",
            "Verify disk space availability",
            "Review file system mount status",
            "Check for file locks or open handles",
            "Validate file path and naming conventions",
            "Review backup and recovery procedures"
        ],
        'Memory': [
            "Monitor system memory usage and availability",
            "Review application memory allocation patterns",
            "Check for memory leaks in application logs",
            "Consider increasing heap size if applicable",
            "Review garbage collection settings",
            "Analyze memory dump files if available"
        ],
        'Application': [
            "Review application configuration files",
            "Check application dependencies and versions",
            "Verify service status and restart if needed",
            "Review application logs for stack traces",
            "Check for recent code deployments or changes",
            "Validate input data and parameters"
        ]
    }
    
    def get_suggestions(self, message: str, category: str) -> List[str]:
        """Get troubleshooting suggestions based on error message and category"""
        return self.SUGGESTIONS.get(category, [
            "Review the error message for specific details",
            "Check system logs for related errors",
            "Verify system resources (CPU, memory, disk)",
            "Contact system administrator if issue persists"
        ])

class LogParser:
    """Main log parsing class with AI-powered troubleshooting"""
    
    def __init__(self, enable_ai: bool = True, ai_provider: str = "openai", api_key: str = None):
        """
        Initialize LogParser with optional AI assistant
        
        Args:
            enable_ai: Whether to enable AI-powered suggestions
            ai_provider: AI provider ('openai', 'anthropic', 'ollama', 'local')
            api_key: API key for AI service
        """
        self.patterns = LogPatterns()
        self.rules = TroubleshootingRules()
        self.enable_ai = enable_ai and AI_AVAILABLE
        
        # Initialize AI assistant if available and enabled
        if self.enable_ai:
            try:
                self.ai_assistant = AITroubleshootingAssistant(
                    api_key=api_key,
                    provider=ai_provider
                )
                logger.info(f"AI assistant initialized with provider: {ai_provider}")
            except Exception as e:
                logger.warning(f"Failed to initialize AI assistant: {e}")
                self.enable_ai = False
                self.ai_assistant = None
        else:
            self.ai_assistant = None
        self.compiled_patterns = self._compile_patterns()
    
    def _compile_patterns(self) -> Dict:
        """Pre-compile regex patterns for better performance"""
        compiled = {
            'timestamps': [re.compile(pattern, re.IGNORECASE) for pattern in self.patterns.TIMESTAMP_PATTERNS],
            'severity': {},
            'categories': {}
        }
        
        # Compile severity patterns
        for severity, patterns in self.patterns.SEVERITY_PATTERNS.items():
            compiled['severity'][severity] = [re.compile(pattern, re.IGNORECASE) for pattern in patterns]
        
        # Compile category patterns
        for category, patterns in self.patterns.ERROR_CATEGORIES.items():
            compiled['categories'][category] = [re.compile(pattern, re.IGNORECASE) for pattern in patterns]
        
        return compiled
    
    def detect_encoding(self, file_path: str) -> str:
        """Detect file encoding"""
        try:
            with open(file_path, 'rb') as f:
                raw_data = f.read(10000)  # Read first 10KB
                result = chardet.detect(raw_data)
                return result['encoding'] or 'utf-8'
        except Exception as e:
            logger.warning(f"Could not detect encoding for {file_path}: {e}")
            return 'utf-8'
    
    def parse_timestamp(self, line: str) -> Optional[datetime]:
        """Extract timestamp from log line"""
        for pattern in self.compiled_patterns['timestamps']:
            match = pattern.search(line)
            if match:
                timestamp_str = match.group(1)
                
                # Try different datetime formats
                formats = [
                    '%Y-%m-%d %H:%M:%S.%f',
                    '%Y-%m-%d %H:%M:%S',
                    '%Y-%m-%dT%H:%M:%S.%fZ',
                    '%Y-%m-%dT%H:%M:%SZ',
                    '%Y-%m-%dT%H:%M:%S',
                    '%m/%d/%Y %H:%M:%S',
                    '%m-%d-%Y %H:%M:%S',
                    '%H:%M:%S'
                ]
                
                for fmt in formats:
                    try:
                        if fmt == '%H:%M:%S':
                            # For time-only format, use today's date
                            time_obj = datetime.strptime(timestamp_str, fmt).time()
                            return datetime.combine(datetime.now().date(), time_obj)
                        return datetime.strptime(timestamp_str, fmt)
                    except ValueError:
                        continue
        
        return None
    
    def detect_severity(self, line: str) -> Severity:
        """Detect severity level from log line"""
        for severity, patterns in self.compiled_patterns['severity'].items():
            for pattern in patterns:
                if pattern.search(line):
                    return severity
        return Severity.UNKNOWN
    
    def categorize_error(self, line: str) -> str:
        """Categorize error based on content"""
        for category, patterns in self.compiled_patterns['categories'].items():
            for pattern in patterns:
                if pattern.search(line):
                    return category
        return "General"
    
    def get_suggestions(self, category: str, severity: Severity) -> List[str]:
        """Get troubleshooting suggestions based on error category and severity"""
        suggestions = self.rules.SUGGESTIONS.get(category, [
            "Review the error message for specific details",
            "Check system logs for related errors",
            "Verify system resources (CPU, memory, disk)",
            "Contact system administrator if issue persists"
        ])
        
        # Add severity-specific suggestions
        if severity == Severity.CRITICAL:
            suggestions = [
                "URGENT: Immediate attention required",
                "Check system stability and availability"
            ] + suggestions
        elif severity == Severity.ERROR:
            suggestions = [
                "Investigate and resolve promptly"
            ] + suggestions
        
        return suggestions[:5]  # Limit to top 5 suggestions
    
    def get_troubleshooting_suggestions(self, entry: LogEntry, context: dict = None) -> List[str]:
        """
        Get troubleshooting suggestions for a log entry
        Uses AI assistant if available, falls back to static rules
        
        Args:
            entry: LogEntry object
            context: Additional context about the system
            
        Returns:
            List of troubleshooting suggestions
        """
        if self.enable_ai and self.ai_assistant:
            try:
                # Get AI-powered suggestions
                ai_suggestions = self.ai_assistant.get_intelligent_suggestions(entry, context)
                if ai_suggestions:
                    return ai_suggestions
            except Exception as e:
                logger.warning(f"AI suggestions failed: {e}, falling back to static rules")
        
        # Fallback to static rules
        return self.rules.get_suggestions(entry.message, entry.category)
    
    def parse_log_file(self, file_path: str, source_name: str = None) -> List[LogEntry]:
        """Parse a complete log file"""
        if source_name is None:
            source_name = os.path.basename(file_path)
        
        encoding = self.detect_encoding(file_path)
        entries = []
        
        try:
            with open(file_path, 'r', encoding=encoding, errors='ignore') as f:
                for line_number, line in enumerate(f, 1):
                    line = line.strip()
                    if not line:
                        continue
                    
                    timestamp = self.parse_timestamp(line)
                    severity = self.detect_severity(line)
                    category = self.categorize_error(line)
                    suggestions = self.get_suggestions(category, severity)
                    
                    entry = LogEntry(
                        timestamp=timestamp,
                        severity=severity,
                        message=line,
                        source=source_name,
                        line_number=line_number,
                        raw_line=line,
                        category=category,
                        suggestions=suggestions
                    )
                    
                    entries.append(entry)
                    
        except Exception as e:
            logger.error(f"Error parsing file {file_path}: {e}")
            raise
        
        return entries
    
    def filter_entries(self, entries: List[LogEntry], 
                      severity_filter: List[Severity] = None,
                      category_filter: List[str] = None,
                      time_range: Tuple[datetime, datetime] = None) -> List[LogEntry]:
        """Filter log entries based on criteria"""
        filtered = entries
        
        if severity_filter:
            filtered = [e for e in filtered if e.severity in severity_filter]
        
        if category_filter:
            filtered = [e for e in filtered if e.category in category_filter]
        
        if time_range and time_range[0] and time_range[1]:
            start_time, end_time = time_range
            filtered = [e for e in filtered if e.timestamp and start_time <= e.timestamp <= end_time]
        
        return filtered
    
    def generate_summary(self, entries: List[LogEntry]) -> Dict[str, Any]:
        """Generate summary statistics from log entries"""
        if not entries:
            return {}
        
        # Count by severity
        severity_counts = {}
        for severity in Severity:
            severity_counts[severity.value] = len([e for e in entries if e.severity == severity])
        
        # Count by category
        category_counts = {}
        for entry in entries:
            category_counts[entry.category] = category_counts.get(entry.category, 0) + 1
        
        # Time range analysis
        timestamps = [e.timestamp for e in entries if e.timestamp]
        time_range = None
        if timestamps:
            time_range = {
                'start': min(timestamps),
                'end': max(timestamps),
                'duration': max(timestamps) - min(timestamps)
            }
        
        # Top error messages
        message_counts = {}
        for entry in entries:
            # Normalize message for counting (remove timestamps, line numbers)
            normalized = re.sub(r'\d{4}-\d{2}-\d{2}.*?\d{2}:\d{2}:\d{2}', '', entry.message)
            normalized = re.sub(r'line\s+\d+', '', normalized, flags=re.IGNORECASE)
            normalized = normalized.strip()
            
            if len(normalized) > 20:  # Only count substantial messages
                message_counts[normalized] = message_counts.get(normalized, 0) + 1
        
        top_messages = sorted(message_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        
        return {
            'total_entries': len(entries),
            'severity_counts': severity_counts,
            'category_counts': category_counts,
            'time_range': time_range,
            'top_error_messages': top_messages,
            'critical_count': severity_counts.get('CRITICAL', 0),
            'error_count': severity_counts.get('ERROR', 0),
            'warning_count': severity_counts.get('WARNING', 0)
        }
    
    def export_to_csv(self, entries: List[LogEntry]) -> str:
        """Export log entries to CSV format and return as string"""
        import io
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow([
            'Timestamp', 'Severity', 'Category', 'Source', 'Line_Number', 
            'Message', 'Suggestions'
        ])
        
        for entry in entries:
            suggestions = self.get_troubleshooting_suggestions(entry)
            writer.writerow([
                entry.timestamp.isoformat() if entry.timestamp else '',
                entry.severity.value,
                entry.category,
                entry.source,
                entry.line_number,
                entry.message,
                '; '.join(suggestions)
            ])
        
        return output.getvalue()
    
    def export_to_json(self, entries: List[LogEntry]) -> str:
        """Export log entries to JSON format and return as string"""
        data = {
            'entries': [
                {
                    'timestamp': entry.timestamp.isoformat() if entry.timestamp else None,
                    'severity': entry.severity.value,
                    'category': entry.category,
                    'source': entry.source,
                    'line_number': entry.line_number,
                    'message': entry.message,
                    'suggestions': self.get_troubleshooting_suggestions(entry)
                }
                for entry in entries
            ],
            'summary': self.generate_summary(entries),
            'export_timestamp': datetime.now().isoformat()
        }
        return json.dumps(data, indent=2)