#!/usr/bin/env python3
"""
Command Line Interface for Impact Analyzer

This module provides a command-line interface for running impact analysis
on Android Automotive HMI projects.
"""

import argparse
import json
import sys
import os
from pathlib import Path
from typing import Optional, List
import logging

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from core.analyzer import ImpactAnalyzer, AnalysisReport
from reports.html_reporter import HTMLReporter
from reports.json_reporter import JSONReporter
from reports.markdown_reporter import MarkdownReporter

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class ImpactAnalyzerCLI:
    """Command Line Interface for Impact Analyzer"""
    
    def __init__(self):
        self.project_root = Path.cwd()
        self.config_path = self.project_root / "config" / "project_config.json"
        self.analyzer = None
        
    def initialize_analyzer(self):
        """Initialize the impact analyzer"""
        if not self.config_path.exists():
            logger.error(f"Configuration file not found: {self.config_path}")
            logger.info("Please ensure config/project_config.json exists")
            sys.exit(1)
        
        try:
            self.analyzer = ImpactAnalyzer(str(self.project_root), str(self.config_path))
            logger.info("Impact analyzer initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize analyzer: {e}")
            sys.exit(1)
    
    def analyze_changes(self, from_commit: Optional[str] = None, 
                       to_commit: str = "HEAD",
                       output_format: str = "html",
                       output_dir: str = "reports") -> AnalysisReport:
        """Analyze code changes and generate report"""
        if not self.analyzer:
            self.initialize_analyzer()
        
        logger.info(f"Analyzing changes from {from_commit or 'previous commit'} to {to_commit}")
        
        # Get code changes
        changes = self.analyzer.analyze_git_diff(from_commit, to_commit)
        logger.info(f"Found {len(changes)} code changes")
        
        if not changes:
            logger.warning("No code changes found in the specified range")
            return None
        
        # Analyze impact
        impacts = self.analyzer.analyze_impact(changes)
        logger.info(f"Generated {len(impacts)} impact assessments")
        
        # Generate report
        report = self.analyzer.generate_report(changes, impacts)
        
        # Save report
        self._save_report(report, output_format, output_dir)
        
        # Print summary
        self._print_summary(report)
        
        return report
    
    def analyze_file(self, file_path: str, output_format: str = "html",
                    output_dir: str = "reports") -> AnalysisReport:
        """Analyze a specific file for potential impacts"""
        if not self.analyzer:
            self.initialize_analyzer()
        
        file_path = Path(file_path)
        if not file_path.exists():
            logger.error(f"File not found: {file_path}")
            return None
        
        logger.info(f"Analyzing file: {file_path}")
        
        # Create a mock change for the file
        from core.analyzer import CodeChange
        changes = [CodeChange(
            file_path=str(file_path),
            change_type='modified',
            line_number=1,
            content='File analysis'
        )]
        
        # Analyze impact
        impacts = self.analyzer.analyze_impact(changes)
        logger.info(f"Generated {len(impacts)} impact assessments")
        
        # Generate report
        report = self.analyzer.generate_report(changes, impacts)
        
        # Save report
        self._save_report(report, output_format, output_dir)
        
        # Print summary
        self._print_summary(report)
        
        return report
    
    def analyze_staged_changes(self, output_format: str = "html",
                              output_dir: str = "reports") -> AnalysisReport:
        """Analyze staged changes only"""
        return self.analyze_changes(
            from_commit="HEAD",
            to_commit="--cached",
            output_format=output_format,
            output_dir=output_dir
        )
    
    def _save_report(self, report: AnalysisReport, format: str, output_dir: str):
        """Save report in specified format"""
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        timestamp = report.timestamp.replace(':', '-').split('.')[0]
        base_filename = f"impact_report_{timestamp}"
        
        if format == "html":
            reporter = HTMLReporter()
            filename = f"{base_filename}.html"
            filepath = output_path / filename
            reporter.generate_report(report, str(filepath))
            logger.info(f"HTML report saved to: {filepath}")
            
        elif format == "json":
            reporter = JSONReporter()
            filename = f"{base_filename}.json"
            filepath = output_path / filename
            reporter.generate_report(report, str(filepath))
            logger.info(f"JSON report saved to: {filepath}")
            
        elif format == "markdown":
            reporter = MarkdownReporter()
            filename = f"{base_filename}.md"
            filepath = output_path / filename
            reporter.generate_report(report, str(filepath))
            logger.info(f"Markdown report saved to: {filepath}")
            
        else:
            logger.error(f"Unsupported output format: {format}")
            return
        
        # Also create a symlink to latest report
        latest_path = output_path / f"latest_report.{format if format != 'html' else 'html'}"
        try:
            if latest_path.exists():
                latest_path.unlink()
            latest_path.symlink_to(filename)
        except Exception as e:
            logger.warning(f"Could not create latest report symlink: {e}")
    
    def _print_summary(self, report: AnalysisReport):
        """Print a summary of the analysis"""
        print("\n" + "="*60)
        print("IMPACT ANALYSIS SUMMARY")
        print("="*60)
        print(f"Total Changes: {report.summary['total_changes']}")
        print(f"Total Impacts: {report.summary['total_impacts']}")
        print(f"Critical Issues: {report.summary['critical_issues']}")
        print(f"Affected Apps: {', '.join(report.summary['affected_apps'])}")
        print("\nRisk Distribution:")
        for risk, count in report.summary['risk_distribution'].items():
            if count > 0:
                print(f"  {risk.upper()}: {count}")
        
        # Show critical and high risk impacts
        critical_impacts = [i for i in report.impacts if i.risk_level in ['critical', 'high']]
        if critical_impacts:
            print(f"\n⚠️  {len(critical_impacts)} HIGH RISK IMPACTS DETECTED:")
            for impact in critical_impacts:
                print(f"  • {impact.risk_level.upper()}: {impact.description}")
                for rec in impact.recommendations:
                    print(f"    → {rec}")
        
        print("="*60)

