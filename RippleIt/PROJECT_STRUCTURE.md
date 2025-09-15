# 🏗️ RippleIt Project Structure & Class Documentation

## 📁 Directory Structure

```
RippleIt/
├── 📦 rippleit/                           # Main Python package
│   ├── __init__.py                        # Package initialization
│   ├── 🔧 cli/                           # Command-line interface
│   │   ├── __init__.py                   # CLI package init
│   │   └── main.py                       # CLI entry point & argument parsing
│   ├── 🧠 core/                          # Core analysis engine
│   │   ├── __init__.py                   # Core package init
│   │   └── ripple_analyzer.py            # Main analyzer orchestrator
│   ├── 📊 models/                        # Data models & structures
│   │   ├── __init__.py                   # Models package init
│   │   ├── analysis_result.py            # AnalysisResult & AnalysisSummary
│   │   ├── finding.py                    # RippleFinding & enums
│   │   └── project_config.py             # ProjectConfig & TechniqueConfig
│   └── 📋 reporting/                     # Report generation
│       ├── __init__.py                   # Reporting package init
│       └── html_reporter.py              # HTML report generator
├── ⚙️ config/                            # Configuration files
│   └── rippleit.yml                      # Default configuration
├── 📄 setup.py                           # Python package setup
├── 📋 requirements.txt                   # Python dependencies
├── 🧪 test_demo.py                       # Demo test script
├── 📖 README.md                          # Main documentation
└── 📋 PROJECT_STRUCTURE.md               # This file
```

## 🏛️ Architecture Overview

RippleIt follows a modular, layered architecture:

```
┌─────────────────────────────────────────────────────────────┐
│                    CLI Layer                                │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │              rippleit.cli.main                          │ │
│  │  • Argument parsing                                     │ │
│  │  • Configuration creation                               │ │
│  │  • Report generation orchestration                     │ │
│  └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                   Core Analysis Layer                       │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │            rippleit.core.ripple_analyzer                │ │
│  │  • Analysis orchestration                               │ │
│  │  • Technique coordination                               │ │
│  │  • Result consolidation                                 │ │
│  └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                   Analysis Techniques                       │
│  ┌─────────────┬─────────────┬─────────────┬─────────────┐   │
│  │ Text Grep   │ Python Dep  │ AST/PSI     │ K2 FIR      │   │
│  │ Analysis    │ Analysis    │ Analysis    │ Analysis    │   │
│  └─────────────┴─────────────┴─────────────┴─────────────┘   │
│  ┌─────────────┬─────────────┬─────────────┬─────────────┐   │
│  │ ANTLR       │ Inga        │ Depends-K   │ Call Graph  │   │
│  │ Analysis    │ Analysis    │ Analysis    │ Analysis    │   │
│  └─────────────┴─────────────┴─────────────┴─────────────┘   │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    Models Layer                             │
│  ┌─────────────┬─────────────┬─────────────┬─────────────┐   │
│  │ RippleFinding│AnalysisResult│AnalysisSummary│ProjectConfig│ │
│  └─────────────┴─────────────┴─────────────┴─────────────┘   │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                   Reporting Layer                           │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │              rippleit.reporting.html_reporter           │ │
│  │  • HTML report generation                               │ │
│  │  • Interactive visualizations                           │ │
│  │  • Cross-platform compatibility                         │ │
│  └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

## 🧩 Detailed Class Documentation

### Core Analysis Engine

#### `RippleItAnalyzer`
**File**: `rippleit/core/ripple_analyzer.py`  
**Purpose**: Main orchestrator for all analysis techniques

**Class Structure**:
```python
class RippleItAnalyzer:
    def __init__(self, config: ProjectConfig)
    def analyze(commit_hash, uncommitted, files) -> AnalysisSummary
    def _get_target_files() -> List[Path]
    def _run_all_techniques(target_files)
    def _consolidate_findings()
    def _generate_summary() -> AnalysisSummary
