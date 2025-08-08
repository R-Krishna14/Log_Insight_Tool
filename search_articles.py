"""
Search Articles Module for Log Insight Assistant

This module provides functionality to search for relevant troubleshooting articles
and documentation based on log errors and patterns.

Currently implements basic pattern-based article suggestions.
Can be extended to use Bing Search API or other search engines.
"""

import json
import re
from typing import List, Dict, Any
from dataclasses import dataclass
from parser_utils import LogEntry, Severity

@dataclass
class Article:
    """Represents a troubleshooting article or resource"""
    title: str
    url: str
    description: str
    relevance_score: float
    tags: List[str]

class ArticleSearcher:
    """Searches for relevant troubleshooting articles based on log entries"""
    
    def __init__(self):
        self.knowledge_base = self._load_knowledge_base()
    
    def _load_knowledge_base(self) -> List[Article]:
        """Load predefined knowledge base of common issues and solutions"""
        return [
            Article(
                title="Database Connection Timeout Issues",
                url="https://docs.example.com/db-timeout",
                description="Troubleshooting database connection timeouts and pool exhaustion",
                relevance_score=0.9,
                tags=["database", "connection", "timeout", "pool"]
            ),
            Article(
                title="Java OutOfMemoryError Solutions",
                url="https://docs.example.com/java-oom",
                description="Diagnosing and fixing Java heap space and memory issues",
                relevance_score=0.95,
                tags=["java", "memory", "heap", "outofmemory", "oom"]
            ),
            Article(
                title="Authentication and Login Failures",
                url="https://docs.example.com/auth-failures",
                description="Common authentication issues and security troubleshooting",
                relevance_score=0.85,
                tags=["authentication", "login", "security", "credentials"]
            ),
            Article(
                title="Network Connectivity Issues",
                url="https://docs.example.com/network-issues",
                description="Diagnosing network timeouts, connection refused, and API failures",
                relevance_score=0.8,
                tags=["network", "connection", "timeout", "api", "socket"]
            ),
            Article(
                title="File System Permission Errors",
                url="https://docs.example.com/file-permissions",
                description="Resolving file access, permission denied, and path issues",
                relevance_score=0.75,
                tags=["file", "permission", "access", "path", "directory"]
            ),
            Article(
                title="SSL Certificate Management",
                url="https://docs.example.com/ssl-certs",
                description="Managing SSL certificate expiration and renewal",
                relevance_score=0.8,
                tags=["ssl", "certificate", "tls", "expiration", "security"]
            ),
            Article(
                title="Performance and Resource Monitoring",
                url="https://docs.example.com/performance",
                description="Monitoring CPU, memory, disk usage and performance optimization",
                relevance_score=0.7,
                tags=["performance", "cpu", "memory", "disk", "monitoring"]
            ),
            Article(
                title="Backup and Recovery Procedures",
                url="https://docs.example.com/backup-recovery",
                description="Backup failure troubleshooting and recovery procedures",
                relevance_score=0.75,
                tags=["backup", "recovery", "restore", "archive"]
            ),
            Article(
                title="Email and SMTP Configuration",
                url="https://docs.example.com/email-smtp",
                description="Email delivery issues and SMTP server configuration",
                relevance_score=0.7,
                tags=["email", "smtp", "mail", "delivery", "server"]
            ),
            Article(
                title="API Rate Limiting and Throttling",
                url="https://docs.example.com/api-limits",
                description="Understanding API rate limits and implementing proper retry logic",
                relevance_score=0.8,
                tags=["api", "rate", "limit", "throttling", "retry"]
            )
        ]
    
    def search_articles(self, log_entry: LogEntry, max_results: int = 5) -> List[Article]:
        """
        Search for relevant articles based on a log entry
        
        Args:
            log_entry: The log entry to search articles for
            max_results: Maximum number of articles to return
            
        Returns:
            List of relevant articles sorted by relevance
        """
        # Calculate relevance scores for each article
        scored_articles = []
        
        for article in self.knowledge_base:
            score = self._calculate_relevance(log_entry, article)
            if score > 0.1:  # Only include articles with some relevance
                scored_articles.append((score, article))
        
        # Sort by relevance score (descending) and return top results
        scored_articles.sort(key=lambda x: x[0], reverse=True)
        return [article for _, article in scored_articles[:max_results]]
    
    def _calculate_relevance(self, log_entry: LogEntry, article: Article) -> float:
        """
        Calculate relevance score between a log entry and an article
        
        Args:
            log_entry: The log entry to match
            article: The article to score
            
        Returns:
            Relevance score between 0.0 and 1.0
        """
        message_lower = log_entry.message.lower()
        category_lower = log_entry.category.lower()
        
        # Base score from article's inherent relevance
        score = 0.0
        
        # Check for exact tag matches in message or category
        for tag in article.tags:
            tag_lower = tag.lower()
            if tag_lower in message_lower:
                score += 0.3
            if tag_lower in category_lower:
                score += 0.2
        
        # Bonus for severity matching
        if log_entry.severity in [Severity.CRITICAL, Severity.ERROR]:
            score += 0.1
        
        # Check for specific patterns
        patterns = {
            r'connection.*timeout': ['database', 'network', 'timeout'],
            r'out.*memory|oom': ['memory', 'heap', 'java'],
            r'authentication.*failed|login.*failed': ['authentication', 'login', 'security'],
            r'permission.*denied': ['permission', 'file', 'access'],
            r'certificate.*expir': ['ssl', 'certificate'],
            r'rate.*limit|throttl': ['api', 'rate', 'limit'],
            r'backup.*failed': ['backup', 'recovery'],
            r'smtp.*failed|email.*failed': ['email', 'smtp']
        }
        
        for pattern, keywords in patterns.items():
            if re.search(pattern, message_lower):
                for keyword in keywords:
                    if keyword in article.tags:
                        score += 0.15
                        break
        
        # Apply article's base relevance score
        score *= article.relevance_score
        
        return min(score, 1.0)  # Cap at 1.0
    
    def search_by_keywords(self, keywords: List[str], max_results: int = 5) -> List[Article]:
        """
        Search for articles by keywords
        
        Args:
            keywords: List of keywords to search for
            max_results: Maximum number of articles to return
            
        Returns:
            List of relevant articles
        """
        scored_articles = []
        keywords_lower = [kw.lower() for kw in keywords]
        
        for article in self.knowledge_base:
            score = 0.0
            
            # Check title, description, and tags for keyword matches
            title_lower = article.title.lower()
            desc_lower = article.description.lower()
            
            for keyword in keywords_lower:
                if keyword in title_lower:
                    score += 0.4
                if keyword in desc_lower:
                    score += 0.2
                for tag in article.tags:
                    if keyword in tag.lower():
                        score += 0.3
            
            if score > 0:
                scored_articles.append((score * article.relevance_score, article))
        
        # Sort by relevance and return top results
        scored_articles.sort(key=lambda x: x[0], reverse=True)
        return [article for _, article in scored_articles[:max_results]]
    
    def get_trending_articles(self, max_results: int = 10) -> List[Article]:
        """
        Get trending/popular articles
        
        Args:
            max_results: Maximum number of articles to return
            
        Returns:
            List of articles sorted by relevance score
        """
        sorted_articles = sorted(self.knowledge_base, 
                               key=lambda x: x.relevance_score, 
                               reverse=True)
        return sorted_articles[:max_results]