def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="Impact Analyzer for Android Automotive HMI Projects",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Analyze changes since last commit
  python cli/impact_analyzer.py analyze

  # Analyze changes between two commits
  python cli/impact_analyzer.py analyze --from abc123 --to def456

  # Analyze staged changes only
  python cli/impact_analyzer.py analyze-staged

  # Analyze a specific file
  python cli/impact_analyzer.py analyze-file apps/navigation/MainActivity.kt

  # Generate JSON report
  python cli/impact_analyzer.py analyze --format json
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Analyze command
    analyze_parser = subparsers.add_parser('analyze', help='Analyze code changes')
    analyze_parser.add_argument('--from', dest='from_commit', 
                               help='Starting commit (default: previous commit)')
    analyze_parser.add_argument('--to', dest='to_commit', default='HEAD',
                               help='Ending commit (default: HEAD)')
    analyze_parser.add_argument('--format', choices=['html', 'json', 'markdown'],
                               default='html', help='Output format')
    analyze_parser.add_argument('--output-dir', default='reports',
                               help='Output directory for reports')
    
    # Analyze staged command
    staged_parser = subparsers.add_parser('analyze-staged', 
                                         help='Analyze staged changes only')
    staged_parser.add_argument('--format', choices=['html', 'json', 'markdown'],
                              default='html', help='Output format')
    staged_parser.add_argument('--output-dir', default='reports',
                              help='Output directory for reports')
    
    # Analyze file command
    file_parser = subparsers.add_parser('analyze-file', 
                                       help='Analyze a specific file')
    file_parser.add_argument('file_path', help='Path to the file to analyze')
    file_parser.add_argument('--format', choices=['html', 'json', 'markdown'],
                            default='html', help='Output format')
    file_parser.add_argument('--output-dir', default='reports',
                            help='Output directory for reports')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    cli = ImpactAnalyzerCLI()
    
    try:
        if args.command == 'analyze':
            cli.analyze_changes(
                from_commit=args.from_commit,
                to_commit=args.to_commit,
                output_format=args.format,
                output_dir=args.output_dir
            )
        elif args.command == 'analyze-staged':
            cli.analyze_staged_changes(
                output_format=args.format,
                output_dir=args.output_dir
            )
        elif args.command == 'analyze-file':
            cli.analyze_file(
                file_path=args.file_path,
                output_format=args.format,
                output_dir=args.output_dir
            )
    except KeyboardInterrupt:
        logger.info("Analysis interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Analysis failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
