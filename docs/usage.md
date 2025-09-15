# Usage Guide

This guide explains how to use the Impact Analyzer for your Android Automotive HMI project.

## Quick Start

### 1. Setup

Run the setup script to initialize the environment:

**Linux/macOS:**
```bash
./scripts/setup.sh
```

**Windows:**
```powershell
.\scripts\setup.ps1
```

### 2. Basic Usage

**Analyze recent changes:**
```bash
./analyze.sh analyze
```

**Analyze staged changes:**
```bash
./analyze.sh analyze-staged
```

**Quick analysis with report opening:**
```bash
./quick-analyze.sh
```

## Command Line Interface

### Basic Commands

#### Analyze Changes
```bash
python cli/impact_analyzer.py analyze [OPTIONS]
```

**Options:**
- `--from COMMIT`: Starting commit (default: previous commit)
- `--to COMMIT`: Ending commit (default: HEAD)
- `--format FORMAT`: Output format (html, json, markdown)
- `--output-dir DIR`: Output directory for reports

**Examples:**
```bash
# Analyze changes since last commit
python cli/impact_analyzer.py analyze

# Analyze changes between two commits
python cli/impact_analyzer.py analyze --from abc123 --to def456

# Generate JSON report
python cli/impact_analyzer.py analyze --format json

# Custom output directory
python cli/impact_analyzer.py analyze --output-dir custom_reports
```

#### Analyze Staged Changes
```bash
python cli/impact_analyzer.py analyze-staged [OPTIONS]
```

Analyzes only the changes that are currently staged for commit.

#### Analyze Specific File
```bash
python cli/impact_analyzer.py analyze-file FILE_PATH [OPTIONS]
```

Analyzes a specific file for potential impacts.

**Examples:**
```bash
# Analyze a specific Kotlin file
python cli/impact_analyzer.py analyze-file apps/navigation/MainActivity.kt

# Analyze with HTML output
python cli/impact_analyzer.py analyze-file src/SharedManager.kt --format html
```

## Output Formats

### HTML Reports
Interactive HTML reports with:
- Visual risk distribution charts
- Interactive dependency graphs
- Detailed impact analysis
- Code change highlights
- Recommendations

**Usage:**
```bash
python cli/impact_analyzer.py analyze --format html
```

**Output:** `reports/latest_report.html`

### JSON Reports
Machine-readable JSON reports for integration with other tools:
- Complete analysis data
- Statistics and metrics
- Structured impact information

**Usage:**
```bash
python cli/impact_analyzer.py analyze --format json
```

**Output:** `reports/latest_report.json`

### Markdown Reports
Human-readable Markdown reports for documentation and communication:
- Clean, readable format
- Suitable for GitHub issues
- Team communication

**Usage:**
```bash
python cli/impact_analyzer.py analyze --format markdown
```

**Output:** `reports/latest_report.md`

## Understanding Reports

### Risk Levels

- **🔴 Critical**: Breaking changes, API modifications
- **🟠 High**: Function signature changes, cross-app dependencies
- **🟡 Medium**: Class definition changes, moderate impact
- **🟢 Low**: Minor changes, minimal impact

### Impact Types

- **Breaking**: Changes that will break dependent code
- **Indirect**: Changes that may affect other components
- **Direct**: Changes with minimal external impact

### Report Sections

1. **Executive Summary**: High-level overview of changes and impacts
2. **Risk Distribution**: Visual breakdown of risk levels
3. **Affected Applications**: List of apps impacted by changes
4. **Detailed Impact Analysis**: Comprehensive analysis of each impact
5. **Code Changes**: Detailed view of actual code changes
6. **Recommendations**: Actionable recommendations for each impact

## GitLab CI Integration

### Automatic Analysis

The GitLab CI pipeline automatically runs impact analysis on:
- Every merge request
- Main branch commits
- Pull requests

### CI Pipeline Stages

1. **Setup**: Prepare environment and dependencies
2. **Analyze**: Run impact analysis
3. **Report**: Generate comprehensive reports
4. **Notify**: Post results and notifications

### CI Configuration

The pipeline is configured in `.gitlab-ci.yml` and includes:
- Impact analysis for merge requests
- Report generation
- Automatic commenting on MRs
- Critical issue notifications
- Security scanning
- Performance analysis

