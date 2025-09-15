# 🔗 Code-Level Impact Analyzer

A focused tool for analyzing **internal dependencies within your Android Automotive HMI applications**. This tool tracks how changes to methods, classes, and variables affect other parts of your code through dependency chains.

## 🎯 What This Tool Does

- **🔍 Analyzes code changes** at the method/class/variable level
- **📊 Tracks dependency chains** (A uses B, B uses C → changing C affects A)
- **⚠️ Identifies impact levels** (Critical, High, Medium, Low)
- **📈 Shows recursive impacts** through multiple dependency levels
- **📋 Generates detailed reports** with visual dependency chains

## 🚀 Quick Start

### 1. Setup
```bash
python simple_setup.py
```

### 2. Analyze Your Code

**Analyze an entire app:**
```bash
python analyze.py app apps/navigation
```

**Analyze recent changes:**
```bash
python analyze.py changes
```

**Analyze staged changes:**
```bash
python analyze.py staged
```

**Analyze a specific file:**
```bash
python analyze.py file apps/navigation/MainActivity.kt
```

## 📊 Understanding the Analysis

### What Gets Analyzed
- **Methods**: Function calls and method dependencies
- **Classes**: Class usage, inheritance, instantiation
- **Variables**: Variable access, property dependencies
- **Dependency Chains**: A → B → C impact propagation

### Impact Levels
- 🔴 **Critical**: Deletions, public API changes, high-visibility elements
- 🟠 **High**: Method signature changes, cross-class dependencies
- 🟡 **Medium**: Internal method changes, variable modifications
- 🟢 **Low**: Private element changes, minimal external impact

### Example Output
```
CHANGE 1: MODIFIED METHOD
Element: calculateRoute
File: apps/navigation/RouteCalculator.kt
Risk Level: HIGH
Affected Elements: 5
Max Chain Depth: 3

DEPENDENCY CHAINS:
  Chain 1: calculateRoute → updateMap → refreshUI → MainActivity
    Impact: indirect, Confidence: 0.85
```

## 🛠️ Advanced Usage

### Command Line Interface
```bash
# Analyze with specific output format
python cli/code_impact_analyzer.py analyze-changes --format json

# Analyze changes between specific commits
python cli/code_impact_analyzer.py analyze-changes --from abc123 --to def456

# Analyze only changes in specific app
python cli/code_impact_analyzer.py analyze-changes --app apps/navigation
```

### Report Formats
- **HTML**: Interactive reports with visual dependency graphs
- **JSON**: Machine-readable data for integration with other tools
- **Text**: Simple text output for quick review

## 📁 Project Structure

```
├── src/
│   ├── core/
│   │   ├── code_dependency_analyzer.py    # Main analysis engine
│   │   ├── change_detector.py             # Detects code changes
│   │   └── recursive_impact_analyzer.py   # Recursive impact analysis
│   └── reports/
│       └── dependency_chain_reporter.py   # Report generation
├── cli/
│   └── code_impact_analyzer.py            # Command-line interface
├── config/
│   └── analysis_config.json               # Configuration
├── analyze.py                             # Convenience script
└── simple_setup.py                       # Setup script
```

## 🔧 How It Works

### 1. Code Parsing
- Parses Kotlin files to extract methods, classes, and variables
- Identifies dependencies between code elements
- Builds a dependency graph of your codebase

### 2. Change Detection
- Analyzes Git diffs to identify what changed
- Maps changes to specific code elements
- Determines the type and scope of changes

### 3. Impact Analysis
- Follows dependency chains from changed elements
- Calculates recursive impacts (A→B→C→D)
- Assesses risk levels based on visibility and usage

### 4. Report Generation
- Creates visual dependency chains
- Shows critical paths and impact statistics
- Provides actionable insights

## 📋 Example Scenarios

### Scenario 1: Method Change
**Change**: Modify `calculateRoute()` method signature
**Analysis**: 
- Finds all methods that call `calculateRoute()`
- Follows chain: `calculateRoute()` → `updateMap()` → `refreshUI()`
- Identifies 5 affected elements with medium risk

### Scenario 2: Class Deletion
**Change**: Delete `NavigationManager` class
**Analysis**:
- Finds all classes that use `NavigationManager`
- Follows instantiation chains
- Identifies critical impact with 12 affected elements

### Scenario 3: Variable Access
**Change**: Modify `currentLocation` variable
**Analysis**:
- Finds all methods accessing this variable
- Traces usage through getter/setter methods
- Identifies low risk with 3 affected elements

## ⚙️ Configuration

Edit `config/analysis_config.json` to customize:

```json
{
  "analysis": {
    "max_chain_depth": 10,
    "confidence_threshold": 0.5,
    "exclude_patterns": [
      "**/test/**",
      "**/*Test.kt"
    ]
  },
  "reporting": {
    "formats": ["html", "json", "text"],
    "max_chains_displayed": 10
  }
}
```

## 🎯 Benefits

### For Developers
- **Catch breaking changes** before they cause issues
- **Understand code dependencies** at a glance
- **Make informed decisions** about refactoring
- **Reduce debugging time** by understanding impact scope

### For Teams
- **Prevent integration issues** through dependency awareness
- **Improve code reviews** with impact analysis
- **Reduce production bugs** by catching issues early
- **Document code relationships** automatically

## 🔍 Troubleshooting

### Common Issues

**"No changes found"**
- Ensure you're in a Git repository
- Check that you have commits to analyze
- Verify file paths are correct

**"Import errors"**
- Run `python simple_setup.py` again
- Check Python version (3.7+ required)
- Verify all files are in the correct locations

**"No dependencies found"**
- Ensure Kotlin files exist in the specified path
- Check that files contain recognizable code patterns
- Verify file extensions are `.kt`

## 📚 Next Steps

1. **Start with one app**: Analyze a single app to understand the tool
2. **Review reports**: Examine HTML reports to see dependency visualizations
3. **Integrate with workflow**: Add to pre-commit hooks or CI pipeline
4. **Customize configuration**: Adjust analysis parameters for your needs

---

**Ready to understand your code dependencies? Run `python simple_setup.py` to get started!**