```

**Key Methods**:

| Method | Purpose | Parameters | Returns |
|--------|---------|------------|---------|
| `analyze()` | Main entry point | commit_hash, uncommitted, files | AnalysisSummary |
| `_get_target_files()` | File discovery | commit_hash, uncommitted, files | List[Path] |
| `_run_all_techniques()` | Technique orchestration | target_files | None |
| `_consolidate_findings()` | Result unification | None | None |
| `_generate_summary()` | Summary creation | start_time | AnalysisSummary |

**Analysis Technique Methods**:

| Method | Technique | Confidence | Coverage | Purpose |
|--------|-----------|------------|----------|---------|
| `_run_text_grep_analysis()` | Text Grep | 0.6 | Fast, broad | Pattern matching |
| `_run_python_dependency_analysis()` | Python Dep | 0.85 | Medium | Custom Kotlin analysis |
| `_run_ast_psi_analysis()` | AST/PSI | 0.98 | High | Semantic analysis |
| `_run_k2_fir_analysis()` | K2 FIR | 0.99 | Highest | Compiler IR (placeholder) |
| `_run_antlr_analysis()` | ANTLR | 0.95 | Precise | Grammar parsing (placeholder) |
| `_run_inga_analysis()` | Inga | 0.90 | UI-focused | Impact visualization (placeholder) |
| `_run_depends_kotlin_analysis()` | Depends-K | 0.97 | Cross-lang | Multi-language (placeholder) |
| `_run_call_graph_analysis()` | Call Graph | 0.92 | Deep | Method dependencies (placeholder) |

### Data Models

#### `RippleFinding`
**File**: `rippleit/models/finding.py`  
**Purpose**: Unified finding representation

**Class Structure**:
```python
@dataclass
class RippleFinding:
    id: str
    title: str
    description: str
    severity: FindingSeverity
    finding_type: FindingType
    file_path: Path
    line_number: Optional[int]
    confidence_score: float
    analyzer_name: str
    technique: str
    context: Optional[Dict[str, Any]]
```

**Properties**:

| Property | Type | Purpose | Example |
|----------|------|---------|---------|
| `id` | str | Unique identifier | "text_grep_12345" |
| `title` | str | Brief description | "Class Definition Found" |
| `description` | str | Detailed explanation | "Found class MainActivity" |
| `severity` | FindingSeverity | Impact level | FindingSeverity.MEDIUM |
| `finding_type` | FindingType | Category | FindingType.IMPACT_CHAIN |
| `file_path` | Path | File location | Path("src/MainActivity.kt") |
| `line_number` | int | Line position | 8 |
| `confidence_score` | float | 0.0-1.0 confidence | 0.85 |
| `analyzer_name` | str | Source technique | "python_dependency" |
| `context` | Dict | Additional data | {"class_name": "UserManager"} |

**Enums**:

```python
class FindingSeverity(Enum):
    LOW = "low"           # Minor impact
    MEDIUM = "medium"     # Moderate impact
    HIGH = "high"         # Significant impact
    CRITICAL = "critical" # Severe impact

class FindingType(Enum):
    IMPACT_CHAIN = "impact_chain"     # Dependency chain
    DEPENDENCY = "dependency"         # Direct dependency
    NAMING_ISSUE = "naming_issue"     # Naming problems
    COMPLEXITY = "complexity"         # Code complexity
    SECURITY = "security"             # Security issues
    PERFORMANCE = "performance"       # Performance impact
    MAINTAINABILITY = "maintainability" # Maintainability issues
```

#### `AnalysisResult`
**File**: `rippleit/models/analysis_result.py`  
**Purpose**: Results from a single analysis technique

**Class Structure**:
```python
@dataclass
class AnalysisResult:
    technique: str
    issues: List[Dict[str, Any]]
    confidence: float
    execution_time: float
    coverage: float
    metadata: Dict[str, Any]
