# 🚗 Impact Analyzer for Android Automotive HMI

A comprehensive impact analysis tool for Android Automotive HMI projects that helps developers understand the impact of code changes across multiple HMI applications. Prevents breaking changes and identifies potential issues before they reach production.

## ✨ Features

- **🔍 Multi-App Analysis**: Analyzes impact across 10+ HMI applications
- **📱 Kotlin-Focused**: Specialized for Kotlin code analysis and Android Automotive
- **🔄 GitLab CI Integration**: Automated analysis on every commit/PR
- **💻 Local Development Tool**: Run analysis locally before committing
- **📊 Comprehensive Reporting**: Interactive HTML, JSON, and Markdown reports
- **⚠️ Risk Assessment**: Identifies critical, high, medium, and low-risk changes
- **🪝 Git Hooks**: Pre-commit hooks to catch issues early
- **📈 Dependency Tracking**: Visual dependency graphs and impact chains

## 🏗️ Architecture

```
Impact Analyzer
├── 🔧 Core Engine          # Analyzes Kotlin code and dependencies
├── 🦊 GitLab CI Pipeline   # Automated analysis in CI/CD
├── 💻 CLI Tool             # Developer-friendly local analysis
├── 📊 Report Generators    # HTML, JSON, Markdown reports
├── ⚙️ Configuration        # Flexible project configuration
└── 📚 Documentation        # Comprehensive guides and examples
```

## 🚀 Quick Start

### 1. Setup (Choose your platform)

**Linux/macOS:**
```bash
git clone <repository-url>
cd ImpactAnalyzer
./scripts/setup.sh
```

**Windows:**
```powershell
git clone <repository-url>
cd ImpactAnalyzer
.\scripts\setup.ps1
```

### 2. Configure for Your Project

Edit `config/project_config.json` to match your HMI applications:

```json
{
  "apps": {
    "navigation": {
      "name": "Navigation HMI",
      "path": "apps/navigation",
      "package_prefix": "com.automotive.navigation",
      "shared_components": ["BaseActivity", "NavigationManager"],
      "dependencies": ["shared", "common"]
    }
    // ... add your other 9 apps
  }
}
```

### 3. Run Analysis

```bash
# Analyze recent changes
./analyze.sh analyze

# Analyze staged changes only
./analyze.sh analyze-staged

# Quick analysis with auto-open report
./quick-analyze.sh
```

## 📊 Understanding Reports

### Risk Levels
- 🔴 **Critical**: Breaking API changes, shared component modifications
- 🟠 **High**: Function signature changes, cross-app dependencies  
- 🟡 **Medium**: Class definition changes, moderate impact
- 🟢 **Low**: Minor changes, minimal external impact

### Report Types
- **HTML**: Interactive reports with charts, graphs, and visualizations
- **JSON**: Machine-readable data for tool integration
- **Markdown**: Clean, readable format for documentation and communication

## 🦊 GitLab CI Integration

The system automatically:
- ✅ Runs impact analysis on every merge request
- 📝 Posts analysis results as MR comments
- 🚨 Notifies teams about critical issues
- 📊 Generates comprehensive reports
- 🔒 Performs security and performance scans

## 🛠️ Advanced Usage

### Custom Analysis Rules
```python
class CustomAnalyzer(ImpactAnalyzer):
    def _assess_risk_level(self, change, analysis):
        # Add your custom risk assessment logic
        if self._is_security_sensitive(change):
            return 'critical'
        return super()._assess_risk_level(change, analysis)
```

### Integration with Other Tools
```bash
# Generate JSON for JIRA integration
python cli/impact_analyzer.py analyze --format json

# Send Slack notifications
curl -X POST -H 'Content-type: application/json' \
    --data "{\"text\":\"$(cat reports/latest_report.md)\"}" \
    "$SLACK_WEBHOOK_URL"
```

## 📁 Project Structure

```
├── src/                    # Core analysis engine
│   ├── core/              # Main analysis logic
│   └── reports/           # Report generators
├── cli/                   # Command-line interface
├── config/                # Configuration files
├── scripts/               # Setup scripts (Linux/Windows)
├── docs/                  # Comprehensive documentation
├── .gitlab-ci.yml         # GitLab CI pipeline
├── requirements.txt       # Python dependencies
├── setup.py              # Python package setup
└── Makefile              # Development commands
```

## 📚 Documentation

- **[Configuration Guide](docs/configuration.md)**: Detailed setup and customization
- **[Usage Guide](docs/usage.md)**: Complete usage instructions and examples
- **[Development Guide](docs/development.md)**: Extending and customizing the analyzer

## 🔧 Development

```bash
# Install development dependencies
make install-dev

# Run tests
make test

# Format code
make format

# Run linting
make lint

# Full CI pipeline
make ci
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

- 📖 Check the [documentation](docs/)
- 🐛 Report issues on [GitHub Issues](https://github.com/your-org/impact-analyzer/issues)
- 💬 Join our [Discord/Slack](link-to-community) for community support

---

**Made with ❤️ for Android Automotive HMI teams**
