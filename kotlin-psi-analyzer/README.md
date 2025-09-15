# 🔗 Kotlin PSI-Based Impact Analyzer

A high-accuracy, comprehensive impact analysis tool for Android Automotive HMI projects using Kotlin's Program Structure Interface (PSI).

## 🎯 Why PSI-Based Analysis?

- ✅ **100% Accuracy**: Uses the same parser as Android Studio/IntelliJ IDEA
- ✅ **Semantic Understanding**: Understands Kotlin language semantics, not just syntax
- ✅ **Cross-File Analysis**: Resolves imports and cross-file dependencies
- ✅ **Type Information**: Full type resolution and inheritance analysis
- ✅ **Comprehensive**: Handles all Kotlin features (generics, extensions, coroutines, etc.)

## 🏗️ Architecture

```
Kotlin PSI Analyzer
├── 🔧 PSI Parser          # Parses Kotlin files into PSI structures
├── 🔍 Dependency Tracker  # Analyzes PSI elements for dependencies
├── 📊 Impact Analyzer     # Calculates recursive impact chains
├── 📋 Report Generator    # Creates detailed impact reports
└── 💻 CLI Interface       # Command-line interface
```

## 🚀 Quick Start

### Prerequisites
- Java 8+ or Kotlin runtime
- Kotlin compiler (embedded)

### Setup
```bash
cd kotlin-psi-analyzer
./gradlew build
./gradlew run --args="analyze-app apps/navigation"
```

## 📊 Features

### Accurate Parsing
- **PSI-based**: Uses official Kotlin parser
- **Semantic Analysis**: Understands types, scopes, and inheritance
- **Import Resolution**: Resolves cross-file dependencies
- **Full Language Support**: All Kotlin features supported

### Comprehensive Analysis
- **Method Dependencies**: Function calls, lambda captures, extension functions
- **Class Dependencies**: Inheritance, composition, generics
- **Variable Dependencies**: Property access, field references
- **Cross-File Analysis**: Import resolution, module dependencies

### Advanced Impact Analysis
- **Recursive Chains**: A→B→C→D dependency propagation
- **Risk Assessment**: Based on visibility, usage patterns, and complexity
- **Critical Paths**: Identifies high-impact dependency chains
- **Confidence Scoring**: Measures analysis reliability

## 🛠️ Usage Examples

### Analyze App Dependencies
```bash
./gradlew run --args="analyze-app apps/navigation"
```

### Analyze Code Changes
```bash
./gradlew run --args="analyze-changes --from HEAD~1 --to HEAD"
```

### Analyze Staged Changes
```bash
./gradlew run --args="analyze-staged"
```

### Analyze Specific File
```bash
./gradlew run --args="analyze-file apps/navigation/MainActivity.kt"
```

## 📈 Report Types

### HTML Reports
- Interactive dependency graphs
- Visual impact chains
- Risk assessment dashboards
- Code navigation

### JSON Reports
- Machine-readable analysis data
- Integration with CI/CD tools
- Detailed dependency information
- Impact metrics

### Text Reports
- Human-readable summaries
- Command-line friendly
- Quick impact overview
- Git integration

## 🔧 Configuration

Edit `src/main/resources/analysis-config.json`:

```json
{
  "analysis": {
    "maxChainDepth": 15,
    "confidenceThreshold": 0.6,
    "includeTests": false,
    "excludePatterns": [
      "**/test/**",
      "**/*Test.kt",
      "**/build/**"
    ]
  },
  "reporting": {
    "formats": ["html", "json", "text"],
    "includeCodeSnippets": true,
    "maxChainsDisplayed": 20
  }
}
```

## 🎯 Analysis Examples

### Method Change Impact
```kotlin
// Original method
fun calculateRoute(start: Point, end: Point): Route {
    // implementation
}

// Changed method (parameter added)
fun calculateRoute(start: Point, end: Point, options: RouteOptions): Route {
    // new implementation
}
```

**PSI Analysis Results:**
- ✅ **Accurate Detection**: Finds all call sites of `calculateRoute`
- ✅ **Type Checking**: Identifies incompatible calls
- ✅ **Impact Chain**: `calculateRoute` → `updateMap` → `refreshUI` → `MainActivity`
- ✅ **Risk Assessment**: High risk due to signature change
- ✅ **Affected Files**: 8 files across 3 modules

### Class Deletion Impact
```kotlin
// Deleted class
class NavigationManager {
    fun startNavigation(route: Route) { }
    fun stopNavigation() { }
}
```

**PSI Analysis Results:**
- ✅ **Reference Detection**: Finds all `NavigationManager` usages
- ✅ **Import Resolution**: Identifies files importing this class
- ✅ **Inheritance Analysis**: Finds subclasses and implementations
- ✅ **Impact Chain**: `NavigationManager` → `MainActivity` → `UI Components`
- ✅ **Risk Assessment**: Critical risk due to deletion

## 🔍 Technical Details

### PSI Elements Analyzed
- **KtFile**: File-level analysis
- **KtClass**: Class definitions and inheritance
- **KtNamedFunction**: Function definitions and calls
- **KtProperty**: Property definitions and access
- **KtImportDirective**: Import resolution
- **KtReferenceExpression**: Reference resolution

### Dependency Types
- **Method Calls**: Direct function invocations
- **Property Access**: Field and property references
- **Class Usage**: Instantiation and inheritance
- **Import Dependencies**: Cross-file references
- **Generic Dependencies**: Type parameter relationships

### Impact Calculation
- **Visibility Analysis**: Public vs private element impact
- **Usage Frequency**: How often elements are referenced
- **Chain Complexity**: Depth and branching of dependencies
- **Type Safety**: Compile-time vs runtime dependencies

## 🚀 Performance

- **Fast Parsing**: PSI parsing is highly optimized
- **Incremental Analysis**: Only re-analyzes changed files
- **Memory Efficient**: Streams analysis for large codebases
- **Parallel Processing**: Multi-threaded analysis support

## 🔧 Development

### Building
```bash
./gradlew build
```

### Testing
```bash
./gradlew test
```

### Running
```bash
./gradlew run
```

## 📚 Next Steps

1. **Setup**: Clone and build the project
2. **Configure**: Adjust analysis settings for your project
3. **Test**: Run analysis on a sample app
4. **Integrate**: Add to your CI/CD pipeline
5. **Customize**: Extend for specific analysis needs

---

**Ready for accurate, comprehensive impact analysis? Let's build it!**
