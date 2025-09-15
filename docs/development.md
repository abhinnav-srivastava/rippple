# Development Guide

This guide explains how to extend and customize the Impact Analyzer for your specific needs.

## Architecture Overview

The Impact Analyzer consists of several key components:

```
ImpactAnalyzer/
├── src/
│   ├── core/
│   │   └── analyzer.py          # Core analysis engine
│   └── reports/
│       ├── html_reporter.py     # HTML report generator
│       ├── json_reporter.py     # JSON report generator
│       └── markdown_reporter.py # Markdown report generator
├── cli/
│   └── impact_analyzer.py       # Command-line interface
├── config/
│   └── project_config.json      # Project configuration
├── scripts/
│   ├── setup.sh                 # Linux/macOS setup
│   └── setup.ps1                # Windows setup
└── docs/                        # Documentation
```

## Core Components

### Analyzer Engine (`src/core/analyzer.py`)

The main analysis engine that:
- Parses Git diffs to extract code changes
- Analyzes Kotlin code for dependencies and APIs
- Calculates impact and risk levels
- Generates comprehensive reports

#### Key Classes

- **`CodeChange`**: Represents a single code change
- **`ImpactResult`**: Represents the impact of a change
- **`AnalysisReport`**: Complete analysis report
- **`KotlinAnalyzer`**: Analyzes Kotlin code structure
- **`ImpactAnalyzer`**: Main analysis orchestrator

### Report Generators (`src/reports/`)

Three report generators for different use cases:

- **`HTMLReporter`**: Interactive web reports with charts and graphs
- **`JSONReporter`**: Machine-readable JSON for tool integration
- **`MarkdownReporter`**: Human-readable Markdown for documentation

### CLI Interface (`cli/impact_analyzer.py`)

Command-line interface that:
- Provides easy-to-use commands
- Handles different analysis scenarios
- Manages output formats and directories
- Integrates with Git workflows

## Extending the Analyzer

### Adding New Analysis Rules

To add custom analysis rules, extend the `ImpactAnalyzer` class:

```python
class CustomImpactAnalyzer(ImpactAnalyzer):
    def _assess_risk_level(self, change: CodeChange, analysis: Dict[str, Any]) -> str:
        # Call parent method
        base_risk = super()._assess_risk_level(change, analysis)
        
        # Add custom rules
        if self._has_custom_pattern(change):
            return 'high'
        
        return base_risk
    
    def _has_custom_pattern(self, change: CodeChange) -> bool:
        # Implement custom pattern detection
        return 'custom_pattern' in change.content
```

### Adding New Report Formats

Create a new reporter by extending the base reporter pattern:

```python
class CustomReporter:
    def generate_report(self, report: AnalysisReport, output_path: str):
        """Generate custom format report"""
        content = self._build_content(report)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)
    
    def _build_content(self, report: AnalysisReport) -> str:
        # Implement custom report format
        pass
```

### Adding New Analysis Metrics

Extend the analysis to include custom metrics:

```python
class MetricsAnalyzer(KotlinAnalyzer):
    def analyze_kotlin_file(self, file_path: Path) -> Dict[str, Any]:
        analysis = super().analyze_kotlin_file(file_path)
        
        # Add custom metrics
        analysis['custom_metric'] = self._calculate_custom_metric(file_path)
        
        return analysis
    
    def _calculate_custom_metric(self, file_path: Path) -> Any:
        # Implement custom metric calculation
        pass
```

## Customizing Analysis

### Custom Risk Assessment

Modify risk assessment logic in `_assess_risk_level`:

```python
def _assess_risk_level(self, change: CodeChange, analysis: Dict[str, Any]) -> str:
    risk_score = 0
    
    # Custom risk factors
    if self._is_security_sensitive(change):
        risk_score += 5
    
    if self._affects_user_interface(change):
        risk_score += 3
    
    if self._modifies_data_models(change):
        risk_score += 2
    
    # Map score to risk level
    if risk_score >= 5:
        return 'critical'
    elif risk_score >= 3:
        return 'high'
    elif risk_score >= 2:
        return 'medium'
    else:
        return 'low'
```

### Custom Dependency Detection

Enhance dependency detection for your specific patterns:

```python
def _extract_dependencies(self, content: str) -> List[str]:
    dependencies = []
    
    # Standard dependencies
    dependencies.extend(super()._extract_dependencies(content))
    
    # Custom dependency patterns
    custom_patterns = [
        r'import\s+com\.custom\.(\w+)',
        r'@Inject\s+(\w+)',
        r'@Autowired\s+(\w+)'
    ]
    
    for pattern in custom_patterns:
        matches = re.findall(pattern, content)
        dependencies.extend(matches)
    
    return list(set(dependencies))
```

### Custom Impact Analysis

Implement domain-specific impact analysis:

```python
def _analyze_single_change(self, change: CodeChange) -> Optional[ImpactResult]:
    # Standard analysis
    base_impact = super()._analyze_single_change(change)
    
    # Add custom analysis
    custom_impact = self._analyze_custom_aspects(change)
    
    if custom_impact:
        # Merge impacts
        base_impact.affected_apps.extend(custom_impact.affected_apps)
        base_impact.recommendations.extend(custom_impact.recommendations)
    
    return base_impact

def _analyze_custom_aspects(self, change: CodeChange) -> Optional[ImpactResult]:
    # Implement custom impact analysis
    pass
```

## Configuration Extensions

### Custom Configuration Schema

Extend the configuration to support custom fields:

```python
@dataclass
class CustomAppConfig:
    name: str
    path: str
    package_prefix: str
    shared_components: List[str]
    dependencies: List[str]
    critical_apis: List[str]
    # Custom fields
    custom_field: Optional[str] = None
    risk_multiplier: float = 1.0
```

### Environment-Specific Configuration

Support different configurations for different environments:

```python
def load_config(self, config_path: str) -> Dict[str, Any]:
    base_config = self._load_base_config(config_path)
    
    # Load environment-specific overrides
    env = os.getenv('IMPACT_ANALYZER_ENV', 'development')
    env_config_path = f"{config_path}.{env}"
    
    if os.path.exists(env_config_path):
        env_config = self._load_config(env_config_path)
        base_config = self._merge_configs(base_config, env_config)
    
    return base_config
```

## Testing

### Unit Tests

Create unit tests for custom components:

```python
import unittest
from src.core.analyzer import CustomImpactAnalyzer

class TestCustomAnalyzer(unittest.TestCase):
    def setUp(self):
        self.analyzer = CustomImpactAnalyzer('.', 'config/project_config.json')
    
    def test_custom_risk_assessment(self):
        change = CodeChange(
            file_path='test.kt',
            change_type='modified',
            line_number=1,
            content='custom_pattern_here'
        )
        
        risk_level = self.analyzer._assess_risk_level(change, {})
        self.assertEqual(risk_level, 'high')
```

### Integration Tests

Test the complete analysis pipeline:

```python
def test_full_analysis(self):
    # Setup test repository
    self.setup_test_repo()
    
    # Make test changes
    self.make_test_changes()
    
    # Run analysis
    changes = self.analyzer.analyze_git_diff()
    impacts = self.analyzer.analyze_impact(changes)
    report = self.analyzer.generate_report(changes, impacts)
    
    # Verify results
    self.assertGreater(len(changes), 0)
    self.assertGreater(len(impacts), 0)
    self.assertIsNotNone(report)
```

## Performance Optimization

### Caching

Implement caching for expensive operations:

```python
from functools import lru_cache

class OptimizedAnalyzer(ImpactAnalyzer):
    @lru_cache(maxsize=128)
    def analyze_kotlin_file_cached(self, file_path: str) -> Dict[str, Any]:
        return self.kotlin_analyzer.analyze_kotlin_file(Path(file_path))
    
    def _get_file_hash(self, file_path: Path) -> str:
        """Get file hash for cache invalidation"""
        import hashlib
        with open(file_path, 'rb') as f:
            return hashlib.md5(f.read()).hexdigest()
```

### Parallel Processing

Process multiple files in parallel:

```python
from concurrent.futures import ThreadPoolExecutor
import multiprocessing

class ParallelAnalyzer(ImpactAnalyzer):
    def analyze_multiple_files(self, file_paths: List[Path]) -> Dict[Path, Dict[str, Any]]:
        with ThreadPoolExecutor(max_workers=multiprocessing.cpu_count()) as executor:
            results = {}
            for file_path in file_paths:
                future = executor.submit(self.kotlin_analyzer.analyze_kotlin_file, file_path)
                results[file_path] = future
            
            # Collect results
            return {path: future.result() for path, future in results.items()}
```

## Deployment

### Docker Support

Create a Docker image for the analyzer:

```dockerfile
FROM python:3.9-alpine

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

RUN chmod +x scripts/setup.sh
RUN ./scripts/setup.sh

CMD ["python", "cli/impact_analyzer.py", "analyze"]
```

### Package Distribution

Create a Python package for distribution:

```python
# setup.py
from setuptools import setup, find_packages

setup(
    name="impact-analyzer",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "GitPython>=3.1.0",
        "click>=8.0.0",
        # ... other dependencies
    ],
    entry_points={
        'console_scripts': [
            'impact-analyzer=cli.impact_analyzer:main',
        ],
    },
)
```

## Contributing

### Code Style

Follow Python best practices:
- Use type hints
- Follow PEP 8 style guide
- Write docstrings for all functions
- Use meaningful variable names

### Documentation

- Update documentation when adding features
- Include examples for new functionality
- Document configuration changes
- Update README if needed

### Version Control

- Use semantic versioning
- Tag releases
- Maintain changelog
- Write clear commit messages
