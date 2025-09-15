#!/bin/bash

# Comprehensive Static Analysis Script for Kotlin HMI Apps
# Integrates Detekt, Ktlint, Android Lint, and SonarQube

set -e

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
CONFIG_DIR="$PROJECT_ROOT/config"
REPORTS_DIR="$PROJECT_ROOT/reports"
TEMP_DIR="$PROJECT_ROOT/temp"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Default options
DETEKT_ENABLED=true
KTLINT_ENABLED=true
ANDROID_LINT_ENABLED=true
SONAR_ENABLED=false
FAIL_ON_ISSUES=false
CHANGED_FILES_ONLY=false
VERBOSE=false
OUTPUT_FORMAT="html"

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --detekt-only)
            DETEKT_ENABLED=true
            KTLINT_ENABLED=false
            ANDROID_LINT_ENABLED=false
            SONAR_ENABLED=false
            shift
            ;;
        --ktlint-only)
            DETEKT_ENABLED=false
            KTLINT_ENABLED=true
            ANDROID_LINT_ENABLED=false
            SONAR_ENABLED=false
            shift
            ;;
        --android-lint-only)
            DETEKT_ENABLED=false
            KTLINT_ENABLED=false
            ANDROID_LINT_ENABLED=true
            SONAR_ENABLED=false
            shift
            ;;
        --changed-files)
            CHANGED_FILES_ONLY=true
            shift
            ;;
        --fail-on-issues)
            FAIL_ON_ISSUES=true
            shift
            ;;
        --verbose)
            VERBOSE=true
            shift
            ;;
        --output-format)
            OUTPUT_FORMAT="$2"
            shift 2
            ;;
        --help)
            show_help
            exit 0
            ;;
        *)
            echo "Unknown option: $1"
            show_help
            exit 1
            ;;
    esac
done

# Create necessary directories
mkdir -p "$REPORTS_DIR"
mkdir -p "$TEMP_DIR"

# Load configuration
if [ -f "$CONFIG_DIR/project.yml" ]; then
    echo -e "${BLUE}📋 Loading project configuration...${NC}"
    # Parse YAML configuration (simplified)
    DETEKT_ENABLED=$(yq eval '.static_analysis.detekt.enabled // true' "$CONFIG_DIR/project.yml")
    KTLINT_ENABLED=$(yq eval '.static_analysis.ktlint.enabled // true' "$CONFIG_DIR/project.yml")
    ANDROID_LINT_ENABLED=$(yq eval '.static_analysis.android_lint.enabled // true' "$CONFIG_DIR/project.yml")
    SONAR_ENABLED=$(yq eval '.static_analysis.sonar.enabled // false' "$CONFIG_DIR/project.yml")
fi

echo -e "${BLUE}🔍 Starting Comprehensive Static Analysis${NC}"
echo "=============================================="

# Initialize counters
TOTAL_ISSUES=0
CRITICAL_ISSUES=0
WARNING_ISSUES=0
INFO_ISSUES=0

# Function to run Detekt analysis
run_detekt() {
    if [ "$DETEKT_ENABLED" = true ]; then
        echo -e "${YELLOW}🔍 Running Detekt analysis...${NC}"
        
        # Check if Detekt is configured
        if [ ! -f "$PROJECT_ROOT/detekt.yml" ]; then
            echo -e "${YELLOW}⚠️  No detekt.yml found, using default configuration${NC}"
            cp "$CONFIG_DIR/detekt-default.yml" "$PROJECT_ROOT/detekt.yml"
        fi
        
        # Run Detekt
        if [ "$CHANGED_FILES_ONLY" = true ]; then
            # Get changed Kotlin files
            CHANGED_KT_FILES=$(git diff --name-only HEAD~1 HEAD | grep '\.kt$' | tr '\n' ',' | sed 's/,$//')
            if [ -n "$CHANGED_KT_FILES" ]; then
                ./gradlew detekt --input="$CHANGED_KT_FILES" --report xml:$REPORTS_DIR/detekt-report.xml --report html:$REPORTS_DIR/detekt-report.html
            else
                echo -e "${YELLOW}ℹ️  No Kotlin files changed, skipping Detekt${NC}"
            fi
        else
            ./gradlew detekt --report xml:$REPORTS_DIR/detekt-report.xml --report html:$REPORTS_DIR/detekt-report.html
        fi
        
        # Parse Detekt results
        if [ -f "$REPORTS_DIR/detekt-report.xml" ]; then
            DETEKT_ISSUES=$(grep -c "<error" "$REPORTS_DIR/detekt-report.xml" || echo "0")
            DETEKT_WARNINGS=$(grep -c "<warning" "$REPORTS_DIR/detekt-report.xml" || echo "0")
            DETEKT_INFO=$(grep -c "<info" "$REPORTS_DIR/detekt-report.xml" || echo "0")
            
            TOTAL_ISSUES=$((TOTAL_ISSUES + DETEKT_ISSUES + DETEKT_WARNINGS + DETEKT_INFO))
            CRITICAL_ISSUES=$((CRITICAL_ISSUES + DETEKT_ISSUES))
            WARNING_ISSUES=$((WARNING_ISSUES + DETEKT_WARNINGS))
            INFO_ISSUES=$((INFO_ISSUES + DETEKT_INFO))
            
            echo -e "${GREEN}✅ Detekt completed: $DETEKT_ISSUES errors, $DETEKT_WARNINGS warnings, $DETEKT_INFO info${NC}"
        fi
    fi
}

