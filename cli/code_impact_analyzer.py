#!/usr/bin/env python3
"""
Code Impact Analyzer CLI

Simple command-line interface for analyzing code-level dependencies
and impact of changes within applications.
"""

import argparse
import sys
import os
from pathlib import Path
from typing import Optional, List
import logging

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from core.code_dependency_analyzer import CodeImpactAnalyzer, DependencyGraph
from core.change_detector import ChangeDetector
from core.recursive_impact_analyzer import RecursiveImpactAnalyzer
from reports.dependency_chain_reporter import DependencyChainReporter

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class CodeImpactAnalyzerCLI:
    """Command Line Interface for Code Impact Analysis"""
    
    def __init__(self):
        self.project_root = Path.cwd()
        self.analyzer = None
        self.change_detector = None
        self.dependency_graph = None
        self.recursive_analyzer = None
        self.reporter = DependencyChainReporter()
        
    def initialize_analyzer(self):
        """Initialize the code impact analyzer"""
        try:
            self.analyzer = CodeImpactAnalyzer(str(self.project_root))
            self.change_detector = ChangeDetector(str(self.project_root))
            self.dependency_graph = DependencyGraph()
            self.recursive_analyzer = RecursiveImpactAnalyzer(self.dependency_graph)
            logger.info("Code impact analyzer initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize analyzer: {e}")
            sys.exit(1)
    
    def analyze_app(self, app_path: str, output_format: str = "html", output_dir: str = "reports") -> bool:
        """Analyze dependencies in an entire app"""
        if not self.analyzer:
            self.initialize_analyzer()
        
        logger.info(f"Analyzing app dependencies: {app_path}")
        
        # Build dependency graph for the app
        analysis_result = self.analyzer.analyze_project(app_path)
        
        if not analysis_result:
            logger.error(f"Failed to analyze app: {app_path}")
            return False
        
        logger.info(f"Found {analysis_result['total_elements']} elements and {analysis_result['total_dependencies']} dependencies")
        
        # Copy graph from analyzer to our graph
        self.dependency_graph = self.analyzer.graph
        
        # Generate dependency report
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        timestamp = Path(app_path).name
        if output_format == "html":
            report_file = output_path / f"dependency_report_{timestamp}.html"
            self.reporter.generate_html_report([], report_file)
        elif output_format == "json":
            report_file = output_path / f"dependency_report_{timestamp}.json"
            self.analyzer.generate_dependency_report(str(report_file))
        else:
            report_file = output_path / f"dependency_report_{timestamp}.txt"
            self.reporter.generate_text_report([], report_file)
        
        logger.info(f"App dependency analysis completed: {report_file}")
        return True
    
    def analyze_changes(self, from_commit: Optional[str] = None, 
                       to_commit: str = "HEAD",
                       app_path: Optional[str] = None,
                       output_format: str = "html",
                       output_dir: str = "reports") -> bool:
        """Analyze impact of code changes"""
        if not self.change_detector:
            self.initialize_analyzer()
        
        logger.info(f"Analyzing code changes from {from_commit or 'previous commit'} to {to_commit}")
        
        # Detect changes
        if from_commit is None:
            changes = self.change_detector.detect_changes(to_commit=to_commit)
        else:
            changes = self.change_detector.detect_changes(from_commit, to_commit)
        
        if not changes:
            logger.warning("No code changes found in the specified range")
            return True
        
        logger.info(f"Found {len(changes)} code changes")
        
        # Filter changes for specific app if specified
        if app_path:
            app_dir = Path(app_path)
            changes = [c for c in changes if app_dir in Path(c.file_path).parents]
            logger.info(f"Filtered to {len(changes)} changes in app: {app_path}")
        
        # Build dependency graph for affected files
        affected_files = set(c.file_path for c in changes)
        for file_path in affected_files:
            self.analyzer._analyze_file(Path(file_path))
        
        # Copy graph from analyzer
        self.dependency_graph = self.analyzer.graph
        
        # Analyze recursive impact for each change
        impact_results = []
        for change in changes:
            logger.info(f"Analyzing impact of {change.change_type} {change.element_type}: {change.element_name}")
            
            impact_result = self.recursive_analyzer.analyze_recursive_impact(change)
            impact_results.append(impact_result)
            
            logger.info(f"Found {impact_result.total_affected_elements} affected elements, "
                       f"risk level: {impact_result.risk_assessment['risk_level']}")
        
        # Generate report
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        timestamp = f"{from_commit or 'prev'}_{to_commit}"
        if output_format == "html":
            report_file = output_path / f"impact_analysis_{timestamp}.html"
            self.reporter.generate_html_report(impact_results, report_file)
        elif output_format == "json":
            report_file = output_path / f"impact_analysis_{timestamp}.json"
            self.reporter.generate_json_report(impact_results, report_file)
        else:
            report_file = output_path / f"impact_analysis_{timestamp}.txt"
            self.reporter.generate_text_report(impact_results, report_file)
        
        # Print summary
        self._print_summary(impact_results)
        
        logger.info(f"Impact analysis completed: {report_file}")
        return True
    
    def analyze_staged_changes(self, app_path: Optional[str] = None,
                              output_format: str = "html",
                              output_dir: str = "reports") -> bool:
        """Analyze staged changes only"""
        if not self.change_detector:
            self.initialize_analyzer()
        
        logger.info("Analyzing staged changes")
        
        changes = self.change_detector.detect_staged_changes()
        
        if not changes:
            logger.warning("No staged changes found")
            return True
        
        logger.info(f"Found {len(changes)} staged changes")
        
        # Filter changes for specific app if specified
        if app_path:
            app_dir = Path(app_path)
            changes = [c for c in changes if app_dir in Path(c.file_path).parents]
            logger.info(f"Filtered to {len(changes)} staged changes in app: {app_path}")
        
        # Build dependency graph for affected files
        affected_files = set(c.file_path for c in changes)
        for file_path in affected_files:
            self.analyzer._analyze_file(Path(file_path))
        
        # Copy graph from analyzer
        self.dependency_graph = self.analyzer.graph
        
        # Analyze recursive impact for each change
        impact_results = []
        for change in changes:
            logger.info(f"Analyzing impact of {change.change_type} {change.element_type}: {change.element_name}")
            
            impact_result = self.recursive_analyzer.analyze_recursive_impact(change)
            impact_results.append(impact_result)
            
            logger.info(f"Found {impact_result.total_affected_elements} affected elements, "
                       f"risk level: {impact_result.risk_assessment['risk_level']}")
        
        # Generate report
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        if output_format == "html":
            report_file = output_path / "staged_changes_impact.html"
            self.reporter.generate_html_report(impact_results, report_file)
        elif output_format == "json":
            report_file = output_path / "staged_changes_impact.json"
            self.reporter.generate_json_report(impact_results, report_file)
        else:
            report_file = output_path / "staged_changes_impact.txt"
            self.reporter.generate_text_report(impact_results, report_file)
        
        # Print summary
        self._print_summary(impact_results)
        
        logger.info(f"Staged changes analysis completed: {report_file}")
        return True
    
    def analyze_file(self, file_path: str, output_format: str = "html",
                    output_dir: str = "reports") -> bool:
        """Analyze dependencies in a specific file"""
        if not self.analyzer:
            self.initialize_analyzer()
        
        file_path_obj = Path(file_path)
        if not file_path_obj.exists():
            logger.error(f"File not found: {file_path}")
            return False
        
        logger.info(f"Analyzing file: {file_path}")
        
        # Analyze the file
        self.analyzer._analyze_file(file_path_obj)
        
        # Copy graph from analyzer
        self.dependency_graph = self.analyzer.graph
        
        # Generate dependency report
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        file_name = file_path_obj.stem
        if output_format == "html":
            report_file = output_path / f"file_dependencies_{file_name}.html"
            self.reporter.generate_html_report([], report_file)
        elif output_format == "json":
            report_file = output_path / f"file_dependencies_{file_name}.json"
            self.analyzer.generate_dependency_report(str(report_file))
        else:
            report_file = output_path / f"file_dependencies_{file_name}.txt"
            self.reporter.generate_text_report([], report_file)
        
        logger.info(f"File dependency analysis completed: {report_file}")
        return True
    
    def _print_summary(self, impact_results: List):
        """Print a summary of the impact analysis"""
        if not impact_results:
            print("No impact analysis results to display")
            return
        
        print("\n" + "="*60)
        print("CODE IMPACT ANALYSIS SUMMARY")
        print("="*60)
        
        total_changes = len(impact_results)
        total_affected = sum(r.total_affected_elements for r in impact_results)
        critical_count = len([r for r in impact_results if r.risk_assessment['risk_level'] == 'critical'])
        high_risk_count = len([r for r in impact_results if r.risk_assessment['risk_level'] in ['critical', 'high']])
        
        print(f"Total Changes: {total_changes}")
        print(f"Total Affected Elements: {total_affected}")
        print(f"Critical Issues: {critical_count}")
        print(f"High Risk Issues: {high_risk_count}")
        
        # Show critical and high risk changes
        critical_high_risk = [r for r in impact_results if r.risk_assessment['risk_level'] in ['critical', 'high']]
        if critical_high_risk:
            print(f"\n⚠️  {len(critical_high_risk)} HIGH RISK CHANGES DETECTED:")
            for result in critical_high_risk:
                change = result.root_change
                print(f"  • {result.risk_assessment['risk_level'].upper()}: {change.change_type} {change.element_type} '{change.element_name}'")
                print(f"    → Affects {result.total_affected_elements} elements, {result.max_chain_depth} max chain depth")
        
        print("="*60)

