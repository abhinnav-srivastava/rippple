# 👨‍💻 RippleIt Developer Guide

## 🚀 Quick Start for Developers

### Setting Up Development Environment

```bash
# Clone or navigate to RippleIt
cd RippleIt

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install in development mode
pip install -e .
```

### Running Tests

```bash
# Run demo test
python test_demo.py

# Check generated reports
ls demo_reports/

# Open HTML report in browser
start demo_reports/latest_report.html  # Windows
open demo_reports/latest_report.html   # macOS/Linux
```

## 🏗️ Core Classes Quick Reference

### Main Classes

| Class | Location | Purpose | Key Methods |
|-------|----------|---------|-------------|
| `RippleItAnalyzer` | `core/ripple_analyzer.py` | Main orchestrator | `analyze()`, `_run_all_techniques()` |
| `RippleFinding` | `models/finding.py` | Finding representation | `to_dict()`, `from_dict()` |
| `AnalysisResult` | `models/analysis_result.py` | Technique results | Constructor with metrics |
| `AnalysisSummary` | `models/analysis_result.py` | Overall summary | Consolidated statistics |
| `ProjectConfig` | `models/project_config.py` | Configuration | Project settings |
| `HTMLReporter` | `reporting/html_reporter.py` | HTML reports | `generate_report()` |

### Enums

```python
# Finding severity levels
FindingSeverity.LOW        # Minor impact
FindingSeverity.MEDIUM     # Moderate impact  
FindingSeverity.HIGH       # Significant impact
FindingSeverity.CRITICAL   # Severe impact

# Finding types
FindingType.IMPACT_CHAIN     # Dependency chain
FindingType.DEPENDENCY       # Direct dependency
FindingType.NAMING_ISSUE     # Naming problems
FindingType.COMPLEXITY       # Code complexity
FindingType.SECURITY         # Security issues
FindingType.PERFORMANCE      # Performance impact
FindingType.MAINTAINABILITY  # Maintainability issues
```

## 🔧 Adding New Analysis Techniques

### Step 1: Add Method to RippleItAnalyzer

```python
def _run_my_new_technique(self, target_files: List[Path], config, start_time: float) -> AnalysisResult:
    """Run my new analysis technique."""
    findings = []
    
    for file_path in target_files:
        if file_path.suffix == '.kt':
            # Your analysis logic here
            findings.append({
                'file': str(file_path),
                'type': 'my_analysis',
                'confidence': 0.85,
                'custom_data': 'value'
            })
    
    execution_time = time.time() - start_time
    return AnalysisResult(
        technique="my_new_technique",
        issues=findings,
        confidence=config.confidence_weight,
        execution_time=execution_time,
        coverage=min(100.0, len(findings) * 2),
        metadata={"my_technique": True}
    )
```

### Step 2: Update _run_technique Method

```python
def _run_technique(self, technique_name: str, target_files: List[Path], config) -> AnalysisResult:
    # ... existing techniques ...
    elif technique_name == "my_new_technique":
        return self._run_my_new_technique(target_files, config, start_time)
    # ... rest of method
```

### Step 3: Add Configuration

Update `config/rippleit.yml`:

```yaml
analysis:
  techniques:
    my_new_technique:
      enabled: true
      confidence_weight: 0.85
      custom_params:
        my_setting: "value"
```

## 📊 Adding New Report Formats

### Step 1: Create Reporter Class

```python
# rippleit/reporting/json_reporter.py
from pathlib import Path
import json
from ..models.finding import RippleFinding
from ..models.analysis_result import AnalysisSummary

class JSONReporter:
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
    
    def generate_report(self, findings: List[RippleFinding], summary: AnalysisSummary) -> Path:
        """Generate JSON report."""
        report_data = {
            "summary": {
                "total_findings": summary.total_findings,
                "high_confidence": summary.high_confidence,
                "execution_time": summary.execution_time
            },
            "findings": [finding.to_dict() for finding in findings]
        }
        
        report_file = self.output_dir / "rippleit_report.json"
        with open(report_file, 'w') as f:
            json.dump(report_data, f, indent=2, default=str)
        
        return report_file
```

### Step 2: Update CLI

In `rippleit/cli/main.py`, add to `generate_reports()`:

```python
elif format_type == "json":
    from ..reporting.json_reporter import JSONReporter
    reporter = JSONReporter(output_path)
    report_file = reporter.generate_report(analyzer.ripple_findings, summary)
    print(f"📊 JSON report generated: {report_file}")
```

## 🧪 Testing Your Changes

### Unit Testing

```python
# tests/test_my_technique.py
import pytest
from pathlib import Path
from rippleit.core.ripple_analyzer import RippleItAnalyzer
from rippleit.models.project_config import ProjectConfig

def test_my_new_technique():
    config = ProjectConfig(project_root=Path("demo_project"))
    analyzer = RippleItAnalyzer(config)
    
    # Test your technique
    result = analyzer._run_my_new_technique([Path("test.kt")], config.analysis_config.techniques["my_new_technique"], 0)
    
    assert result.technique == "my_new_technique"
    assert len(result.issues) > 0
    assert result.confidence > 0
```

