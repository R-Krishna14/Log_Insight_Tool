#!/usr/bin/env python3
"""
Log Insight Assistant (LIA) - Command Line Interface

A command-line tool for analyzing log files and generating reports.
"""

import argparse
import sys
import os
from datetime import datetime
from parser_utils import LogParser, Severity
from search_articles import ArticleSearcher
import json

def main():
    parser = argparse.ArgumentParser(
        description="Log Insight Assistant - Analyze log files and generate insights",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s input.log                          # Basic analysis
  %(prog)s input.log --output report.json    # Save results to JSON
  %(prog)s input.log --format csv            # Export to CSV
  %(prog)s input.log --verbose               # Detailed output
  %(prog)s input.log --errors-only           # Show only errors and critical
        """
    )
    
    # Input arguments
    parser.add_argument('input_file', help='Path to the log file to analyze')
    parser.add_argument('-o', '--output', help='Output file path (optional)')
    parser.add_argument('-f', '--format', choices=['json', 'csv', 'text'], 
                       default='text', help='Output format (default: text)')
    
    # Analysis options
    parser.add_argument('--errors-only', action='store_true',
                       help='Show only errors and critical issues')
    parser.add_argument('--max-entries', type=int, default=100,
                       help='Maximum entries to display (default: 100)')
    parser.add_argument('--suggestions', action='store_true',
                       help='Include troubleshooting suggestions')
    
    # Display options
    parser.add_argument('-v', '--verbose', action='store_true',
                       help='Verbose output with detailed information')
    parser.add_argument('--no-summary', action='store_true',
                       help='Skip summary statistics')
    parser.add_argument('--no-color', action='store_true',
                       help='Disable colored output')
    
    args = parser.parse_args()
    
    # Validate input file
    if not os.path.exists(args.input_file):
        print(f"Error: File '{args.input_file}' not found", file=sys.stderr)
        sys.exit(1)
    
    # Initialize components
    log_parser = LogParser()
    article_searcher = ArticleSearcher() if args.suggestions else None
    
    try:
        # Parse the log file
        print(f"🔍 Analyzing log file: {args.input_file}")
        log_entries = log_parser.parse_log_file(args.input_file)
        
        if not log_entries:
            print("No log entries found in the file")
            sys.exit(1)
        
        # Generate summary
        summary = log_parser.generate_summary(log_entries)
        
        # Filter entries if requested
        if args.errors_only:
            log_entries = [
                entry for entry in log_entries 
                if entry.severity in [Severity.CRITICAL, Severity.ERROR]
            ]
        
        # Limit entries for display
        display_entries = log_entries[:args.max_entries]
        
        # Display results based on format
        if args.format == 'text':
            display_text_output(summary, display_entries, args, article_searcher)
        elif args.format == 'json':
            output_json(summary, log_entries, args)
        elif args.format == 'csv':
            output_csv(log_entries, args, log_parser)
        
        print(f"\n✅ Analysis complete. Processed {len(log_entries)} entries.")
        
    except Exception as e:
        print(f"Error analyzing log file: {e}", file=sys.stderr)
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)

def display_text_output(summary, entries, args, article_searcher):
    """Display analysis results in text format"""
    
    # Colors for terminal output
    colors = {
        'CRITICAL': '\033[91m',  # Red
        'ERROR': '\033[93m',     # Yellow
        'WARNING': '\033[94m',   # Blue
        'INFO': '\033[92m',      # Green
        'RESET': '\033[0m'       # Reset
    } if not args.no_color else {k: '' for k in ['CRITICAL', 'ERROR', 'WARNING', 'INFO', 'RESET']}
    
    # Summary section
    if not args.no_summary:
        print(f"\n📊 SUMMARY")
        print("=" * 50)
        print(f"Total Entries: {summary['total_entries']}")
        print(f"Time Range: {summary.get('time_range', 'Unknown')}")
        
        print(f"\nSeverity Breakdown:")
        for severity, count in summary['severity_counts'].items():
            color = colors.get(severity, colors['RESET'])
            print(f"  {color}{severity:<10}: {count:>6}{colors['RESET']}")
        
        print(f"\nCategory Breakdown:")
        for category, count in summary['category_counts'].items():
            print(f"  {category:<15}: {count:>6}")
    
    # Entries section
    if entries:
        error_entries = [e for e in entries if e.severity in [Severity.CRITICAL, Severity.ERROR]]
        
        if error_entries:
            print(f"\n🚨 CRITICAL ISSUES & ERRORS")
            print("=" * 50)
            
            for i, entry in enumerate(error_entries[:20], 1):
                color = colors.get(entry.severity.value, colors['RESET'])
                print(f"\n{i}. {color}[{entry.severity.value}]{colors['RESET']} {entry.timestamp}")
                print(f"   Category: {entry.category}")
                print(f"   Message: {entry.message}")
                
                # Add troubleshooting suggestions if requested
                if args.suggestions and article_searcher:
                    suggestions_list = []
                    try:
                        # Get suggestions from parser
                        parser_suggestions = LogParser().get_troubleshooting_suggestions(entry)
                        suggestions_list.extend(parser_suggestions)
                        
                        # Get articles
                        articles = article_searcher.search_articles(entry, max_results=2)
                        for article in articles:
                            suggestions_list.append(f"Reference: {article.title} - {article.url}")
                    except:
                        pass
                    
                    if suggestions_list:
                        print(f"   💡 Suggestions:")
                        for suggestion in suggestions_list[:3]:  # Limit to 3 suggestions
                            print(f"      - {suggestion}")
                
                if args.verbose and i < 10:  # Show details for first 10 entries in verbose mode
                    print(f"   Raw: {entry.message}")
        
        # Show all entries if verbose and not errors-only
        if args.verbose and not args.errors_only:
            print(f"\n📝 ALL ENTRIES")
            print("=" * 50)
            
            for i, entry in enumerate(entries[:args.max_entries], 1):
                color = colors.get(entry.severity.value, colors['RESET'])
                print(f"{i:3d}. {color}[{entry.severity.value:8}]{colors['RESET']} "
                      f"{entry.timestamp} | {entry.category:<12} | {entry.message}")

def output_json(summary, entries, args):
    """Output results in JSON format"""
    output_data = {
        'summary': summary,
        'entries': [
            {
                'timestamp': entry.timestamp,
                'severity': entry.severity.value,
                'category': entry.category,
                'message': entry.message
            }
            for entry in entries
        ],
        'generated_at': datetime.now().isoformat(),
        'input_file': args.input_file
    }
    
    json_output = json.dumps(output_data, indent=2)
    
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(json_output)
        print(f"JSON report saved to: {args.output}")
    else:
        print(json_output)

def output_csv(entries, args, log_parser):
    """Output results in CSV format"""
    csv_data = log_parser.export_to_csv(entries)
    
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(csv_data)
        print(f"CSV report saved to: {args.output}")
    else:
        print(csv_data)

if __name__ == "__main__":
    main()