def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description="Code-Level Impact Analyzer for Android Automotive HMI Projects",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Analyze dependencies in an app
  python cli/code_impact_analyzer.py analyze-app apps/navigation

  # Analyze impact of recent changes
  python cli/code_impact_analyzer.py analyze-changes

  # Analyze staged changes only
  python cli/code_impact_analyzer.py analyze-staged

  # Analyze changes in specific app
  python cli/code_impact_analyzer.py analyze-changes --app apps/navigation

  # Analyze specific file
  python cli/code_impact_analyzer.py analyze-file apps/navigation/MainActivity.kt

  # Generate JSON report
  python cli/code_impact_analyzer.py analyze-changes --format json
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Analyze app command
    app_parser = subparsers.add_parser('analyze-app', help='Analyze dependencies in an app')
    app_parser.add_argument('app_path', help='Path to the app directory')
    app_parser.add_argument('--format', choices=['html', 'json', 'text'],
                           default='html', help='Output format')
    app_parser.add_argument('--output-dir', default='reports',
                           help='Output directory for reports')
    
    # Analyze changes command
    changes_parser = subparsers.add_parser('analyze-changes', help='Analyze impact of code changes')
    changes_parser.add_argument('--from', dest='from_commit', 
                               help='Starting commit (default: previous commit)')
    changes_parser.add_argument('--to', dest='to_commit', default='HEAD',
                               help='Ending commit (default: HEAD)')
    changes_parser.add_argument('--app', dest='app_path',
                               help='Limit analysis to specific app')
    changes_parser.add_argument('--format', choices=['html', 'json', 'text'],
                               default='html', help='Output format')
    changes_parser.add_argument('--output-dir', default='reports',
                               help='Output directory for reports')
    
    # Analyze staged command
    staged_parser = subparsers.add_parser('analyze-staged', 
                                         help='Analyze staged changes only')
    staged_parser.add_argument('--app', dest='app_path',
                              help='Limit analysis to specific app')
    staged_parser.add_argument('--format', choices=['html', 'json', 'text'],
                              default='html', help='Output format')
    staged_parser.add_argument('--output-dir', default='reports',
                              help='Output directory for reports')
    
    # Analyze file command
    file_parser = subparsers.add_parser('analyze-file', 
                                       help='Analyze dependencies in a specific file')
    file_parser.add_argument('file_path', help='Path to the file to analyze')
    file_parser.add_argument('--format', choices=['html', 'json', 'text'],
                            default='html', help='Output format')
    file_parser.add_argument('--output-dir', default='reports',
                            help='Output directory for reports')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    cli = CodeImpactAnalyzerCLI()
    
    try:
        if args.command == 'analyze-app':
            success = cli.analyze_app(
                app_path=args.app_path,
                output_format=args.format,
                output_dir=args.output_dir
            )
        elif args.command == 'analyze-changes':
            success = cli.analyze_changes(
                from_commit=args.from_commit,
                to_commit=args.to_commit,
                app_path=args.app_path,
                output_format=args.format,
                output_dir=args.output_dir
            )
        elif args.command == 'analyze-staged':
            success = cli.analyze_staged_changes(
                app_path=args.app_path,
                output_format=args.format,
                output_dir=args.output_dir
            )
        elif args.command == 'analyze-file':
            success = cli.analyze_file(
                file_path=args.file_path,
                output_format=args.format,
                output_dir=args.output_dir
            )
        
        if not success:
            sys.exit(1)
            
    except KeyboardInterrupt:
        logger.info("Analysis interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Analysis failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