### Integration Testing

```python
# tests/test_integration.py
def test_full_analysis_with_my_technique():
    config = ProjectConfig(project_root=Path("demo_project"))
    analyzer = RippleItAnalyzer(config)
    
    summary = analyzer.analyze(uncommitted=True)
    
    # Verify your technique contributed findings
    my_technique_findings = [f for f in analyzer.ripple_findings if f.technique == "my_new_technique"]
    assert len(my_technique_findings) > 0
```

## 🔍 Debugging Tips

### Enable Verbose Logging

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Or in your technique
print(f"Debug: Analyzing {file_path} with {technique_name}")
```

### Check Analysis Results

```python
# After running analysis
for technique_name, result in analyzer.results.items():
    print(f"{technique_name}: {len(result.issues)} findings, {result.execution_time:.2f}s")
```

### Validate Findings

```python
# Check finding structure
for finding in analyzer.ripple_findings:
    print(f"Finding: {finding.title}")
    print(f"  File: {finding.file_path}")
    print(f"  Confidence: {finding.confidence_score}")
    print(f"  Context: {finding.context}")
```

## 📝 Code Style Guidelines

### Python Style
- Follow PEP 8
- Use type hints
- Document all public methods
- Use descriptive variable names

### Class Structure
```python
class MyNewAnalyzer:
    """Brief description of the analyzer.
    
    Longer description explaining the purpose,
    usage, and key features.
    """
    
    def __init__(self, config: ProjectConfig):
        """Initialize the analyzer.
        
        Args:
            config: Project configuration
        """
        self.config = config
    
    def analyze(self, files: List[Path]) -> List[Dict[str, Any]]:
        """Analyze files and return findings.
        
        Args:
            files: List of files to analyze
            
        Returns:
            List of findings as dictionaries
            
        Raises:
            ValueError: If files list is empty
        """
        if not files:
            raise ValueError("Files list cannot be empty")
        
        # Implementation here
        return findings
```

### Error Handling
```python
def safe_analysis(self, file_path: Path) -> List[Dict[str, Any]]:
    """Safely analyze a file with error handling."""
    try:
        content = file_path.read_text(encoding='utf-8')
        return self._analyze_content(content)
    except UnicodeDecodeError:
        print(f"Warning: Could not decode {file_path}")
        return []
    except Exception as e:
        print(f"Warning: Analysis failed for {file_path}: {e}")
        return []
```

## 🚀 Performance Optimization

### Parallel Processing
```python
from concurrent.futures import ThreadPoolExecutor

def parallel_file_analysis(self, files: List[Path]) -> List[Dict[str, Any]]:
    """Analyze files in parallel."""
    with ThreadPoolExecutor(max_workers=4) as executor:
        futures = [executor.submit(self.analyze_file, f) for f in files]
        results = []
        for future in as_completed(futures):
            results.extend(future.result())
    return results
```

### Memory Optimization
```python
def analyze_large_file(self, file_path: Path) -> List[Dict[str, Any]]:
    """Analyze large files efficiently."""
    findings = []
    
    # Process file in chunks for large files
    with open(file_path, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            if self._should_analyze_line(line):
                finding = self._analyze_line(line, line_num)
                if finding:
                    findings.append(finding)
    
    return findings
```

## 📚 Common Patterns

### File Discovery Pattern
```python
def find_kotlin_files(self, project_root: Path) -> List[Path]:
    """Find all Kotlin files in project."""
    kotlin_files = []
    for pattern in ["**/*.kt", "**/*.kts"]:
        kotlin_files.extend(project_root.glob(pattern))
    return [f for f in kotlin_files if f.is_file()]
```

### Pattern Matching Pattern
```python
def find_patterns(self, content: str, patterns: Dict[str, str]) -> List[Dict[str, Any]]:
    """Find patterns in content."""
    findings = []
    for pattern_name, regex in patterns.items():
        for match in re.finditer(regex, content):
            findings.append({
                'type': pattern_name,
                'match': match.group(),
                'start': match.start(),
                'end': match.end()
            })
    return findings
```

### Configuration Pattern
```python
def get_technique_config(self, technique_name: str) -> TechniqueConfig:
    """Get configuration for a technique."""
    return self.config.analysis_config.techniques.get(
        technique_name, 
        TechniqueConfig(enabled=False, confidence_weight=0.5)
    )
```

## 🔧 Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| Import errors | Check `__init__.py` files exist |
| Module not found | Run `pip install -e .` |
| Permission errors | Check file permissions |
| Memory issues | Process files in chunks |
| Slow performance | Enable parallel processing |

### Debug Commands
```bash
# Check Python path
python -c "import sys; print(sys.path)"

# Test imports
python -c "from rippleit.core.ripple_analyzer import RippleItAnalyzer"

# Run with debug
python -c "import logging; logging.basicConfig(level=logging.DEBUG); exec(open('test_demo.py').read())"
```

---

This guide should help you extend and customize RippleIt for your specific needs. For more advanced topics, refer to the main README.md and PROJECT_STRUCTURE.md files.
