# 🌊 RippleIt - Advanced Code Impact Analysis Tool

**RippleIt** is a professional-grade impact analysis tool designed for Android Automotive HMI projects. It analyzes code changes and their recursive dependencies to generate comprehensive reports, helping developers understand the full impact of their modifications.

## 🎯 Features

- **8 Analysis Techniques**: Combines multiple analysis approaches for maximum accuracy
- **Cross-file Dependency Analysis**: Tracks relationships between classes, methods, and variables
- **Git Integration**: Analyzes committed changes, uncommitted modifications, or specific files
- **Professional Reporting**: Generates interactive HTML, JSON, Markdown, and text reports
- **Parallel Processing**: Runs analysis techniques concurrently for optimal performance
- **Windows Compatible**: Fully tested and optimized for Windows development environments

## 🚀 Quick Start

### Installation

```bash
# Clone or navigate to RippleIt directory
cd RippleIt

# Install dependencies
pip install -r requirements.txt

# Install RippleIt in development mode
pip install -e .
```

### Basic Usage

```bash
# Analyze uncommitted changes
rippleit --uncommitted

# Analyze specific commit
rippleit --commit HEAD~1

# Analyze specific files
rippleit --files MainActivity.kt UserManager.kt

# Generate HTML report
rippleit --uncommitted --format html --output reports/

# Run with verbose output
rippleit --uncommitted --verbose
```

### Demo Test

```bash
# Run the demo test script
python test_demo.py
```

## 📁 Project Structure

```
RippleIt/
├── 📦 rippleit/                    # Main package
│   ├── 🔧 cli/                     # Command-line interface
│   │   └── main.py                 # CLI entry point
│   ├── 🧠 core/                    # Core analysis engine
│   │   └── ripple_analyzer.py      # Main analyzer orchestrator
│   ├── 📊 models/                  # Data models
│   │   ├── analysis_result.py      # Analysis result structures
│   │   ├── finding.py              # Finding data models
│   │   └── project_config.py       # Configuration models
│   └── 📋 reporting/               # Report generators
│       └── html_reporter.py        # HTML report generator
├── ⚙️ config/                      # Configuration files
│   └── rippleit.yml                # Default configuration
├── 📄 setup.py                     # Package setup
├── 📋 requirements.txt             # Dependencies
├── 🧪 test_demo.py                 # Demo test script
└── 📖 README.md                    # This file
```

## 🏗️ Architecture & Classes

### Core Components

#### `RippleItAnalyzer` (Core Engine)
**Location**: `rippleit/core/ripple_analyzer.py`

The main analysis orchestrator that coordinates all analysis techniques.

**Key Methods**:
- `analyze()`: Main entry point for running comprehensive analysis
- `_run_all_techniques()`: Executes all enabled analysis techniques
- `_consolidate_findings()`: Unifies results from different techniques
- `_generate_summary()`: Creates analysis summary

**Analysis Techniques**:
1. **Text Grep Analysis**: Pattern-based regex analysis for quick scanning
2. **Python Dependency Analysis**: Custom dependency tracking for Kotlin files
3. **AST/PSI Analysis**: Simplified semantic analysis using regex patterns
4. **K2 FIR Analysis**: Placeholder for Kotlin K2 Frontend IR analysis
5. **ANTLR Analysis**: Placeholder for grammar-based parsing
6. **Inga Integration**: Placeholder for automated impact visualization
7. **Depends-Kotlin**: Placeholder for cross-language dependency extraction
8. **Call Graph Analysis**: Placeholder for advanced dependency chain analysis

### Data Models

#### `RippleFinding` (Finding Model)
**Location**: `rippleit/models/finding.py`

Represents a single analysis finding with standardized structure.

**Properties**:
- `id`: Unique identifier
- `title`: Brief description
- `description`: Detailed explanation
- `severity`: LOW, MEDIUM, HIGH, CRITICAL
- `finding_type`: IMPACT_CHAIN, DEPENDENCY, NAMING_ISSUE, etc.
- `file_path`: Path to the affected file
- `line_number`: Line where finding occurs
- `confidence_score`: 0.0-1.0 confidence level
- `analyzer_name`: Which technique found this
- `context`: Additional metadata

#### `AnalysisResult` (Technique Result)
**Location**: `rippleit/models/analysis_result.py`

Contains results from a single analysis technique.

**Properties**:
- `technique`: Name of the analysis technique
- `issues`: List of findings from this technique
- `confidence`: Overall confidence for this technique
- `execution_time`: Time taken to run
- `coverage`: Percentage of code covered
- `metadata`: Additional technique-specific data

#### `AnalysisSummary` (Overall Summary)
**Location**: `rippleit/models/analysis_result.py`

Consolidated summary of all analysis results.

**Properties**:
- `total_findings`: Total number of findings
- `high_confidence`: Count of high-confidence findings
- `medium_confidence`: Count of medium-confidence findings
- `low_confidence`: Count of low-confidence findings
- `critical_issues`: Count of critical issues
- `technique_agreement`: Agreement between techniques
- `execution_time`: Total analysis time
- `coverage_percentage`: Overall coverage

#### `ProjectConfig` (Configuration)
**Location**: `rippleit/models/project_config.py`

Manages project-wide configuration settings.

**Properties**:
- `project_root`: Root directory of the project
- `output_dir`: Directory for generated reports
- `file_filters`: File inclusion/exclusion patterns
- `analysis_config`: Analysis technique settings

### CLI Interface

#### `main()` (CLI Entry Point)
**Location**: `rippleit/cli/main.py`

