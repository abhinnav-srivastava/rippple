#!/usr/bin/env python3
"""
JSON Report Generator for Impact Analysis

Generates machine-readable JSON reports for integration with other tools
and automated processing.
"""

import json
from typing import Any, Dict, List
from dataclasses import asdict

class JSONReporter:
    """Generates JSON reports for impact analysis"""
    
    def generate_report(self, report, output_path: str):
        """Generate JSON report"""
        # Convert dataclass objects to dictionaries
        report_dict = {
            'metadata': {
                'timestamp': report.timestamp,
                'git_info': report.git_info,
                'version': '1.0.0',
                'generator': 'ImpactAnalyzer'
            },
            'summary': report.summary,
            'changes': [asdict(change) for change in report.changes],
            'impacts': [asdict(impact) for impact in report.impacts],
            'statistics': self._calculate_statistics(report)
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report_dict, f, indent=2, ensure_ascii=False)
    
    def _calculate_statistics(self, report) -> Dict[str, Any]:
        """Calculate additional statistics"""
        stats = {
            'total_files_changed': len(set(change.file_path for change in report.changes)),
            'total_lines_added': len([c for c in report.changes if c.change_type == 'added']),
            'total_lines_deleted': len([c for c in report.changes if c.change_type == 'deleted']),
            'total_lines_modified': len([c for c in report.changes if c.change_type == 'modified']),
            'impact_by_type': self._group_impacts_by_type(report.impacts),
            'impact_by_app': self._group_impacts_by_app(report.impacts),
            'risk_trend': self._calculate_risk_trend(report.impacts)
        }
        return stats
    
    def _group_impacts_by_type(self, impacts) -> Dict[str, int]:
        """Group impacts by type"""
        type_counts = {}
        for impact in impacts:
            impact_type = impact.impact_type
            type_counts[impact_type] = type_counts.get(impact_type, 0) + 1
        return type_counts
    
    def _group_impacts_by_app(self, impacts) -> Dict[str, int]:
        """Group impacts by affected app"""
        app_counts = {}
        for impact in impacts:
            for app in impact.affected_apps:
                app_counts[app] = app_counts.get(app, 0) + 1
        return app_counts
    
    def _calculate_risk_trend(self, impacts) -> Dict[str, float]:
        """Calculate risk trend (percentage of each risk level)"""
        total_impacts = len(impacts)
        if total_impacts == 0:
            return {'low': 0, 'medium': 0, 'high': 0, 'critical': 0}
        
        risk_counts = {'low': 0, 'medium': 0, 'high': 0, 'critical': 0}
        for impact in impacts:
            risk_counts[impact.risk_level] += 1
        
        risk_percentages = {}
        for risk, count in risk_counts.items():
            risk_percentages[risk] = round((count / total_impacts) * 100, 2)
        
        return risk_percentages
