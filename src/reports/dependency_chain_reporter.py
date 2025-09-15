#!/usr/bin/env python3
"""
Dependency Chain Reporter

This module generates reports showing dependency chains and impact analysis
for code changes within applications.
"""

import json
from datetime import datetime
from typing import List, Dict, Any
from pathlib import Path
import logging

from ..core.recursive_impact_analyzer import RecursiveImpactResult, ImpactChain
from ..core.change_detector import ElementChange
from ..core.code_dependency_analyzer import CodeElement, Dependency

logger = logging.getLogger(__name__)

class DependencyChainReporter:
    """Generates dependency chain reports"""
    
    def generate_html_report(self, results: List[RecursiveImpactResult], output_path: str):
        """Generate HTML report with dependency chains"""
        html_content = self._build_html_content(results)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        logger.info(f"HTML dependency report generated: {output_path}")
    
    def generate_json_report(self, results: List[RecursiveImpactResult], output_path: str):
        """Generate JSON report with dependency chains"""
        report_data = self._build_json_data(results)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False, default=str)
        
        logger.info(f"JSON dependency report generated: {output_path}")
    
    def generate_text_report(self, results: List[RecursiveImpactResult], output_path: str):
        """Generate text report with dependency chains"""
        text_content = self._build_text_content(results)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(text_content)
        
        logger.info(f"Text dependency report generated: {output_path}")
    
    def _build_html_content(self, results: List[RecursiveImpactResult]) -> str:
        """Build HTML content for dependency report"""
        return f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Code Dependency Impact Analysis</title>
    <style>
        {self._get_css_styles()}
    </style>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
</head>
<body>
    <div class="container">
        <header class="report-header">
            <h1>🔗 Code Dependency Impact Analysis</h1>
            <div class="report-meta">
                <span class="timestamp">Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</span>
                <span class="changes-count">Changes Analyzed: {len(results)}</span>
            </div>
        </header>

        <div class="summary-section">
            <h2>📊 Summary</h2>
            {self._build_summary_html(results)}
        </div>

        <div class="changes-section">
            <h2>🔍 Detailed Analysis</h2>
            {self._build_changes_html(results)}
        </div>

        <div class="dependency-charts">
            <h2>📈 Impact Distribution</h2>
            <canvas id="impactChart" width="400" height="200"></canvas>
        </div>
    </div>

    <script>
        {self._get_javascript_code(results)}
    </script>