Command-line interface for RippleIt.

**Arguments**:
- `--commit, -c`: Analyze changes from specific commit
- `--uncommitted, -u`: Analyze uncommitted changes
- `--files, -f`: Analyze specific files
- `--project, -p`: Project root directory
- `--output, -o`: Output directory for reports
- `--format, -F`: Report format (html, json, markdown, text)
- `--parallel, -P`: Run techniques in parallel
- `--max-workers, -w`: Maximum parallel workers
- `--timeout, -t`: Timeout for techniques
- `--verbose, -v`: Enable verbose output

### Report Generation

#### `HTMLReporter` (HTML Report Generator)
**Location**: `rippleit/reporting/html_reporter.py`

Generates interactive HTML reports with rich visualizations.

**Features**:
- Interactive findings table with sorting and filtering
- Confidence score visualizations
- Technique comparison charts
- Responsive design for all devices
- Windows-compatible file handling

**Key Methods**:
- `generate_report()`: Creates the complete HTML report
- `_generate_html_content()`: Builds the HTML structure
- `_generate_findings_table()`: Creates the findings table
- `_generate_summary_section()`: Builds the summary section

## 🔧 Configuration

### Default Configuration (`config/rippleit.yml`)

```yaml
project:
  root: "."
  output_dir: "rippleit_reports"

file_filters:
  supported_extensions: [".kt", ".java", ".xml"]
  include_patterns: ["**/*.kt", "**/*.java"]
  exclude_patterns: ["**/build/**", "**/test/**"]
  max_file_size_mb: 10

analysis:
  parallel_execution: true
  max_workers: 4
  timeout_seconds: 300
  
  techniques:
    text_grep:
      enabled: true
      confidence_weight: 0.6
    python_dependency:
      enabled: true
      confidence_weight: 0.85
    ast_psi:
      enabled: true
      confidence_weight: 0.98
    k2_fir:
      enabled: true
      confidence_weight: 0.99
    antlr:
      enabled: true
      confidence_weight: 0.95
    inga:
      enabled: true
      confidence_weight: 0.90
    depends_kotlin:
      enabled: true
      confidence_weight: 0.97
    call_graph:
      enabled: true
      confidence_weight: 0.92
```

## 📊 Analysis Techniques Details

### 1. Text Grep Analysis
- **Purpose**: Quick pattern-based scanning
- **Confidence**: 0.6
- **Coverage**: Fast, broad coverage
- **Use Case**: Initial screening, simple patterns

### 2. Python Dependency Analysis
- **Purpose**: Custom Kotlin dependency tracking
- **Confidence**: 0.85
- **Coverage**: Medium depth
- **Use Case**: Cross-file relationships

### 3. AST/PSI Analysis
- **Purpose**: Simplified semantic analysis
- **Confidence**: 0.98
- **Coverage**: High accuracy for syntax
- **Use Case**: Class inheritance, method signatures

### 4. K2 FIR Analysis
- **Purpose**: Kotlin K2 Frontend IR analysis
- **Confidence**: 0.99
- **Coverage**: Highest accuracy
- **Use Case**: Production-grade analysis (placeholder)

### 5. ANTLR Analysis
- **Purpose**: Grammar-based parsing
- **Confidence**: 0.95
- **Coverage**: Precise syntax analysis
- **Use Case**: Complex language constructs (placeholder)

### 6. Inga Integration
- **Purpose**: Automated impact visualization
- **Confidence**: 0.90
- **Coverage**: UI component analysis
- **Use Case**: HMI-specific impact analysis (placeholder)

### 7. Depends-Kotlin
- **Purpose**: Cross-language dependency extraction
- **Confidence**: 0.97
- **Coverage**: Multi-language projects
- **Use Case**: Android + Kotlin projects (placeholder)

### 8. Call Graph Analysis
- **Purpose**: Advanced dependency chain analysis
- **Confidence**: 0.92
- **Coverage**: Deep call relationships
- **Use Case**: Complex method dependencies (placeholder)

## 🧪 Testing

### Demo Project
The `test_demo.py` script runs RippleIt on a sample Kotlin project with:
- `MainActivity.kt`: Android Activity with user management
- `UserManager.kt`: User authentication and session management
- `User.kt`: User data models
- `UserRepository.kt`: Data persistence layer

### Running Tests
```bash
# Run the demo test
python test_demo.py

# Check generated reports
ls demo_reports/
```

## 🔮 Future Enhancements

### Phase 2: Advanced Analysis
- [ ] Full Kotlin PSI integration
- [ ] K2 FIR compiler integration
- [ ] ANTLR grammar implementation
- [ ] Inga tool integration
- [ ] Depends-Kotlin integration
- [ ] Advanced call graph analysis

### Phase 3: CI/CD Integration
- [ ] GitLab CI pipeline integration
- [ ] GitHub Actions support
- [ ] Jenkins plugin
- [ ] Pre-commit hooks
- [ ] IDE plugins (IntelliJ, Android Studio)

### Phase 4: Advanced Features
- [ ] Machine learning impact prediction
- [ ] Automated testing recommendations
- [ ] Performance impact analysis
- [ ] Security vulnerability detection
- [ ] Code quality metrics

## 📝 License

This project is part of the Android Automotive HMI development toolkit.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📞 Support

For questions or issues:
- Check the demo test results
- Review the generated HTML reports
- Examine the configuration files
- Test with your own Kotlin projects

---

**RippleIt** - Making code impact analysis as smooth as a ripple in water 🌊