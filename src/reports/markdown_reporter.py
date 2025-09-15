#!/usr/bin/env python3
"""
Markdown Report Generator for Impact Analysis

Generates human-readable Markdown reports suitable for documentation,
GitHub issues, and team communication.
"""

from datetime import datetime
from typing import List, Dict, Any

class MarkdownReporter:
    """Generates Markdown reports for impact analysis"""
    
    def generate_report(self, report, output_path: str):
        """Generate Markdown report"""
        markdown_content = self._build_markdown(report)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
    
    def _build_markdown(self, report) -> str:
        """Build the complete Markdown report"""
        content = []
        
        # Header
        content.append("# 🚗 Android Automotive HMI Impact Analysis Report")
        content.append("")
        content.append(f"**Generated:** {report.timestamp}")
        content.append(f"**Commit:** `{report.git_info.get('commit', 'unknown')[:8]}`")
        content.append(f"**Branch:** `{report.git_info.get('branch', 'unknown')}`")
        content.append("")
        
        # Executive Summary
        content.append("## 📊 Executive Summary")
        content.append("")
        content.append(f"- **Total Changes:** {report.summary['total_changes']}")
        content.append(f"- **Total Impacts:** {report.summary['total_impacts']}")
        content.append(f"- **Critical Issues:** {report.summary['critical_issues']}")
        content.append(f"- **Affected Apps:** {len(report.summary['affected_apps'])}")
        content.append("")
        
        # Risk Distribution
        content.append("### Risk Distribution")
        content.append("")
        risk_dist = report.summary['risk_distribution']
        for risk_level, count in risk_dist.items():
            if count > 0:
                emoji = self._get_risk_emoji(risk_level)
                content.append(f"- {emoji} **{risk_level.upper()}:** {count}")
        content.append("")
        
        # Affected Apps
        if report.summary['affected_apps']:
            content.append("## 📱 Affected Applications")
            content.append("")
            for app in report.summary['affected_apps']:
                content.append(f"- 🏷️ `{app}`")
            content.append("")
        
        # Critical Issues
        critical_impacts = [i for i in report.impacts if i.risk_level in ['critical', 'high']]
        if critical_impacts:
            content.append("## ⚠️ Critical & High Risk Issues")
            content.append("")
            for impact in critical_impacts:
                content.append(f"### {self._get_risk_emoji(impact.risk_level)} {impact.risk_level.upper()} Risk")
                content.append("")
                content.append(f"**Impact Type:** {impact.impact_type}")
                content.append("")
                content.append(f"**Description:** {impact.description}")
                content.append("")
                
                if impact.affected_files:
                    content.append("**Affected Files:**")
                    for file_path in impact.affected_files:
                        content.append(f"- `{file_path}`")
                    content.append("")
                
                if impact.recommendations:
                    content.append("**Recommendations:**")
                    for rec in impact.recommendations:
                        content.append(f"- {rec}")
                    content.append("")
        
        # All Impacts
        content.append("## 🔍 Detailed Impact Analysis")
        content.append("")
        for impact in report.impacts:
            content.append(f"### {self._get_risk_emoji(impact.risk_level)} {impact.impact_type.title()} Impact ({impact.risk_level.upper()})")
            content.append("")
            content.append(f"{impact.description}")
            content.append("")
            
            if impact.affected_files:
                content.append("**Files:**")
                for file_path in impact.affected_files:
                    content.append(f"- `{file_path}`")
                content.append("")
            
            if impact.affected_apps:
                content.append("**Affected Apps:**")
                for app in impact.affected_apps:
                    content.append(f"- `{app}`")
                content.append("")
            
            if impact.recommendations:
                content.append("**Recommendations:**")
                for rec in impact.recommendations:
                    content.append(f"- {rec}")
                content.append("")
        
        # Code Changes
        content.append("## 📝 Code Changes")
        content.append("")
        for change in report.changes:
            content.append(f"### {change.change_type.title()}: `{change.file_path}`")
            content.append("")
            content.append(f"**Line {change.line_number}:**")
            content.append("")
            content.append("```kotlin")
            content.append(change.content[:200] + ("..." if len(change.content) > 200 else ""))
            content.append("```")
            content.append("")
        
        # Recommendations Summary
        all_recommendations = []
        for impact in report.impacts:
            all_recommendations.extend(impact.recommendations)
        
        if all_recommendations:
            unique_recommendations = list(set(all_recommendations))
            content.append("## 💡 Action Items")
            content.append("")
            for i, rec in enumerate(unique_recommendations, 1):
                content.append(f"{i}. {rec}")
            content.append("")
        
        # Footer
        content.append("---")
        content.append("")
        content.append("*This report was generated automatically by the Impact Analyzer tool.*")
        content.append(f"*Generated at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*")
        
        return "\n".join(content)
    
    def _get_risk_emoji(self, risk_level: str) -> str:
        """Get emoji for risk level"""
        emoji_map = {
            'critical': '🔴',
            'high': '🟠',
            'medium': '🟡',
            'low': '🟢'
        }
        return emoji_map.get(risk_level.lower(), '⚪')
