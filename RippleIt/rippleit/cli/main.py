"""
RippleIt CLI - Single Entry Point

Professional command-line interface for the RippleIt impact analysis tool.
"""

import argparse
import sys
from pathlib import Path
from typing import Optional

from ..core.ripple_analyzer import RippleItAnalyzer
from ..models.project_config import ProjectConfig
from ..reporting.html_reporter import HTMLReporter


def main():
    """Main CLI entry point for RippleIt."""
    parser = create_argument_parser()
    args = parser.parse_args()
    
    try:
        # Create configuration
        config = create_config(args)
        
        # Create analyzer
        analyzer = RippleItAnalyzer(config)
        
        # Run analysis
        print("🔍 Starting RippleIt analysis...")
        summary = analyzer.analyze(
            commit_hash=args.commit,
            uncommitted=args.uncommitted,
            files=args.files
        )
        
        # Generate reports
        generate_reports(analyzer, summary, args.output, args.format)
        
        # Print summary
        print_analysis_summary(summary)
        
        # Exit with error code if critical issues found
        if summary.critical_issues > 0:
            print(f"\n⚠️  {summary.critical_issues} critical issues found!")
            sys.exit(1)
        
        print("\n✅ Analysis completed successfully!")
        
    except KeyboardInterrupt:
        print("\n❌ Analysis interrupted by user")
        sys.exit(130)
    except Exception as e:
        print(f"\n❌ Analysis failed: {e}")
        sys.exit(1)