# Optional: Bing Search API integration (requires API key)
class BingSearcher:
    """Optional Bing Search API integration for real-time article search"""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key
        self.enabled = api_key is not None
        
        if not self.enabled:
            print("Bing Search API key not provided. Using local knowledge base only.")
    
    def search_bing(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """
        Search Bing for troubleshooting articles (requires API key)
        
        Args:
            query: Search query
            max_results: Maximum number of results
            
        Returns:
            List of search results
        """
        if not self.enabled:
            return []
        
        # Implementation would go here using Bing Search API
        # This is a placeholder for the actual implementation
        try:
            import requests
            
            headers = {
                'Ocp-Apim-Subscription-Key': self.api_key,
            }
            params = {
                'q': f"{query} troubleshooting documentation",
                'count': max_results,
                'mkt': 'en-US'
            }
            
            response = requests.get(
                'https://api.bing.microsoft.com/v7.0/search',
                headers=headers,
                params=params,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get('webPages', {}).get('value', [])
            
        except Exception as e:
            print(f"Bing search failed: {e}")
        
        return []

def create_search_query(log_entry: LogEntry) -> str:
    """
    Create a search query from a log entry
    
    Args:
        log_entry: The log entry to create a query for
        
    Returns:
        Search query string
    """
    # Extract key terms from the message
    message = log_entry.message.lower()
    
    # Common error patterns and their search terms
    search_terms = []
    
    if 'connection' in message and 'timeout' in message:
        search_terms.extend(['connection timeout', 'network timeout'])
    elif 'database' in message:
        search_terms.extend(['database error', 'sql error'])
    elif 'memory' in message or 'oom' in message:
        search_terms.extend(['memory error', 'out of memory'])
    elif 'authentication' in message or 'login' in message:
        search_terms.extend(['authentication error', 'login failed'])
    elif 'permission' in message:
        search_terms.extend(['permission denied', 'file access'])
    elif 'ssl' in message or 'certificate' in message:
        search_terms.extend(['ssl certificate', 'tls error'])
    
    # Add category and severity
    search_terms.append(log_entry.category)
    search_terms.append(log_entry.severity.value.lower())
    
    return ' '.join(search_terms[:5])  # Limit to top 5 terms