### Viewing CI Results

1. Go to your GitLab project
2. Navigate to CI/CD → Pipelines
3. Click on a pipeline run
4. View the "Generate Report" job artifacts
5. Download and open `reports/latest_report.html`

## Git Hooks

### Pre-commit Hook

The setup script installs a pre-commit hook that:
- Runs impact analysis on staged changes
- Checks for critical issues
- Warns about high-risk changes
- Optionally blocks commits with critical issues

### Customizing Hooks

Edit `.git/hooks/pre-commit` to customize the pre-commit behavior:

```bash
#!/bin/bash
# Custom pre-commit hook

# Run impact analysis
python cli/impact_analyzer.py analyze-staged --format json

# Check for critical issues
CRITICAL_COUNT=$(python -c "
import json
with open('reports/latest_report.json', 'r') as f:
    data = json.load(f)
    print(data['summary']['critical_issues'])
")

if [ "$CRITICAL_COUNT" -gt 0 ]; then
    echo "❌ Critical issues detected. Commit blocked."
    exit 1
fi
```

## Advanced Usage

### Custom Analysis Scripts

Create custom scripts for specific analysis needs:

```bash
#!/bin/bash
# Custom analysis script

# Activate virtual environment
source .venv/bin/activate

# Analyze specific commit range
python cli/impact_analyzer.py analyze \
    --from main \
    --to feature/new-feature \
    --format html \
    --output-dir feature_analysis

# Generate summary
echo "Analysis complete. View report: feature_analysis/latest_report.html"
```

### Batch Analysis

Analyze multiple branches or commits:

```bash
#!/bin/bash
# Batch analysis script

branches=("feature/app1" "feature/app2" "feature/app3")

for branch in "${branches[@]}"; do
    echo "Analyzing branch: $branch"
    python cli/impact_analyzer.py analyze \
        --from main \
        --to "$branch" \
        --format html \
        --output-dir "analysis_$branch"
done
```

### Integration with Other Tools

#### JIRA Integration
```bash
# Generate JSON report for JIRA integration
python cli/impact_analyzer.py analyze --format json

# Process JSON for JIRA
python -c "
import json
with open('reports/latest_report.json', 'r') as f:
    data = json.load(f)
    critical_count = data['summary']['critical_issues']
    print(f'Critical issues: {critical_count}')
"
```

#### Slack Notifications
```bash
# Generate report and send to Slack
python cli/impact_analyzer.py analyze --format markdown

# Send to Slack webhook
curl -X POST -H 'Content-type: application/json' \
    --data "{\"text\":\"$(cat reports/latest_report.md)\"}" \
    "$SLACK_WEBHOOK_URL"
```

## Troubleshooting

### Common Issues

#### "Configuration file not found"
**Solution**: Ensure `config/project_config.json` exists and is properly formatted.

#### "No changes found"
**Solution**: Check that you're in a Git repository and have commits to analyze.

#### "Import errors"
**Solution**: Ensure the virtual environment is activated and dependencies are installed.

#### "Permission denied"
**Solution**: Make scripts executable:
```bash
chmod +x analyze.sh
chmod +x quick-analyze.sh
```

### Debug Mode

Enable debug logging:
```bash
export IMPACT_ANALYZER_DEBUG=1
python cli/impact_analyzer.py analyze
```

### Verbose Output

Get detailed output:
```bash
python cli/impact_analyzer.py analyze --verbose
```

## Best Practices

### 1. Regular Analysis
Run impact analysis regularly during development:
- Before committing changes
- Before merging branches
- During code reviews

### 2. Review Reports
Always review generated reports:
- Check for critical issues
- Follow recommendations
- Share findings with team

### 3. Update Configuration
Keep configuration up to date:
- Add new applications
- Update shared components
- Adjust risk thresholds

### 4. Integrate with Workflow
Integrate impact analysis into your development workflow:
- Use Git hooks for automatic analysis
- Include in CI/CD pipeline
- Share reports with team

### 5. Monitor Trends
Track impact analysis trends over time:
- Monitor risk level distributions
- Identify frequently affected components
- Improve code architecture based on findings