# Function to run Ktlint analysis
run_ktlint() {
    if [ "$KTLINT_ENABLED" = true ]; then
        echo -e "${YELLOW}🔍 Running Ktlint analysis...${NC}"
        
        # Check if Ktlint is available
        if ! command -v ktlint &> /dev/null; then
            echo -e "${YELLOW}⚠️  Ktlint not found, installing...${NC}"
            curl -sSLO https://github.com/pinterest/ktlint/releases/latest/download/ktlint
            chmod a+x ktlint
            sudo mv ktlint /usr/local/bin/
        fi
        
        # Run Ktlint
        if [ "$CHANGED_FILES_ONLY" = true ]; then
            # Get changed Kotlin files
            CHANGED_KT_FILES=$(git diff --name-only HEAD~1 HEAD | grep '\.kt$')
            if [ -n "$CHANGED_KT_FILES" ]; then
                echo "$CHANGED_KT_FILES" | xargs ktlint --reporter=checkstyle,output=$REPORTS_DIR/ktlint-checkstyle.xml --reporter=html,output=$REPORTS_DIR/ktlint-report.html
            else
                echo -e "${YELLOW}ℹ️  No Kotlin files changed, skipping Ktlint${NC}"
            fi
        else
            ktlint --reporter=checkstyle,output=$REPORTS_DIR/ktlint-checkstyle.xml --reporter=html,output=$REPORTS_DIR/ktlint-report.html
        fi
        
        # Parse Ktlint results
        if [ -f "$REPORTS_DIR/ktlint-checkstyle.xml" ]; then
            KTLINT_ISSUES=$(grep -c "<error" "$REPORTS_DIR/ktlint-checkstyle.xml" || echo "0")
            TOTAL_ISSUES=$((TOTAL_ISSUES + KTLINT_ISSUES))
            WARNING_ISSUES=$((WARNING_ISSUES + KTLINT_ISSUES))
            
            echo -e "${GREEN}✅ Ktlint completed: $KTLINT_ISSUES issues${NC}"
        fi
    fi
}

