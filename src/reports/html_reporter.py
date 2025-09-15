#!/usr/bin/env python3
"""
HTML Report Generator for Impact Analysis

Generates comprehensive HTML reports with interactive features,
dependency graphs, and detailed impact analysis.
"""

import json
from datetime import datetime
from typing import List, Dict, Any
from pathlib import Path
import base64

class HTMLReporter:
    """Generates HTML reports for impact analysis"""
    
    def __init__(self):
        self.template = self._load_template()
    
    def _load_template(self) -> str:
        """Load HTML template"""
        return """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Impact Analysis Report</title>
    <style>
        {css_styles}
    </style>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/vis-network@latest/dist/vis-network.min.js"></script>
</head>
<body>
    <div class="container">
        <header class="report-header">
            <h1>🚗 Android Automotive HMI Impact Analysis</h1>
            <div class="report-meta">
                <span class="timestamp">Generated: {timestamp}</span>
                <span class="git-info">Commit: {commit_hash}</span>
                <span class="git-info">Branch: {branch}</span>
            </div>
        </header>

        <div class="summary-cards">
            <div class="card total-changes">
                <h3>Total Changes</h3>
                <div class="number">{total_changes}</div>
            </div>
            <div class="card total-impacts">
                <h3>Total Impacts</h3>
                <div class="number">{total_impacts}</div>
            </div>
            <div class="card critical-issues">
                <h3>Critical Issues</h3>
                <div class="number critical">{critical_issues}</div>
            </div>
            <div class="card affected-apps">
                <h3>Affected Apps</h3>
                <div class="number">{affected_apps_count}</div>
            </div>
        </div>

        <div class="risk-distribution">
            <h2>Risk Distribution</h2>
            <canvas id="riskChart" width="400" height="200"></canvas>
        </div>

        <div class="affected-apps">
            <h2>Affected Applications</h2>
            <div class="apps-grid">
                {affected_apps_html}
            </div>
        </div>

        <div class="dependency-graph">
            <h2>Dependency Graph</h2>
            <div id="network" style="height: 500px; border: 1px solid #ddd;"></div>
        </div>

        <div class="detailed-impacts">
            <h2>Detailed Impact Analysis</h2>
            {impacts_html}
        </div>

        <div class="changes-detail">
            <h2>Code Changes</h2>
            {changes_html}
        </div>

        <div class="recommendations">
            <h2>Recommendations</h2>
            <div class="recommendations-list">
                {recommendations_html}
            </div>
        </div>
    </div>

    <script>
        {javascript_code}
    </script>
</body>
</html>
        """
    
    def generate_report(self, report, output_path: str):
        """Generate HTML report"""
        html_content = self.template.format(
            css_styles=self._get_css_styles(),
            timestamp=report.timestamp,
            commit_hash=report.git_info.get('commit', 'unknown')[:8],
            branch=report.git_info.get('branch', 'unknown'),
            total_changes=report.summary['total_changes'],
            total_impacts=report.summary['total_impacts'],
            critical_issues=report.summary['critical_issues'],
            affected_apps_count=len(report.summary['affected_apps']),
            affected_apps_html=self._generate_affected_apps_html(report.summary['affected_apps']),
            impacts_html=self._generate_impacts_html(report.impacts),
            changes_html=self._generate_changes_html(report.changes),
            recommendations_html=self._generate_recommendations_html(report.impacts),
            javascript_code=self._get_javascript_code(report)
        )
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
    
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

        .summary-cards {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }

        .card {
            background: white;
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            text-align: center;
        }

        .card h3 {
            color: #666;
            margin-bottom: 10px;
            font-size: 0.9em;
            text-transform: uppercase;
            letter-spacing: 1px;
        }

        .card .number {
            font-size: 2.5em;
            font-weight: bold;
            color: #333;
        }

        .card .number.critical {
            color: #e74c3c;
        }

        .risk-distribution {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            margin-bottom: 30px;
        }

        .risk-distribution h2 {
            margin-bottom: 20px;
            color: #333;
        }

        .affected-apps {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            margin-bottom: 30px;
        }

        .apps-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 15px;
        }

        .app-badge {
            background: #3498db;
            color: white;
            padding: 10px 15px;
            border-radius: 20px;
            text-align: center;
            font-weight: 500;
        }

        .dependency-graph {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            margin-bottom: 30px;
        }

        .detailed-impacts {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            margin-bottom: 30px;
        }

        .impact-item {
            border-left: 4px solid #ddd;
            padding: 20px;
            margin-bottom: 20px;
            background: #f9f9f9;
            border-radius: 0 5px 5px 0;
        }

        .impact-item.critical {
            border-left-color: #e74c3c;
            background: #fdf2f2;
        }

        .impact-item.high {
            border-left-color: #f39c12;
            background: #fef9e7;
        }

        .impact-item.medium {
            border-left-color: #f1c40f;
            background: #fefcf0;
        }

        .impact-item.low {
            border-left-color: #27ae60;
            background: #f0f9f0;
        }

        .impact-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 10px;
        }

        .risk-badge {
            padding: 5px 10px;
            border-radius: 15px;
            font-size: 0.8em;
            font-weight: bold;
            text-transform: uppercase;
        }

        .risk-badge.critical {
            background: #e74c3c;
            color: white;
        }

        .risk-badge.high {
            background: #f39c12;
            color: white;
        }

        .risk-badge.medium {
            background: #f1c40f;
            color: #333;
        }

        .risk-badge.low {
            background: #27ae60;
            color: white;
        }

        .impact-description {
            margin-bottom: 15px;
            color: #555;
        }

        .affected-files {
            margin-bottom: 15px;
        }

        .affected-files h4 {
            color: #666;
            margin-bottom: 5px;
        }

        .file-list {
            display: flex;
            flex-wrap: wrap;
            gap: 5px;
        }

        .file-tag {
            background: #ecf0f1;
            padding: 3px 8px;
            border-radius: 10px;
            font-size: 0.8em;
            font-family: monospace;
        }

        .recommendations-list {
            margin-bottom: 15px;
        }

        .recommendation-item {
            background: #e8f4fd;
            padding: 10px 15px;
            margin-bottom: 8px;
            border-radius: 5px;
            border-left: 3px solid #3498db;
        }

        .changes-detail {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            margin-bottom: 30px;
        }

        .change-item {
            border: 1px solid #ddd;
            border-radius: 5px;
            margin-bottom: 15px;
            overflow: hidden;
        }

        .change-header {
            background: #f8f9fa;
            padding: 15px;
            border-bottom: 1px solid #ddd;
            font-weight: bold;
        }

        .change-content {
            padding: 15px;
            font-family: monospace;
            background: #f8f9fa;
            font-size: 0.9em;
        }

        .recommendations {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }

        h2 {
            color: #333;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid #3498db;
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
    
    def _generate_affected_apps_html(self, affected_apps: List[str]) -> str:
        """Generate HTML for affected apps"""
        if not affected_apps:
            return '<p class="no-data">No apps affected</p>'
        
        app_badges = []
        for app in affected_apps:
            app_badges.append(f'<div class="app-badge">{app}</div>')
        
        return ''.join(app_badges)
    
    def _generate_impacts_html(self, impacts) -> str:
        """Generate HTML for impacts"""
        if not impacts:
            return '<p class="no-data">No impacts detected</p>'
        
        impact_items = []
        for impact in impacts:
            risk_class = impact.risk_level.lower()
            
            affected_files_html = ''
            if impact.affected_files:
                file_tags = [f'<span class="file-tag">{file}</span>' for file in impact.affected_files]
                affected_files_html = f'''
                <div class="affected-files">
                    <h4>Affected Files:</h4>
                    <div class="file-list">{''.join(file_tags)}</div>
                </div>
                '''
            
            recommendations_html = ''
            if impact.recommendations:
                rec_items = [f'<div class="recommendation-item">{rec}</div>' for rec in impact.recommendations]
                recommendations_html = f'''
                <div class="recommendations-list">
                    <h4>Recommendations:</h4>
                    {''.join(rec_items)}
                </div>
                '''
            
            impact_items.append(f'''
            <div class="impact-item {risk_class}">
                <div class="impact-header">
                    <h3>{impact.impact_type.title()} Impact</h3>
                    <span class="risk-badge {risk_class}">{impact.risk_level}</span>
                </div>
                <div class="impact-description">{impact.description}</div>
                {affected_files_html}
                {recommendations_html}
            </div>
            ''')
        
        return ''.join(impact_items)
    
    def _generate_changes_html(self, changes) -> str:
        """Generate HTML for code changes"""
        if not changes:
            return '<p class="no-data">No changes detected</p>'
        
        change_items = []
        for change in changes:
            change_type_class = change.change_type
            change_items.append(f'''
            <div class="change-item">
                <div class="change-header">
                    {change.change_type.title()} - {change.file_path} (Line {change.line_number})
                </div>
                <div class="change-content">{self._escape_html(change.content)}</div>
            </div>
            ''')
        
        return ''.join(change_items)
    
    def _generate_recommendations_html(self, impacts) -> str:
        """Generate HTML for recommendations"""
        all_recommendations = []
        for impact in impacts:
            all_recommendations.extend(impact.recommendations)
        
        if not all_recommendations:
            return '<p class="no-data">No specific recommendations</p>'
        
        unique_recommendations = list(set(all_recommendations))
        rec_items = [f'<div class="recommendation-item">{rec}</div>' for rec in unique_recommendations]
        
        return ''.join(rec_items)
    
    def _get_javascript_code(self, report) -> str:
        """Get JavaScript code for interactive features"""
        risk_data = report.summary['risk_distribution']
        
        return f"""
        // Risk distribution chart
        const ctx = document.getElementById('riskChart').getContext('2d');
        new Chart(ctx, {{
            type: 'doughnut',
            data: {{
                labels: ['Low', 'Medium', 'High', 'Critical'],
                datasets: [{{
                    data: [{risk_data['low']}, {risk_data['medium']}, {risk_data['high']}, {risk_data['critical']}],
                    backgroundColor: [
                        '#27ae60',
                        '#f1c40f', 
                        '#f39c12',
                        '#e74c3c'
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

        // Dependency network
        const nodes = new vis.DataSet([
            {self._generate_network_nodes(report)}
        ]);
        
        const edges = new vis.DataSet([
            {self._generate_network_edges(report)}
        ]);

        const container = document.getElementById('network');
        const data = {{ nodes: nodes, edges: edges }};
        const options = {{
            nodes: {{
                shape: 'dot',
                size: 20,
                font: {{
                    size: 14
                }}
            }},
            edges: {{
                width: 2,
                color: {{ color: '#848484' }}
            }},
            physics: {{
                enabled: true
            }}
        }};
        
        new vis.Network(container, data, options);
        """
    
    def _generate_network_nodes(self, report) -> str:
        """Generate network nodes for dependency graph"""
        nodes = []
        node_id = 1
        
        # Add apps as nodes
        for app in report.summary['affected_apps']:
            nodes.append(f'{{id: {node_id}, label: "{app}", group: "app", color: "#3498db"}}')
            node_id += 1
        
        # Add shared components
        for impact in report.impacts:
            for component in impact.affected_files:
                if 'shared' in component.lower() or 'common' in component.lower():
                    nodes.append(f'{{id: {node_id}, label: "{Path(component).name}", group: "shared", color: "#e74c3c"}}')
                    node_id += 1
        
        return ',\n            '.join(nodes)
    
    def _generate_network_edges(self, report) -> str:
        """Generate network edges for dependency graph"""
        edges = []
        edge_id = 1
        
        # This is a simplified version - in a real implementation,
        # you would analyze actual dependencies from the code
        for impact in report.impacts:
            if len(impact.affected_files) > 1:
                for i in range(len(impact.affected_files) - 1):
                    edges.append(f'{{id: {edge_id}, from: {i+1}, to: {i+2}}}')
                    edge_id += 1
        
        return ',\n            '.join(edges) if edges else ''
    
    def _escape_html(self, text: str) -> str:
        """Escape HTML special characters"""
        return (text.replace('&', '&amp;')
                   .replace('<', '&lt;')
                   .replace('>', '&gt;')
                   .replace('"', '&quot;')
                   .replace("'", '&#39;'))
