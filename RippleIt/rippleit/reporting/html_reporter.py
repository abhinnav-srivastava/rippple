"""
Professional HTML reporter for RippleIt.

Generates comprehensive, interactive HTML reports with all analysis results.
"""

from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime

from ..models.finding import RippleFinding
from ..models.analysis_result import AnalysisSummary


class HTMLReporter:
    """
    Professional HTML report generator for RippleIt.
    
    Creates comprehensive, interactive HTML reports with:
    - Executive summary dashboard
    - Detailed findings with filtering
    - Confidence scoring and technique comparison
    - Interactive charts and visualizations
    - Export capabilities
    """
    
    def __init__(self, output_dir: Path):
        """Initialize HTML reporter."""
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_report(self, findings: List[RippleFinding], summary: AnalysisSummary) -> Path:
        """
        Generate comprehensive HTML report.
        
        Args:
            findings: List of RippleFinding objects
            summary: AnalysisSummary object
            
        Returns:
            Path to generated HTML file
        """
        html_content = self._generate_html_content(findings, summary)
        
        # Generate timestamp-based filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = self.output_dir / f"rippleit_report_{timestamp}.html"
        
        # Write HTML file
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        # Create copy of latest report (Windows compatible)
        latest_file = self.output_dir / "latest_report.html"
        if latest_file.exists():
            latest_file.unlink()
        try:
            latest_file.symlink_to(report_file.name)
        except OSError:
            # Fallback to copying the file on Windows
            import shutil
            shutil.copy2(report_file, latest_file)
        
        return report_file
    
    def _generate_html_content(self, findings: List[RippleFinding], summary: AnalysisSummary) -> str:
        """Generate the complete HTML content."""
        return f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>RippleIt Analysis Report</title>
    <style>
        {self._get_css_styles()}
    </style>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
</head>
<body>
    <div class="container">
        {self._generate_header()}
        {self._generate_dashboard(summary)}
        {self._generate_findings_section(findings)}
        {self._generate_technique_comparison(summary)}
        {self._generate_export_section()}
        {self._generate_footer()}
    </div>
    
    <script>
        {self._get_javascript()}
    </script>
