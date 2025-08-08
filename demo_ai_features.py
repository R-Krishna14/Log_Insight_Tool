#!/usr/bin/env python3
"""
Demo script to showcase AI-enhanced troubleshooting features
"""

import sys
import os
sys.path.append(os.path.dirname(__file__))

from parser_utils import LogParser, LogEntry, Severity
from datetime import datetime

def demo_ai_features():
    """Demonstrate the AI-enhanced troubleshooting capabilities"""
    
    print("🔍 Log Insight Assistant - AI Features Demo")
    print("=" * 50)
    
    # Sample log entries
    sample_errors = [
        {
            "message": "ERROR: Connection to database failed: Connection refused (Connection refused)",
            "category": "Database",
            "severity": Severity.ERROR
        },
        {
            "message": "CRITICAL: Out of memory error - java.lang.OutOfMemoryError: Java heap space",
            "category": "Memory", 
            "severity": Severity.CRITICAL
        },
        {
            "message": "WARNING: SSL certificate expired for domain api.example.com",
            "category": "Network",
            "severity": Severity.WARNING
        }
    ]
    
    # Test both AI-enabled and static suggestions
    for ai_enabled in [False, True]:
        print(f"\n{'🤖 AI-POWERED' if ai_enabled else '📋 STATIC'} SUGGESTIONS:")
        print("-" * 30)
        
        # Initialize parser
        parser = LogParser(enable_ai=ai_enabled, ai_provider="local")
        
        for i, error_data in enumerate(sample_errors, 1):
            print(f"\n{i}. {error_data['severity'].value}: {error_data['category']}")
            print(f"   Message: {error_data['message'][:60]}...")
            
            # Create log entry
            entry = LogEntry(
                timestamp=datetime.now(),
                severity=error_data['severity'],
                message=error_data['message'],
                source="demo.log",
                line_number=i,
                raw_line=error_data['message'],
                category=error_data['category']
            )
            
            # Get suggestions
            context = {
                'system_type': 'Linux Server',
                'application': 'Web Application',
                'environment': 'Production'
            }
            
            suggestions = parser.get_troubleshooting_suggestions(entry, context)
            
            print("   Suggestions:")
            for j, suggestion in enumerate(suggestions[:3], 1):
                print(f"     {j}. {suggestion}")
        
        if not ai_enabled:
            print(f"\n💡 Tip: Enable AI for more intelligent, context-aware suggestions!")

def test_ai_providers():
    """Test different AI providers"""
    print("\n🧪 Testing AI Providers:")
    print("=" * 30)
    
    providers = ["local", "openai", "ollama"]
    
    for provider in providers:
        print(f"\n📡 Testing {provider.upper()} provider...")
        
        try:
            parser = LogParser(enable_ai=True, ai_provider=provider)
            
            if parser.enable_ai:
                print(f"   ✅ {provider} provider initialized successfully")
            else:
                print(f"   ⚠️  {provider} provider not available (fallback to static)")
                
        except Exception as e:
            print(f"   ❌ {provider} provider failed: {e}")

if __name__ == "__main__":
    demo_ai_features()
    test_ai_providers()
    
    print(f"\n🎉 Demo completed!")
    print(f"💡 To try the full interface: streamlit run app.py")
    print(f"📚 Read AI_SETUP_GUIDE.md for detailed setup instructions")