# Function to run Android Lint
run_android_lint() {
    if [ "$ANDROID_LINT_ENABLED" = true ]; then
        echo -e "${YELLOW}🔍 Running Android Lint analysis...${NC}"
        
        # Check if this is an Android project
        if [ -f "$PROJECT_ROOT/build.gradle" ] || [ -f "$PROJECT_ROOT/build.gradle.kts" ]; then
            # Run Android Lint
            if [ "$CHANGED_FILES_ONLY" = true ]; then
                # Get changed files
                CHANGED_FILES=$(git diff --name-only HEAD~1 HEAD | grep -E '\.(kt|java|xml)$')
                if [ -n "$CHANGED_FILES" ]; then
                    ./gradlew lint --continue
                else
                    echo -e "${YELLOW}ℹ️  No relevant files changed, skipping Android Lint${NC}"
                fi
            else
                ./gradlew lint --continue
            fi
            
            # Find lint results
            LINT_RESULTS=$(find "$PROJECT_ROOT" -name "lint-results*.html" -o -name "lint-results*.xml" | head -1)
            if [ -n "$LINT_RESULTS" ]; then
                # Copy results to reports directory
                cp "$LINT_RESULTS" "$REPORTS_DIR/android-lint-report.html"
                
                # Parse XML results if available
                LINT_XML=$(find "$PROJECT_ROOT" -name "lint-results*.xml" | head -1)
                if [ -n "$LINT_XML" ]; then
                    cp "$LINT_XML" "$REPORTS_DIR/android-lint-report.xml"
                    ANDROID_LINT_ISSUES=$(grep -c "<issue" "$LINT_XML" || echo "0")
                    TOTAL_ISSUES=$((TOTAL_ISSUES + ANDROID_LINT_ISSUES))
                    WARNING_ISSUES=$((WARNING_ISSUES + ANDROID_LINT_ISSUES))
                    
                    echo -e "${GREEN}✅ Android Lint completed: $ANDROID_LINT_ISSUES issues${NC}"
                fi
            fi
        else
            echo -e "${YELLOW}ℹ️  Not an Android project, skipping Android Lint${NC}"
        fi
    fi
}

# Function to run SonarQube analysis
run_sonar() {
    if [ "$SONAR_ENABLED" = true ]; then
        echo -e "${YELLOW}🔍 Running SonarQube analysis...${NC}"
        
        # Check if SonarScanner is available
        if ! command -v sonar-scanner &> /dev/null; then
            echo -e "${YELLOW}⚠️  SonarScanner not found, please install it${NC}"
            return
        fi
        
        # Check if sonar-project.properties exists
        if [ ! -f "$PROJECT_ROOT/sonar-project.properties" ]; then
            echo -e "${YELLOW}⚠️  No sonar-project.properties found, creating default${NC}"
            cp "$CONFIG_DIR/sonar-project-template.properties" "$PROJECT_ROOT/sonar-project.properties"
        fi
        
        # Run SonarQube analysis
        sonar-scanner -Dsonar.projectKey="kotlin-hmi-apps" -Dsonar.sources="." -Dsonar.report.export.path="$REPORTS_DIR/sonar-report.json"
        
        echo -e "${GREEN}✅ SonarQube analysis completed${NC}"
    fi
}