```

**Properties**:

| Property | Type | Purpose | Example |
|----------|------|---------|---------|
| `technique` | str | Technique name | "text_grep" |
| `issues` | List[Dict] | Raw findings | [{"type": "class", "file": "..."}] |
| `confidence` | float | Technique confidence | 0.85 |
| `execution_time` | float | Time taken (seconds) | 0.23 |
| `coverage` | float | Coverage percentage | 87.5 |
| `metadata` | Dict | Technique-specific data | {"patterns": 5} |

#### `AnalysisSummary`
**File**: `rippleit/models/analysis_result.py`  
**Purpose**: Consolidated summary of all analysis results

**Class Structure**:
```python
@dataclass
class AnalysisSummary:
    total_findings: int
    high_confidence: int
    medium_confidence: int
    low_confidence: int
    critical_issues: int
    technique_agreement: Dict[str, float]
    execution_time: float
    coverage_percentage: float
```

**Properties**:

| Property | Type | Purpose | Example |
|----------|------|---------|---------|
| `total_findings` | int | Total findings count | 15 |
| `high_confidence` | int | High confidence count | 8 |
| `medium_confidence` | int | Medium confidence count | 5 |
| `low_confidence` | int | Low confidence count | 2 |
| `critical_issues` | int | Critical issues count | 1 |
| `technique_agreement` | Dict | Technique consensus | {"text_grep": 0.8} |
| `execution_time` | float | Total time | 0.45 |
| `coverage_percentage` | float | Overall coverage | 92.3 |

#### `ProjectConfig`
**File**: `rippleit/models/project_config.py`  
**Purpose**: Project-wide configuration management

**Class Structure**:
```python
@dataclass
class ProjectConfig:
    project_root: Path
    output_dir: Path
    file_filters: FileFilters
    analysis_config: AnalysisConfig
```

**Nested Classes**:

```python
@dataclass
class FileFilters:
    supported_extensions: List[str]
    include_patterns: List[str]
    exclude_patterns: List[str]
    max_file_size_mb: int

@dataclass
class AnalysisConfig:
    parallel_execution: bool
    max_workers: int
    timeout_seconds: int
    techniques: Dict[str, TechniqueConfig]

@dataclass
class TechniqueConfig:
    enabled: bool
    confidence_weight: float
    custom_params: Dict[str, Any]
```

### CLI Interface

#### `main()` Function
**File**: `rippleit/cli/main.py`  
**Purpose**: Command-line interface entry point

**Function Structure**:
```python
def main():
    parser = create_argument_parser()
    args = parser.parse_args()
    config = create_config(args)
    analyzer = RippleItAnalyzer(config)
    summary = analyzer.analyze(...)
    generate_reports(...)
    print_analysis_summary(summary)
```

**Helper Functions**:

| Function | Purpose | Parameters | Returns |
|----------|---------|------------|---------|
| `create_argument_parser()` | CLI argument setup | None | ArgumentParser |
| `create_config()` | Config creation | args | ProjectConfig |
| `generate_reports()` | Report generation | analyzer, summary, output, format | None |
| `print_analysis_summary()` | Console output | summary | None |
| `generate_markdown_report()` | Markdown generation | summary, findings | str |
| `generate_text_report()` | Text generation | summary, findings | str |

**CLI Arguments**:

| Argument | Short | Type | Purpose | Example |
|----------|-------|------|---------|---------|
| `--commit` | `-c` | str | Analyze specific commit | `HEAD~1` |
| `--uncommitted` | `-u` | flag | Analyze uncommitted | `True` |
| `--files` | `-f` | list | Analyze specific files | `["MainActivity.kt"]` |
| `--project` | `-p` | str | Project root | `"/path/to/project"` |
| `--output` | `-o` | str | Output directory | `"reports/"` |
| `--format` | `-F` | choice | Report format | `html`, `json`, `markdown`, `text` |
| `--parallel` | `-P` | flag | Parallel execution | `True` |
| `--max-workers` | `-w` | int | Max workers | `4` |
| `--timeout` | `-t` | int | Timeout (seconds) | `300` |
| `--verbose` | `-v` | flag | Verbose output | `True` |

### Report Generation

#### `HTMLReporter`
**File**: `rippleit/reporting/html_reporter.py`  
**Purpose**: Interactive HTML report generation

**Class Structure**:
```python
class HTMLReporter:
    def __init__(self, output_dir: Path)
    def generate_report(findings, summary) -> Path
    def _generate_html_content() -> str
    def _generate_findings_table() -> str
    def _generate_summary_section() -> str