</body>
</html>
        """
    
    def _get_css_styles(self) -> str:
        """Get CSS styles for the report"""
        return """
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            background-color: #f5f5f5;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }

        .report-header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
            text-align: center;
        }

        .report-header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
        }

        .report-meta {
            display: flex;
            justify-content: center;
            gap: 20px;
            font-size: 0.9em;
            opacity: 0.9;
        }

        .summary-section, .changes-section, .dependency-charts {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            margin-bottom: 30px;
        }

        .summary-cards {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }

        .summary-card {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
            border-left: 4px solid #007bff;
        }

        .summary-card h3 {
            color: #666;
            margin-bottom: 10px;
            font-size: 0.9em;
            text-transform: uppercase;
            letter-spacing: 1px;
        }

        .summary-card .number {
            font-size: 2em;
            font-weight: bold;
            color: #333;
        }

        .change-item {
            border: 1px solid #ddd;
            border-radius: 8px;
            margin-bottom: 20px;
            overflow: hidden;
        }

        .change-header {
            background: #f8f9fa;
            padding: 15px 20px;
            border-bottom: 1px solid #ddd;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .change-title {
            font-weight: bold;
            color: #333;
        }

        .risk-badge {
            padding: 5px 12px;
            border-radius: 20px;
            font-size: 0.8em;
            font-weight: bold;
            text-transform: uppercase;
        }

        .risk-badge.critical {
            background: #dc3545;
            color: white;
        }

        .risk-badge.high {
            background: #fd7e14;
            color: white;
        }

        .risk-badge.medium {
            background: #ffc107;
            color: #333;
        }

        .risk-badge.low {
            background: #28a745;
            color: white;
        }

        .dependency-chain {
            padding: 20px;
            background: #f8f9fa;
        }

        .chain-item {
            display: flex;
            align-items: center;
            margin-bottom: 10px;
            padding: 10px;
            background: white;
            border-radius: 5px;
            border-left: 3px solid #007bff;
        }

        .chain-element {
            flex: 1;
            font-family: monospace;
            font-size: 0.9em;
        }

        .chain-arrow {
            margin: 0 10px;
            color: #666;
            font-weight: bold;
        }

        .impact-details {
            margin-top: 15px;
            padding: 15px;
            background: #e9ecef;
            border-radius: 5px;
        }

        .impact-details h4 {
            margin-bottom: 10px;
            color: #495057;
        }

        .impact-stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 10px;
            margin-top: 10px;
        }

        .stat-item {
            text-align: center;
            padding: 10px;
            background: white;
            border-radius: 5px;
        }

        .stat-value {
            font-size: 1.5em;
            font-weight: bold;
            color: #007bff;
        }

        .stat-label {
            font-size: 0.8em;
            color: #666;
            text-transform: uppercase;
        }

        .critical-path {
            background: #fff3cd;
            border-left-color: #ffc107;
        }

        .critical-path .chain-element {
            color: #856404;
            font-weight: bold;
        }

        h2 {
            color: #333;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid #007bff;
        }

        @media (max-width: 768px) {
            .container {
                padding: 10px;
            }
            
            .report-header h1 {
                font-size: 2em;
            }
            
            .report-meta {
                flex-direction: column;
                gap: 10px;
            }
            
            .summary-cards {
                grid-template-columns: repeat(2, 1fr);
            }
        }
        """
    
    def _build_summary_html(self, results: List[RecursiveImpactResult]) -> str:
        """Build summary section HTML"""
        total_changes = len(results)
        total_affected = sum(r.total_affected_elements for r in results)
        critical_changes = len([r for r in results if r.risk_assessment['risk_level'] == 'critical'])
        high_risk_changes = len([r for r in results if r.risk_assessment['risk_level'] in ['critical', 'high']])
        
        return f"""
        <div class="summary-cards">
            <div class="summary-card">
                <h3>Total Changes</h3>
                <div class="number">{total_changes}</div>
            </div>
            <div class="summary-card">
                <h3>Affected Elements</h3>
                <div class="number">{total_affected}</div>
            </div>
            <div class="summary-card">
                <h3>Critical Issues</h3>
                <div class="number" style="color: #dc3545;">{critical_changes}</div>
            </div>
            <div class="summary-card">
                <h3>High Risk</h3>
                <div class="number" style="color: #fd7e14;">{high_risk_changes}</div>
            </div>
        </div>
        """
    
    def _build_changes_html(self, results: List[RecursiveImpactResult]) -> str:
        """Build changes section HTML"""
        if not results:
            return '<p class="no-data">No changes to analyze</p>'
        
        changes_html = []
        
        for result in results:
            change = result.root_change
            risk_level = result.risk_assessment['risk_level']
            
            # Build dependency chains HTML
            chains_html = self._build_chains_html(result.impact_chains)
            
            # Build critical paths HTML
            critical_paths_html = self._build_critical_paths_html(result.critical_paths)
            
            changes_html.append(f"""
            <div class="change-item">
                <div class="change-header">
                    <div class="change-title">
                        {change.change_type.title()} {change.element_type}: {change.element_name}
                        <br><small style="color: #666; font-weight: normal;">{Path(change.file_path).name}:{change.line_number}</small>
                    </div>
                    <span class="risk-badge {risk_level}">{risk_level}</span>
                </div>
                
                <div class="dependency-chain">
                    <h4>Dependency Chains ({len(result.impact_chains)} chains found)</h4>
                    {chains_html}
                    
                    <div class="impact-details">
                        <h4>Impact Statistics</h4>
                        <div class="impact-stats">
                            <div class="stat-item">
                                <div class="stat-value">{result.total_affected_elements}</div>
                                <div class="stat-label">Affected Elements</div>
                            </div>
                            <div class="stat-item">
                                <div class="stat-value">{result.max_chain_depth}</div>
                                <div class="stat-label">Max Chain Depth</div>
                            </div>
                            <div class="stat-item">
                                <div class="stat-value">{len(result.critical_paths)}</div>
                                <div class="stat-label">Critical Paths</div>
                            </div>
                            <div class="stat-item">
                                <div class="stat-value">{result.risk_assessment['risk_score']:.2f}</div>
                                <div class="stat-label">Risk Score</div>
                            </div>
                        </div>
                    </div>
                    
                    {critical_paths_html}
                </div>
            </div>
            """)
        
        return ''.join(changes_html)
    
    def _build_chains_html(self, chains: List[ImpactChain]) -> str:
        """Build dependency chains HTML"""
        if not chains:
            return '<p class="no-data">No dependency chains found</p>'
        
        chains_html = []
        
        for i, chain in enumerate(chains[:5]):  # Show max 5 chains
            chain_elements = [chain.root_change.element_name] + [e.name for e in chain.affected_elements]
            
            chain_html = f"""
            <div class="chain-item">
                <div class="chain-element">
                    <strong>Chain {i + 1}</strong> ({chain.impact_level} impact, confidence: {chain.confidence:.2f})
                </div>
            </div>
            <div class="chain-item">
                <div class="chain-element">
                    {' → '.join(chain_elements)}
                </div>
            </div>
            """
            chains_html.append(chain_html)
        
        if len(chains) > 5:
            chains_html.append(f'<p class="no-data">... and {len(chains) - 5} more chains</p>')
        
        return ''.join(chains_html)
    
    def _build_critical_paths_html(self, critical_paths: List[List[CodeElement]]) -> str:
        """Build critical paths HTML"""
        if not critical_paths:
            return ''
        
        paths_html = []
        
        for i, path in enumerate(critical_paths[:3]):  # Show max 3 critical paths
            path_elements = [e.name for e in path]
            
            paths_html.append(f"""
            <div class="impact-details" style="margin-top: 15px;">
                <h4>Critical Path {i + 1}</h4>
                <div class="chain-item critical-path">
                    <div class="chain-element">
                        {' → '.join(path_elements)}
                    </div>
                </div>
            </div>
            """)
        
        return ''.join(paths_html)
    
    def _get_javascript_code(self, results: List[RecursiveImpactResult]) -> str:
        """Get JavaScript code for charts"""
        risk_counts = {'critical': 0, 'high': 0, 'medium': 0, 'low': 0}
        
        for result in results:
            risk_level = result.risk_assessment['risk_level']
            risk_counts[risk_level] += 1
        
        return f"""
        const ctx = document.getElementById('impactChart').getContext('2d');
        new Chart(ctx, {{
            type: 'doughnut',
            data: {{
                labels: ['Critical', 'High', 'Medium', 'Low'],
                datasets: [{{
                    data: [{risk_counts['critical']}, {risk_counts['high']}, {risk_counts['medium']}, {risk_counts['low']}],
                    backgroundColor: [
                        '#dc3545',
                        '#fd7e14', 
                        '#ffc107',
                        '#28a745'
                    ]
                }}]
            }},
            options: {{
                responsive: true,
                plugins: {{
                    legend: {{
                        position: 'bottom'
                    }}
                }}
            }}
        }});
        """
    
    def _build_json_data(self, results: List[RecursiveImpactResult]) -> Dict[str, Any]:
        """Build JSON data for report"""
        return {
            'metadata': {
                'timestamp': datetime.now().isoformat(),
                'total_changes': len(results),
                'generator': 'CodeDependencyAnalyzer'
            },
            'summary': {
                'total_affected_elements': sum(r.total_affected_elements for r in results),
                'critical_changes': len([r for r in results if r.risk_assessment['risk_level'] == 'critical']),
                'high_risk_changes': len([r for r in results if r.risk_assessment['risk_level'] in ['critical', 'high']]),
                'max_chain_depth': max([r.max_chain_depth for r in results], default=0)
            },
            'results': [
                {
                    'change': {
                        'element_name': result.root_change.element_name,
                        'element_type': result.root_change.element_type,
                        'change_type': result.root_change.change_type,
                        'file_path': result.root_change.file_path,
                        'line_number': result.root_change.line_number,
                        'impact_level': result.root_change.impact_level
                    },
                    'impact_analysis': {
                        'total_affected_elements': result.total_affected_elements,
                        'max_chain_depth': result.max_chain_depth,
                        'critical_paths_count': len(result.critical_paths),
                        'impact_chains_count': len(result.impact_chains)
                    },
                    'risk_assessment': result.risk_assessment,
                    'dependency_chains': [
                        {
                            'impact_level': chain.impact_level,
                            'confidence': chain.confidence,
                            'affected_elements': [e.name for e in chain.affected_elements],
                            'dependency_path': [
                                {
                                    'from': dep.from_element.name,
                                    'to': dep.to_element.name,
                                    'type': dep.dependency_type,
                                    'context': dep.usage_context
                                } for dep in chain.dependency_path
                            ]
                        } for chain in result.impact_chains
                    ],
                    'critical_paths': [
                        [e.name for e in path] for path in result.critical_paths
                    ]
                } for result in results
            ]
        }
    
    def _build_text_content(self, results: List[RecursiveImpactResult]) -> str:
        """Build text content for report"""
        content = []
        
        content.append("=" * 60)
        content.append("CODE DEPENDENCY IMPACT ANALYSIS REPORT")
        content.append("=" * 60)
        content.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        content.append(f"Total Changes Analyzed: {len(results)}")
        content.append("")
        
        # Summary
        total_affected = sum(r.total_affected_elements for r in results)
        critical_changes = len([r for r in results if r.risk_assessment['risk_level'] == 'critical'])
        
        content.append("SUMMARY:")
        content.append("-" * 20)
        content.append(f"Total Affected Elements: {total_affected}")
        content.append(f"Critical Changes: {critical_changes}")
        content.append("")
        
        # Detailed results
        for i, result in enumerate(results, 1):
            change = result.root_change
            
            content.append(f"CHANGE {i}: {change.change_type.upper()} {change.element_type.upper()}")
            content.append("-" * 50)
            content.append(f"Element: {change.element_name}")
            content.append(f"File: {change.file_path}")
            content.append(f"Line: {change.line_number}")
            content.append(f"Risk Level: {result.risk_assessment['risk_level'].upper()}")
            content.append(f"Risk Score: {result.risk_assessment['risk_score']:.2f}")
            content.append(f"Affected Elements: {result.total_affected_elements}")
            content.append(f"Max Chain Depth: {result.max_chain_depth}")
            content.append("")
            
            # Dependency chains
            if result.impact_chains:
                content.append("DEPENDENCY CHAINS:")
                for j, chain in enumerate(result.impact_chains[:3], 1):
                    chain_elements = [change.element_name] + [e.name for e in chain.affected_elements]
                    content.append(f"  Chain {j}: {' → '.join(chain_elements)}")
                    content.append(f"    Impact: {chain.impact_level}, Confidence: {chain.confidence:.2f}")
                content.append("")
            
            # Critical paths
            if result.critical_paths:
                content.append("CRITICAL PATHS:")
                for j, path in enumerate(result.critical_paths[:2], 1):
                    path_elements = [e.name for e in path]
                    content.append(f"  Path {j}: {' → '.join(path_elements)}")
                content.append("")
            
            content.append("=" * 60)
            content.append("")
        
        return '\n'.join(content)