# Function to generate combined report
generate_report() {
    echo -e "${YELLOW}📊 Generating combined report...${NC}"
    
    # Create combined HTML report
    cat > "$REPORTS_DIR/static-analysis-report.html" << EOF
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Static Analysis Report</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; }
        .header { background: #f4f4f4; padding: 20px; border-radius: 5px; }
        .summary { display: flex; gap: 20px; margin: 20px 0; }
        .summary-card { background: #e9ecef; padding: 15px; border-radius: 5px; text-align: center; }
        .critical { background: #f8d7da; color: #721c24; }
        .warning { background: #fff3cd; color: #856404; }
        .info { background: #d1ecf1; color: #0c5460; }
        .section { margin: 20px 0; }
        h2 { color: #333; border-bottom: 2px solid #007bff; padding-bottom: 5px; }
    </style>
</head>
<body>
    <div class="header">
        <h1>🔍 Static Analysis Report</h1>
        <p>Generated: $(date)</p>
    </div>
    
    <div class="summary">
        <div class="summary-card critical">
            <h3>Critical Issues</h3>
            <div style="font-size: 2em; font-weight: bold;">$CRITICAL_ISSUES</div>
        </div>
        <div class="summary-card warning">
            <h3>Warnings</h3>
            <div style="font-size: 2em; font-weight: bold;">$WARNING_ISSUES</div>
        </div>
        <div class="summary-card info">
            <h3>Info</h3>
            <div style="font-size: 2em; font-weight: bold;">$INFO_ISSUES</div>
        </div>
        <div class="summary-card">
            <h3>Total Issues</h3>
            <div style="font-size: 2em; font-weight: bold;">$TOTAL_ISSUES</div>
        </div>
    </div>
    
    <div class="section">
        <h2>📋 Available Reports</h2>
        <ul>
EOF

    # Add links to individual reports
    [ -f "$REPORTS_DIR/detekt-report.html" ] && echo '            <li><a href="detekt-report.html">Detekt Report</a></li>' >> "$REPORTS_DIR/static-analysis-report.html"
    [ -f "$REPORTS_DIR/ktlint-report.html" ] && echo '            <li><a href="ktlint-report.html">Ktlint Report</a></li>' >> "$REPORTS_DIR/static-analysis-report.html"
    [ -f "$REPORTS_DIR/android-lint-report.html" ] && echo '            <li><a href="android-lint-report.html">Android Lint Report</a></li>' >> "$REPORTS_DIR/static-analysis-report.html"
    
    cat >> "$REPORTS_DIR/static-analysis-report.html" << EOF
        </ul>
    </div>
    
    <div class="section">
        <h2>📊 Summary</h2>
        <p>Total issues found: <strong>$TOTAL_ISSUES</strong></p>
        <p>Critical issues: <strong style="color: #721c24;">$CRITICAL_ISSUES</strong></p>
        <p>Warning issues: <strong style="color: #856404;">$WARNING_ISSUES</strong></p>
        <p>Info issues: <strong style="color: #0c5460;">$INFO_ISSUES</strong></p>
    </div>
</body>
</html>
EOF

    # Create JSON report for CI integration
    cat > "$REPORTS_DIR/static-analysis-summary.json" << EOF
{
  "timestamp": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
  "total_issues": $TOTAL_ISSUES,
  "critical_issues": $CRITICAL_ISSUES,
  "warning_issues": $WARNING_ISSUES,
  "info_issues": $INFO_ISSUES,
  "tools": {
    "detekt": {
      "enabled": $DETEKT_ENABLED,
      "issues": $DETEKT_ISSUES,
      "report": "$REPORTS_DIR/detekt-report.html"
    },
    "ktlint": {
      "enabled": $KTLINT_ENABLED,
      "issues": $KTLINT_ISSUES,
      "report": "$REPORTS_DIR/ktlint-report.html"
    },
    "android_lint": {
      "enabled": $ANDROID_LINT_ENABLED,
      "issues": $ANDROID_LINT_ISSUES,
      "report": "$REPORTS_DIR/android-lint-report.html"
    }
  }
}
EOF

    echo -e "${GREEN}✅ Combined report generated: $REPORTS_DIR/static-analysis-report.html${NC}"
}

# Function to show help
show_help() {
    cat << EOF
Comprehensive Static Analysis Script for Kotlin HMI Apps

Usage: $0 [OPTIONS]

Options:
    --detekt-only          Run only Detekt analysis
    --ktlint-only          Run only Ktlint analysis
    --android-lint-only    Run only Android Lint analysis
    --changed-files        Analyze only changed files
    --fail-on-issues       Exit with error code if issues found
    --verbose              Verbose output
    --output-format FORMAT Output format (html, json, both)
    --help                 Show this help message

Examples:
    $0                     # Run all analyses
    $0 --detekt-only       # Run only Detekt
    $0 --changed-files     # Analyze only changed files
    $0 --fail-on-issues    # Fail if issues found

Configuration:
    Edit config/project.yml to customize analysis settings
EOF
}

# Main execution
main() {
    # Run analyses
    run_detekt
    run_ktlint
    run_android_lint
    run_sonar
    
    # Generate combined report
    generate_report
    
    # Print summary
    echo ""
    echo -e "${BLUE}📊 Static Analysis Summary${NC}"
    echo "=========================="
    echo -e "Total Issues: ${RED}$TOTAL_ISSUES${NC}"
    echo -e "Critical: ${RED}$CRITICAL_ISSUES${NC}"
    echo -e "Warnings: ${YELLOW}$WARNING_ISSUES${NC}"
    echo -e "Info: ${BLUE}$INFO_ISSUES${NC}"
    echo ""
    echo -e "Reports generated in: ${GREEN}$REPORTS_DIR${NC}"
    
    # Exit with error code if requested and issues found
    if [ "$FAIL_ON_ISSUES" = true ] && [ "$TOTAL_ISSUES" -gt 0 ]; then
        echo -e "${RED}❌ Analysis failed due to issues found${NC}"
        exit 1
    fi
    
    echo -e "${GREEN}✅ Static analysis completed successfully${NC}"
}

# Run main function
main "$@"
