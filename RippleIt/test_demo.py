#!/usr/bin/env python3
"""
Test script for RippleIt on demo project
"""

import sys
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

from rippleit.core.ripple_analyzer import RippleItAnalyzer
from rippleit.models.project_config import ProjectConfig
from rippleit.reporting.html_reporter import HTMLReporter

def main():
    print("🚀 RippleIt Demo Test")
    print("=" * 50)
    
    # Setup
    demo_project = Path(__file__).parent.parent / "demo_project"
    output_dir = Path(__file__).parent / "demo_reports"
    
    print(f"📁 Project: {demo_project}")
    print(f"📊 Output: {output_dir}")
    
    # Create configuration
    config = ProjectConfig(project_root=demo_project)
    analyzer = RippleItAnalyzer(config)
    
    # Run analysis
    print("\n🔍 Running analysis...")
    summary = analyzer.analyze(uncommitted=True)
    
    print(f"✅ Analysis completed!")
    print(f"📊 Total findings: {summary.total_findings}")
    print(f"🎯 High confidence: {summary.high_confidence}")
    print(f"📈 Medium confidence: {summary.medium_confidence}")
    print(f"📉 Low confidence: {summary.low_confidence}")
    print(f"🚨 Critical issues: {summary.critical_issues}")
    print(f"⏱️  Execution time: {summary.execution_time:.2f}s")
    print(f"📈 Coverage: {summary.coverage_percentage:.1f}%")
    
    # Generate HTML report
    print("\n📊 Generating HTML report...")
    output_dir.mkdir(exist_ok=True)
    reporter = HTMLReporter(output_dir)
    report_file = reporter.generate_report(analyzer.ripple_findings, summary)
    
    print(f"✅ HTML report generated: {report_file}")
    print(f"🌐 Open {report_file} in your browser!")
    
    # Show some findings
    print(f"\n🔍 Sample Findings:")
    for i, finding in enumerate(analyzer.ripple_findings[:3]):
        print(f"  {i+1}. {finding.title}")
        print(f"     File: {finding.file_path}")
        print(f"     Confidence: {finding.confidence_score:.2f}")
        print(f"     Analyzer: {finding.analyzer_name}")
    
    if len(analyzer.ripple_findings) > 3:
        print(f"  ... and {len(analyzer.ripple_findings) - 3} more findings")
    
    print(f"\n🎉 RippleIt demo completed successfully!")
    return 0

if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n❌ Demo interrupted by user")
        sys.exit(130)
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