```

**Key Methods**:

| Method | Purpose | Parameters | Returns |
|--------|---------|------------|---------|
| `generate_report()` | Main report generation | findings, summary | Path to report |
| `_generate_html_content()` | HTML structure | findings, summary | HTML string |
| `_generate_findings_table()` | Interactive table | findings | HTML table |
| `_generate_summary_section()` | Summary dashboard | summary | HTML summary |
| `_generate_technique_comparison()` | Technique analysis | summary | HTML comparison |
| `_generate_charts()` | Visualizations | summary | HTML charts |

**HTML Features**:
- Interactive findings table with sorting/filtering
- Confidence score visualizations
- Technique comparison charts
- Responsive design for all devices
- Windows-compatible file handling (symlink fallback)
- Rich CSS styling with animations

## 🔄 Data Flow

### Analysis Flow
```
1. CLI Arguments → ProjectConfig
2. ProjectConfig → RippleItAnalyzer
3. File Discovery → Target Files
4. Parallel Techniques → AnalysisResults
5. Result Consolidation → RippleFindings
6. Summary Generation → AnalysisSummary
7. Report Generation → HTML/JSON/Markdown
```

### File Processing Flow
```
1. Git Diff → Changed Files
2. File Filtering → Supported Files
3. Content Reading → File Contents
4. Pattern Matching → Raw Findings
5. Dependency Analysis → Relationships
6. Finding Creation → RippleFindings
7. Confidence Scoring → Weighted Results
```

### Report Generation Flow
```
1. RippleFindings → Finding Table
2. AnalysisSummary → Summary Dashboard
3. Technique Results → Comparison Charts
4. HTML Template → Interactive Report
5. File Writing → Report Files
6. Symlink/Copy → Latest Report
```

## 🧪 Testing Structure

### Demo Test Script
**File**: `test_demo.py`  
**Purpose**: Comprehensive testing of RippleIt functionality

**Test Components**:
1. **Setup**: Configuration and analyzer creation
2. **Analysis**: Running analysis on demo project
3. **Reporting**: HTML report generation
4. **Validation**: Results verification and display

**Demo Project Structure**:
```
demo_project/
├── src/main/kotlin/
│   ├── MainActivity.kt      # Android Activity with user management
│   ├── UserManager.kt       # User authentication and session management
│   ├── User.kt              # User data models with preferences
│   └── UserRepository.kt    # Data persistence layer
```

## 📊 Configuration Schema

### Default Configuration Structure
```yaml
project:
  root: "."                    # Project root directory
  output_dir: "rippleit_reports"  # Output directory

file_filters:
  supported_extensions: [".kt", ".java", ".xml"]  # File types
  include_patterns: ["**/*.kt", "**/*.java"]      # Include patterns
  exclude_patterns: ["**/build/**", "**/test/**"] # Exclude patterns
  max_file_size_mb: 10                            # File size limit

analysis:
  parallel_execution: true     # Enable parallel processing
  max_workers: 4              # Maximum parallel workers
  timeout_seconds: 300        # Technique timeout
  
  techniques:                 # Analysis techniques
    text_grep:
      enabled: true
      confidence_weight: 0.6
    python_dependency:
      enabled: true
      confidence_weight: 0.85
    # ... other techniques
```

## 🚀 Extension Points

### Adding New Analysis Techniques
1. Add technique method to `RippleItAnalyzer`
2. Update `_run_technique()` method
3. Add configuration to `rippleit.yml`
4. Update documentation

### Adding New Report Formats
1. Create new reporter class in `rippleit/reporting/`
2. Implement report generation methods
3. Add format option to CLI
4. Update `generate_reports()` function

### Adding New Finding Types
1. Extend `FindingType` enum
2. Update finding creation logic
3. Add type-specific handling in reporters
4. Update documentation

---

This structure provides a solid foundation for professional-grade code impact analysis with clear separation of concerns, extensible architecture, and comprehensive documentation.