def create_argument_parser() -> argparse.ArgumentParser:
    """Create the argument parser."""
    parser = argparse.ArgumentParser(
        prog="rippleit",
        description="RippleIt - Advanced Code Impact Analysis Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  rippleit                                    # Analyze uncommitted changes
  rippleit --commit HEAD~1                   # Analyze changes from last commit
  rippleit --files file1.kt file2.kt         # Analyze specific files
  rippleit --uncommitted --format html       # Analyze uncommitted with HTML output
  rippleit --project /path/to/project        # Analyze specific project
        """
    )
    
    # Analysis scope
    scope_group = parser.add_mutually_exclusive_group()
    scope_group.add_argument(
        "--commit", "-c",
        help="Analyze changes from specific commit (e.g., HEAD~1)"
    )
    scope_group.add_argument(
        "--uncommitted", "-u",
        action="store_true",
        help="Analyze uncommitted changes"
    )
    scope_group.add_argument(
        "--files", "-f",
        nargs="+",
        help="Analyze specific files"
    )
    
    # Project configuration
    parser.add_argument(
        "--project", "-p",
        help="Project root directory (default: current directory)"
    )
    parser.add_argument(
        "--config", "-C",
        help="Configuration file path"
    )
    
    # Output configuration
    parser.add_argument(
        "--output", "-o",
        help="Output directory for reports (default: ./rippleit_reports)"
    )
    parser.add_argument(
        "--format", "-F",
        choices=["html", "json", "markdown", "text"],
        default="html",
        help="Report format (default: html)"
    )
    
    # Analysis options
    parser.add_argument(
        "--parallel", "-P",
        action="store_true",
        default=True,
        help="Run analysis techniques in parallel"
    )
    parser.add_argument(
        "--max-workers", "-w",
        type=int,
        default=4,
        help="Maximum number of parallel workers"
    )
    parser.add_argument(
        "--timeout", "-t",
        type=int,
        default=300,
        help="Timeout for analysis techniques in seconds"
    )
    
    # Verbosity
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose output"
    )
    parser.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="Suppress non-essential output"
    )
    
    return parser


def create_config(args) -> ProjectConfig:
    """Create project configuration from arguments."""
    project_root = Path(args.project) if args.project else Path.cwd()
    
    config = ProjectConfig(
        project_root=project_root,
        output_dir=Path(args.output) if args.output else project_root / "rippleit_reports"
    )
    
    # Override configuration settings
    if args.parallel is not None:
        config.analysis_config.parallel_execution = args.parallel
    
    if args.max_workers:
        config.analysis_config.max_workers = args.max_workers
    
    if args.timeout:
        config.analysis_config.timeout_seconds = args.timeout
    
    return config


def generate_reports(analyzer: RippleItAnalyzer, 
                    summary, 
                    output_dir: Optional[str], 
                    format_type: str):
    """Generate reports in the specified format."""
    output_path = Path(output_dir) if output_dir else Path("rippleit_reports")
    output_path.mkdir(parents=True, exist_ok=True)
    
    if format_type == "html":
        reporter = HTMLReporter(output_path)
        report_file = reporter.generate_report(analyzer.ripple_findings, summary)
        print(f"📊 HTML report generated: {report_file}")
    
    elif format_type == "json":
        import json
        report_data = {
            "summary": summary.to_dict(),
            "findings": [f.to_dict() for f in analyzer.ripple_findings]
        }
        report_file = output_path / "rippleit_report.json"
        with open(report_file, 'w') as f:
            json.dump(report_data, f, indent=2, default=str)
        print(f"📊 JSON report generated: {report_file}")
    
    elif format_type == "markdown":
        report_file = output_path / "rippleit_report.md"
        with open(report_file, 'w') as f:
            f.write(generate_markdown_report(summary, analyzer.ripple_findings))
        print(f"📊 Markdown report generated: {report_file}")
    
    elif format_type == "text":
        report_file = output_path / "rippleit_report.txt"
        with open(report_file, 'w') as f:
            f.write(generate_text_report(summary, analyzer.ripple_findings))
        print(f"📊 Text report generated: {report_file}")


def generate_markdown_report(summary, findings) -> str:
    """Generate markdown report."""
    report = []
    report.append("# RippleIt Analysis Report\n")
    report.append(f"**Total Findings:** {summary.total_findings}")
    report.append(f"**High Confidence:** {summary.high_confidence}")
    report.append(f"**Medium Confidence:** {summary.medium_confidence}")
    report.append(f"**Low Confidence:** {summary.low_confidence}")
    report.append(f"**Critical Issues:** {summary.critical_issues}")
    report.append(f"**Execution Time:** {summary.execution_time:.2f}s\n")
    
    if findings:
        report.append("## Findings\n")
        for finding in findings[:10]:  # Show first 10 findings
            report.append(f"### {finding.title}")
            report.append(f"- **File:** {finding.file_path}")
            report.append(f"- **Severity:** {finding.severity.value}")
            report.append(f"- **Confidence:** {finding.confidence_score:.2f}")
            report.append(f"- **Analyzer:** {finding.analyzer_name}\n")
    
    return "\n".join(report)


def generate_text_report(summary, findings) -> str:
    """Generate text report."""
    report = []
    report.append("RIPPLEIT ANALYSIS REPORT")
    report.append("=" * 50)
    report.append(f"Total Findings: {summary.total_findings}")
    report.append(f"High Confidence: {summary.high_confidence}")
    report.append(f"Medium Confidence: {summary.medium_confidence}")
    report.append(f"Low Confidence: {summary.low_confidence}")
    report.append(f"Critical Issues: {summary.critical_issues}")
    report.append(f"Execution Time: {summary.execution_time:.2f}s")
    report.append("")
    
    if findings:
        report.append("FINDINGS:")
        report.append("-" * 30)
        for finding in findings[:10]:  # Show first 10 findings
            report.append(f"Title: {finding.title}")
            report.append(f"File: {finding.file_path}")
            report.append(f"Severity: {finding.severity.value}")
            report.append(f"Confidence: {finding.confidence_score:.2f}")
            report.append(f"Analyzer: {finding.analyzer_name}")
            report.append("")
    
    return "\n".join(report)


def print_analysis_summary(summary):
    """Print analysis summary to console."""
    print("\n" + "=" * 60)
    print("🔍 RIPPLEIT ANALYSIS SUMMARY")
    print("=" * 60)
    print(f"📊 Total Findings: {summary.total_findings}")
    print(f"🎯 High Confidence: {summary.high_confidence}")
    print(f"📈 Medium Confidence: {summary.medium_confidence}")
    print(f"📉 Low Confidence: {summary.low_confidence}")
    print(f"🚨 Critical Issues: {summary.critical_issues}")
    print(f"⏱️  Execution Time: {summary.execution_time:.2f}s")
    print(f"📈 Coverage: {summary.coverage_percentage:.1f}%")
    print("=" * 60)


if __name__ == "__main__":
    main()