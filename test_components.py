#!/usr/bin/env python3
"""
Simple test script to verify our Log Insight Assistant components work
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from parser_utils import LogParser
    print("✅ parser_utils imported successfully")
    
    from search_articles import ArticleSearcher
    print("✅ search_articles imported successfully")
    
    # Test basic parsing
    parser = LogParser()
    print("✅ LogParser initialized successfully")
    
    # Test with sample log
    if os.path.exists('sample_logs/application.log'):
        print("📋 Testing with sample log file...")
        entries = parser.parse_log_file('sample_logs/application.log')
        print(f"✅ Parsed {len(entries)} log entries")
        
        summary = parser.generate_summary(entries)
        print(f"✅ Generated summary: {summary['total_entries']} total entries")
        print(f"   - Critical: {summary.get('critical_count', 0)}")
        print(f"   - Errors: {summary.get('error_count', 0)}")
        print(f"   - Warnings: {summary.get('warning_count', 0)}")
        
        # Test suggestions
        searcher = ArticleSearcher()
        print("✅ ArticleSearcher initialized successfully")
        
        print("\n🔍 All components working! Ready to test GUI.")
        
    else:
        print("❌ Sample log file not found")
        
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