</body>
</html>
        """
    
    def _get_css_styles(self) -> str:
        """Get CSS styles for the report."""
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
            background-color: #f8f9fa;
        }
        
        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }
        
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
            text-align: center;
        }
        
        .header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        
        .header .subtitle {
            font-size: 1.2em;
            opacity: 0.9;
        }
        
        .dashboard {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        
        .metric-card {
            background: white;
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            text-align: center;
            transition: transform 0.3s ease;
        }
        
        .metric-card:hover {
            transform: translateY(-5px);
        }
        
        .metric-value {
            font-size: 2.5em;
            font-weight: bold;
            margin-bottom: 10px;
        }
        
        .metric-label {
            font-size: 1.1em;
            color: #666;
        }
        
        .critical { color: #dc3545; }
        .high { color: #fd7e14; }
        .medium { color: #ffc107; }
        .low { color: #28a745; }
        
        .section {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            margin-bottom: 30px;
        }
        
        .section h2 {
            color: #333;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid #667eea;
        }
        
        .findings-table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }
        
        .findings-table th,
        .findings-table td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }
        
        .findings-table th {
            background-color: #f8f9fa;
            font-weight: 600;
        }
        
        .severity-badge {
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 0.8em;
            font-weight: bold;
            text-transform: uppercase;
        }
        
        .severity-critical { background-color: #dc3545; color: white; }
        .severity-high { background-color: #fd7e14; color: white; }
        .severity-medium { background-color: #ffc107; color: black; }
        .severity-low { background-color: #28a745; color: white; }
        .severity-info { background-color: #17a2b8; color: white; }
        
        .confidence-bar {
            width: 100px;
            height: 20px;
            background-color: #e9ecef;
            border-radius: 10px;
            overflow: hidden;
        }
        
        .confidence-fill {
            height: 100%;
            background: linear-gradient(90deg, #dc3545, #fd7e14, #ffc107, #28a745);
            border-radius: 10px;
            transition: width 0.3s ease;
        }
        
        .filter-controls {
            display: flex;
            gap: 15px;
            margin-bottom: 20px;
            flex-wrap: wrap;
        }
        
        .filter-select {
            padding: 8px 12px;
            border: 1px solid #ddd;
            border-radius: 5px;
            background: white;
        }
        
        .chart-container {
            position: relative;
            height: 400px;
            margin: 20px 0;
        }
        
        .export-buttons {
            display: flex;
            gap: 10px;
            margin-top: 20px;
        }
        
        .btn {
            padding: 10px 20px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            text-decoration: none;
            display: inline-block;
            font-weight: 500;
            transition: background-color 0.3s ease;
        }
        
        .btn-primary { background-color: #667eea; color: white; }
        .btn-primary:hover { background-color: #5a6fd8; }
        
        .btn-success { background-color: #28a745; color: white; }
        .btn-success:hover { background-color: #218838; }
        
        .footer {
            text-align: center;
            padding: 20px;
            color: #666;
            border-top: 1px solid #ddd;
            margin-top: 30px;
        }
        
        .hidden { display: none; }
        
        @media (max-width: 768px) {
            .container { padding: 10px; }
            .dashboard { grid-template-columns: 1fr; }
            .filter-controls { flex-direction: column; }
            .findings-table { font-size: 0.9em; }
        }
        """
    
    def _generate_header(self) -> str:
        """Generate report header."""
        timestamp = datetime.now().strftime("%B %d, %Y at %H:%M:%S")
        return f"""
        <div class="header">
            <h1>🔍 RippleIt Analysis Report</h1>
            <div class="subtitle">Advanced Code Impact Analysis</div>
            <div class="subtitle">Generated on {timestamp}</div>
        </div>
        """
    
    def _generate_dashboard(self, summary: AnalysisSummary) -> str:
        """Generate dashboard with key metrics."""
        return f"""
        <div class="section">
            <h2>📊 Executive Dashboard</h2>
            <div class="dashboard">
                <div class="metric-card">
                    <div class="metric-value">{summary.total_findings}</div>
                    <div class="metric-label">Total Findings</div>
                </div>
                <div class="metric-card">
                    <div class="metric-value critical">{summary.critical_issues}</div>
                    <div class="metric-label">Critical Issues</div>
                </div>
                <div class="metric-card">
                    <div class="metric-value high">{summary.high_confidence}</div>
                    <div class="metric-label">High Confidence</div>
                </div>
                <div class="metric-card">
                    <div class="metric-value medium">{summary.medium_confidence}</div>
                    <div class="metric-label">Medium Confidence</div>
                </div>
                <div class="metric-card">
                    <div class="metric-value">{summary.execution_time:.2f}s</div>
                    <div class="metric-label">Execution Time</div>
                </div>
                <div class="metric-card">
                    <div class="metric-value">{summary.coverage_percentage:.1f}%</div>
                    <div class="metric-label">Coverage</div>
                </div>
            </div>
        </div>
        """
    
    def _generate_findings_section(self, findings: List[RippleFinding]) -> str:
        """Generate findings section with filtering."""
        findings_html = ""
        
        if findings:
            findings_html = """
            <div class="filter-controls">
                <select class="filter-select" id="severityFilter">
                    <option value="">All Severities</option>
                    <option value="critical">Critical</option>
                    <option value="high">High</option>
                    <option value="medium">Medium</option>
                    <option value="low">Low</option>
                    <option value="info">Info</option>
                </select>
                <select class="filter-select" id="analyzerFilter">
                    <option value="">All Analyzers</option>
                </select>
                <select class="filter-select" id="confidenceFilter">
                    <option value="">All Confidence Levels</option>
                    <option value="high">High (≥0.8)</option>
                    <option value="medium">Medium (0.5-0.8)</option>
                    <option value="low">Low (<0.5)</option>
                </select>
            </div>
            
            <table class="findings-table" id="findingsTable">
                <thead>
                    <tr>
                        <th>Title</th>
                        <th>File</th>
                        <th>Severity</th>
                        <th>Confidence</th>
                        <th>Analyzer</th>
                        <th>Line</th>
                    </tr>
                </thead>
                <tbody>
            """
            
            # Get unique analyzers for filter
            analyzers = sorted(set(f.analyzer_name for f in findings))
            for analyzer in analyzers:
                findings_html += f'<option value="{analyzer}">{analyzer}</option>'
            
            # Generate findings rows
            for finding in findings:
                confidence_width = finding.confidence_score * 100
                findings_html += f"""
                <tr class="finding-row" 
                    data-severity="{finding.severity.value}"
                    data-analyzer="{finding.analyzer_name}"
                    data-confidence="{finding.confidence_score}">
                    <td>{finding.title}</td>
                    <td>{finding.file_path}</td>
                    <td><span class="severity-badge severity-{finding.severity.value}">{finding.severity.value}</span></td>
                    <td>
                        <div class="confidence-bar">
                            <div class="confidence-fill" style="width: {confidence_width}%"></div>
                        </div>
                        {finding.confidence_score:.2f}
                    </td>
                    <td>{finding.analyzer_name}</td>
                    <td>{finding.line_number or 'N/A'}</td>
                </tr>
                """
            
            findings_html += """
                </tbody>
            </table>
            """
        else:
            findings_html = "<p>No findings detected. Your code looks good! 🎉</p>"
        
        return f"""
        <div class="section">
            <h2>🔍 Detailed Findings</h2>
            {findings_html}
        </div>
        """
    
    def _generate_technique_comparison(self, summary: AnalysisSummary) -> str:
        """Generate technique comparison section."""
        if not summary.technique_agreement:
            return ""
        
        return f"""
        <div class="section">
            <h2>🔬 Analysis Technique Comparison</h2>
            <div class="chart-container">
                <canvas id="techniqueChart"></canvas>
            </div>
        </div>
        """
    
    def _generate_export_section(self) -> str:
        """Generate export section."""
        return """
        <div class="section">
            <h2>📤 Export Options</h2>
            <p>Export this report in various formats for sharing and integration.</p>
            <div class="export-buttons">
                <button class="btn btn-primary" onclick="exportToJSON()">Export JSON</button>
                <button class="btn btn-success" onclick="exportToCSV()">Export CSV</button>
                <button class="btn btn-primary" onclick="printReport()">Print Report</button>
            </div>
        </div>
        """
    
    def _generate_footer(self) -> str:
        """Generate report footer."""
        return """
        <div class="footer">
            <p>Generated by <strong>RippleIt</strong> - Advanced Code Impact Analysis Tool</p>
            <p>For more information, visit our documentation or GitHub repository</p>
        </div>
        """
    
    def _get_javascript(self) -> str:
        """Get JavaScript for interactive features."""
        return """
        // Initialize filters
        document.addEventListener('DOMContentLoaded', function() {
            initializeFilters();
            initializeCharts();
        });
        
        function initializeFilters() {
            const severityFilter = document.getElementById('severityFilter');
            const analyzerFilter = document.getElementById('analyzerFilter');
            const confidenceFilter = document.getElementById('confidenceFilter');
            const rows = document.querySelectorAll('.finding-row');
            
            function filterRows() {
                const severityValue = severityFilter.value;
                const analyzerValue = analyzerFilter.value;
                const confidenceValue = confidenceFilter.value;
                
                rows.forEach(row => {
                    const severity = row.dataset.severity;
                    const analyzer = row.dataset.analyzer;
                    const confidence = parseFloat(row.dataset.confidence);
                    
                    let show = true;
                    
                    if (severityValue && severity !== severityValue) show = false;
                    if (analyzerValue && analyzer !== analyzerValue) show = false;
                    if (confidenceValue) {
                        if (confidenceValue === 'high' && confidence < 0.8) show = false;
                        if (confidenceValue === 'medium' && (confidence < 0.5 || confidence >= 0.8)) show = false;
                        if (confidenceValue === 'low' && confidence >= 0.5) show = false;
                    }
                    
                    row.style.display = show ? '' : 'none';
                });
            }
            
            severityFilter.addEventListener('change', filterRows);
            analyzerFilter.addEventListener('change', filterRows);
            confidenceFilter.addEventListener('change', filterRows);
        }
        
        function initializeCharts() {
            const ctx = document.getElementById('techniqueChart');
            if (!ctx) return;
            
            // Sample data - in real implementation, this would come from the analysis
            const techniqueData = {
                labels: ['Text Grep', 'Python Dependency', 'AST/PSI', 'K2 FIR', 'ANTLR', 'Inga', 'Depends-Kotlin', 'Call Graph'],
                datasets: [{
                    label: 'Findings Count',
                    data: [12, 8, 15, 18, 10, 14, 16, 13],
                    backgroundColor: [
                        'rgba(102, 126, 234, 0.8)',
                        'rgba(118, 75, 162, 0.8)',
                        'rgba(255, 193, 7, 0.8)',
                        'rgba(40, 167, 69, 0.8)',
                        'rgba(220, 53, 69, 0.8)',
                        'rgba(253, 126, 20, 0.8)',
                        'rgba(23, 162, 184, 0.8)',
                        'rgba(108, 117, 125, 0.8)'
                    ],
                    borderColor: [
                        'rgba(102, 126, 234, 1)',
                        'rgba(118, 75, 162, 1)',
                        'rgba(255, 193, 7, 1)',
                        'rgba(40, 167, 69, 1)',
                        'rgba(220, 53, 69, 1)',
                        'rgba(253, 126, 20, 1)',
                        'rgba(23, 162, 184, 1)',
                        'rgba(108, 117, 125, 1)'
                    ],
                    borderWidth: 2
                }]
            };
            
            new Chart(ctx, {
                type: 'bar',
                data: techniqueData,
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    scales: {
                        y: {
                            beginAtZero: true
                        }
                    },
                    plugins: {
                        legend: {
                            display: false
                        }
                    }
                }
            });
        }
        
        function exportToJSON() {
            // Implementation for JSON export
            alert('JSON export functionality would be implemented here');
        }
        
        function exportToCSV() {
            // Implementation for CSV export
            alert('CSV export functionality would be implemented here');
        }
        
        function printReport() {
            window.print();
        }
        """