#!/bin/bash

# Comprehensive Impact Analysis Script for Kotlin HMI Apps
# Integrates Inga, PSI analysis, and custom dependency tracking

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
INGA_ENABLED=true
PSI_ENABLED=true
CALL_GRAPH_ENABLED=true
FAIL_ON_CRITICAL=false
VERBOSE=false
OUTPUT_FORMAT="html"
MAX_DEPTH=15
CONFIDENCE_THRESHOLD=0.6

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --diff)
            GIT_DIFF="$2"
            shift 2
            ;;
        --from)
            FROM_COMMIT="$2"
            shift 2
            ;;
        --to)
            TO_COMMIT="$2"
            shift 2
            ;;
        --staged)
            STAGED_ONLY=true
            shift
            ;;
        --app)
            APP_PATH="$2"
            shift 2
            ;;
        --ingra-only)
            INGA_ENABLED=true
            PSI_ENABLED=false
            CALL_GRAPH_ENABLED=false
            shift
            ;;
        --psi-only)
            INGA_ENABLED=false
            PSI_ENABLED=true
            CALL_GRAPH_ENABLED=false
            shift
            ;;
        --max-depth)
            MAX_DEPTH="$2"
            shift 2
            ;;
        --confidence-threshold)
            CONFIDENCE_THRESHOLD="$2"
            shift 2
            ;;
        --fail-on-critical)
            FAIL_ON_CRITICAL=true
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
    INGA_ENABLED=$(yq eval '.impact_analysis.inga.enabled // true' "$CONFIG_DIR/project.yml")
    PSI_ENABLED=$(yq eval '.impact_analysis.psi_analysis.enabled // true' "$CONFIG_DIR/project.yml")
    MAX_DEPTH=$(yq eval '.impact_analysis.psi_analysis.max_depth // 15' "$CONFIG_DIR/project.yml")
    CONFIDENCE_THRESHOLD=$(yq eval '.impact_analysis.psi_analysis.confidence_threshold // 0.6' "$CONFIG_DIR/project.yml")
fi

echo -e "${BLUE}🔍 Starting Comprehensive Impact Analysis${NC}"
echo "=============================================="

# Initialize counters
TOTAL_CHANGES=0
TOTAL_IMPACTED=0
CRITICAL_IMPACTS=0
HIGH_IMPACTS=0
MEDIUM_IMPACTS=0
LOW_IMPACTS=0

# Function to get git diff
get_git_diff() {
    if [ -n "$GIT_DIFF" ]; then
        echo "$GIT_DIFF"
    elif [ -n "$FROM_COMMIT" ] && [ -n "$TO_COMMIT" ]; then
        git diff --unified=0 "$FROM_COMMIT" "$TO_COMMIT"
    elif [ "$STAGED_ONLY" = true ]; then
        git diff --cached --unified=0
    else
        git diff --unified=0 HEAD~1 HEAD
    fi
}

# Function to run Inga analysis
run_inga() {
    if [ "$INGA_ENABLED" = true ]; then
        echo -e "${YELLOW}🔍 Running Inga impact analysis...${NC}"
        
        # Check if Inga is available
        if ! command -v inga &> /dev/null; then
            echo -e "${YELLOW}⚠️  Inga not found, installing...${NC}"
            # Install Inga (simplified - in real implementation, would use proper installation)
            curl -sSL https://github.com/seachicken/inga/releases/latest/download/inga-linux-amd64 -o "$TEMP_DIR/inga"
            chmod +x "$TEMP_DIR/inga"
            export PATH="$TEMP_DIR:$PATH"
        fi
        
        # Get git diff
        GIT_DIFF_CONTENT=$(get_git_diff)
        
        # Run Inga analysis
        if [ -n "$GIT_DIFF_CONTENT" ]; then
            echo "$GIT_DIFF_CONTENT" | inga --diff - --output-format json > "$REPORTS_DIR/inga-report.json"
            echo "$GIT_DIFF_CONTENT" | inga --diff - --output-format html > "$REPORTS_DIR/inga-report.html"
            
            # Parse Inga results
            if [ -f "$REPORTS_DIR/inga-report.json" ]; then
                INGA_CHANGES=$(jq -r '.changes | length' "$REPORTS_DIR/inga-report.json" 2>/dev/null || echo "0")
                INGA_IMPACTED=$(jq -r '.impacted | length' "$REPORTS_DIR/inga-report.json" 2>/dev/null || echo "0")
                
                TOTAL_CHANGES=$((TOTAL_CHANGES + INGA_CHANGES))
                TOTAL_IMPACTED=$((TOTAL_IMPACTED + INGA_IMPACTED))
                
                echo -e "${GREEN}✅ Inga completed: $INGA_CHANGES changes, $INGA_IMPACTED impacted${NC}"
            fi
        else
            echo -e "${YELLOW}ℹ️  No git diff available, skipping Inga${NC}"
        fi
    fi
}

# Function to run PSI-based analysis
run_psi_analysis() {
    if [ "$PSI_ENABLED" = true ]; then
        echo -e "${YELLOW}🔍 Running PSI-based impact analysis...${NC}"
        
        # Check if Kotlin PSI analyzer is available
        if [ -f "$PROJECT_ROOT/kotlin-psi-analyzer/build/libs/kotlin-psi-analyzer.jar" ]; then
            # Get changed files
            CHANGED_FILES=$(get_changed_files)
            
            if [ -n "$CHANGED_FILES" ]; then
                # Run PSI analysis
                java -jar "$PROJECT_ROOT/kotlin-psi-analyzer/build/libs/kotlin-psi-analyzer.jar" \
                    analyze-changes \
                    --from "$FROM_COMMIT" \
                    --to "$TO_COMMIT" \
                    --format json \
                    --output-dir "$REPORTS_DIR"
                
                # Parse PSI results
                if [ -f "$REPORTS_DIR/impact_analysis_*.json" ]; then
                    PSI_FILE=$(ls "$REPORTS_DIR"/impact_analysis_*.json | head -1)
                    PSI_CHANGES=$(jq -r '.summary.total_changes // 0' "$PSI_FILE" 2>/dev/null || echo "0")
                    PSI_IMPACTED=$(jq -r '.summary.total_affected_elements // 0' "$PSI_FILE" 2>/dev/null || echo "0")
                    PSI_CRITICAL=$(jq -r '.summary.critical_issues // 0' "$PSI_FILE" 2>/dev/null || echo "0")
                    
                    TOTAL_CHANGES=$((TOTAL_CHANGES + PSI_CHANGES))
                    TOTAL_IMPACTED=$((TOTAL_IMPACTED + PSI_IMPACTED))
                    CRITICAL_IMPACTS=$((CRITICAL_IMPACTS + PSI_CRITICAL))
                    
                    echo -e "${GREEN}✅ PSI analysis completed: $PSI_CHANGES changes, $PSI_IMPACTED impacted, $PSI_CRITICAL critical${NC}"
                fi
            else
                echo -e "${YELLOW}ℹ️  No Kotlin files changed, skipping PSI analysis${NC}"
            fi
        else
            echo -e "${YELLOW}⚠️  Kotlin PSI analyzer not found, building...${NC}"
            cd "$PROJECT_ROOT/kotlin-psi-analyzer"
            ./gradlew build
            cd "$PROJECT_ROOT"
            
            # Retry PSI analysis
            run_psi_analysis
        fi
    fi
}

# Function to run call graph analysis
run_call_graph_analysis() {
    if [ "$CALL_GRAPH_ENABLED" = true ]; then
        echo -e "${YELLOW}🔍 Running call graph analysis...${NC}"
        
        # Check if call graph tool is available
        if [ -f "$PROJECT_ROOT/call-graph-analyzer/build/libs/call-graph-analyzer.jar" ]; then
            # Get changed files
            CHANGED_FILES=$(get_changed_files)
            
            if [ -n "$CHANGED_FILES" ]; then
                # Run call graph analysis
                java -jar "$PROJECT_ROOT/call-graph-analyzer/build/libs/call-graph-analyzer.jar" \
                    analyze \
                    --files "$CHANGED_FILES" \
                    --max-depth "$MAX_DEPTH" \
                    --confidence-threshold "$CONFIDENCE_THRESHOLD" \
                    --output "$REPORTS_DIR/call-graph-report.json"
                
                # Parse call graph results
                if [ -f "$REPORTS_DIR/call-graph-report.json" ]; then
                    CG_CHANGES=$(jq -r '.summary.total_changes // 0' "$REPORTS_DIR/call-graph-report.json" 2>/dev/null || echo "0")
                    CG_IMPACTED=$(jq -r '.summary.total_impacted // 0' "$REPORTS_DIR/call-graph-report.json" 2>/dev/null || echo "0")
                    CG_CRITICAL=$(jq -r '.summary.critical_paths // 0' "$REPORTS_DIR/call-graph-report.json" 2>/dev/null || echo "0")
                    
                    TOTAL_CHANGES=$((TOTAL_CHANGES + CG_CHANGES))
                    TOTAL_IMPACTED=$((TOTAL_IMPACTED + CG_IMPACTED))
                    CRITICAL_IMPACTS=$((CRITICAL_IMPACTS + CG_CRITICAL))
                    
                    echo -e "${GREEN}✅ Call graph analysis completed: $CG_CHANGES changes, $CG_IMPACTED impacted, $CG_CRITICAL critical paths${NC}"
                fi
            else
                echo -e "${YELLOW}ℹ️  No relevant files changed, skipping call graph analysis${NC}"
            fi
        else
            echo -e "${YELLOW}⚠️  Call graph analyzer not found, using simplified analysis${NC}"
            run_simplified_analysis
        fi
    fi
}

# Function to get changed files
get_changed_files() {
    if [ -n "$FROM_COMMIT" ] && [ -n "$TO_COMMIT" ]; then
        git diff --name-only "$FROM_COMMIT" "$TO_COMMIT" | grep -E '\.(kt|java)$'
    elif [ "$STAGED_ONLY" = true ]; then
        git diff --cached --name-only | grep -E '\.(kt|java)$'
    else
        git diff --name-only HEAD~1 HEAD | grep -E '\.(kt|java)$'
    fi
}

# Function to run simplified analysis (fallback)
run_simplified_analysis() {
    echo -e "${YELLOW}🔍 Running simplified text-based analysis...${NC}"
    
    # Get changed files
    CHANGED_FILES=$(get_changed_files)
    
    if [ -n "$CHANGED_FILES" ]; then
        # Simple text-based impact analysis
        echo "$CHANGED_FILES" | while read -r file; do
            if [ -f "$file" ]; then
                # Extract class and method names from changed files
                grep -oE "(class|fun|val|var)\s+\w+" "$file" | while read -r element; do
                    element_name=$(echo "$element" | awk '{print $2}')
                    element_type=$(echo "$element" | awk '{print $1}')
                    
                    # Search for references to this element
                    references=$(grep -r "$element_name" . --include="*.kt" --include="*.java" | wc -l)
                    
                    if [ "$references" -gt 1 ]; then
                        echo "IMPACT: $element_type $element_name has $references references"
                    fi
                done
            fi
        done > "$REPORTS_DIR/simplified-analysis.txt"
        
        SIMPLIFIED_IMPACTS=$(wc -l < "$REPORTS_DIR/simplified-analysis.txt" 2>/dev/null || echo "0")
        TOTAL_IMPACTED=$((TOTAL_IMPACTED + SIMPLIFIED_IMPACTS))
        
        echo -e "${GREEN}✅ Simplified analysis completed: $SIMPLIFIED_IMPACTS impacts found${NC}"
    else
        echo -e "${YELLOW}ℹ️  No files changed, skipping analysis${NC}"
    fi
}

# Function to generate combined impact report
generate_impact_report() {
    echo -e "${YELLOW}📊 Generating combined impact report...${NC}"
    
    # Create combined HTML report
    cat > "$REPORTS_DIR/impact-analysis-report.html" << EOF
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Impact Analysis Report</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; }
        .header { background: #f4f4f4; padding: 20px; border-radius: 5px; }
        .summary { display: flex; gap: 20px; margin: 20px 0; }
        .summary-card { background: #e9ecef; padding: 15px; border-radius: 5px; text-align: center; }
        .critical { background: #f8d7da; color: #721c24; }
        .high { background: #fff3cd; color: #856404; }
        .medium { background: #d1ecf1; color: #0c5460; }
        .low { background: #d4edda; color: #155724; }
        .section { margin: 20px 0; }
        h2 { color: #333; border-bottom: 2px solid #007bff; padding-bottom: 5px; }
        .impact-chain { background: #f8f9fa; padding: 10px; margin: 5px 0; border-left: 4px solid #007bff; }
        .risk-critical { border-left-color: #dc3545; }
        .risk-high { border-left-color: #fd7e14; }
        .risk-medium { border-left-color: #ffc107; }
        .risk-low { border-left-color: #28a745; }
    </style>
</head>
<body>
    <div class="header">
        <h1>🔍 Impact Analysis Report</h1>
        <p>Generated: $(date)</p>
        <p>Analysis Range: ${FROM_COMMIT:-HEAD~1} → ${TO_COMMIT:-HEAD}</p>
    </div>
    
    <div class="summary">
        <div class="summary-card">
            <h3>Total Changes</h3>
            <div style="font-size: 2em; font-weight: bold;">$TOTAL_CHANGES</div>
        </div>
        <div class="summary-card">
            <h3>Total Impacted</h3>
            <div style="font-size: 2em; font-weight: bold;">$TOTAL_IMPACTED</div>
        </div>
        <div class="summary-card critical">
            <h3>Critical Impacts</h3>
            <div style="font-size: 2em; font-weight: bold;">$CRITICAL_IMPACTS</div>
        </div>
        <div class="summary-card high">
            <h3>High Impacts</h3>
            <div style="font-size: 2em; font-weight: bold;">$HIGH_IMPACTS</div>
        </div>
    </div>
    
    <div class="section">
        <h2>📋 Available Reports</h2>
        <ul>
EOF

    # Add links to individual reports
    [ -f "$REPORTS_DIR/inga-report.html" ] && echo '            <li><a href="inga-report.html">Inga Impact Report</a></li>' >> "$REPORTS_DIR/impact-analysis-report.html"
    [ -f "$REPORTS_DIR/call-graph-report.json" ] && echo '            <li><a href="call-graph-report.json">Call Graph Report (JSON)</a></li>' >> "$REPORTS_DIR/impact-analysis-report.html"
    [ -f "$REPORTS_DIR/simplified-analysis.txt" ] && echo '            <li><a href="simplified-analysis.txt">Simplified Analysis (Text)</a></li>' >> "$REPORTS_DIR/impact-analysis-report.html"
    
    cat >> "$REPORTS_DIR/impact-analysis-report.html" << EOF
        </ul>
    </div>
    
    <div class="section">
        <h2>📊 Summary</h2>
        <p>Total changes analyzed: <strong>$TOTAL_CHANGES</strong></p>
        <p>Total impacted elements: <strong>$TOTAL_IMPACTED</strong></p>
        <p>Critical impacts: <strong style="color: #721c24;">$CRITICAL_IMPACTS</strong></p>
        <p>High impacts: <strong style="color: #856404;">$HIGH_IMPACTS</strong></p>
        <p>Medium impacts: <strong style="color: #0c5460;">$MEDIUM_IMPACTS</strong></p>
        <p>Low impacts: <strong style="color: #155724;">$LOW_IMPACTS</strong></p>
    </div>
    
    <div class="section">
        <h2>⚠️ Recommendations</h2>
EOF

    # Add recommendations based on results
    if [ "$CRITICAL_IMPACTS" -gt 0 ]; then
        cat >> "$REPORTS_DIR/impact-analysis-report.html" << EOF
        <div class="impact-chain risk-critical">
            <strong>CRITICAL IMPACTS DETECTED!</strong><br>
            • Run full test suite before merging<br>
            • Notify all affected teams<br>
            • Consider backward compatibility<br>
            • Review all critical paths
        </div>
EOF
    fi
    
    if [ "$HIGH_IMPACTS" -gt 0 ]; then
        cat >> "$REPORTS_DIR/impact-analysis-report.html" << EOF
        <div class="impact-chain risk-high">
            <strong>HIGH IMPACTS DETECTED</strong><br>
            • Run relevant test suites<br>
            • Notify affected teams<br>
            • Review impact chains
        </div>
EOF
    fi
    
    cat >> "$REPORTS_DIR/impact-analysis-report.html" << EOF
    </div>
</body>
</html>
EOF

    # Create JSON report for CI integration
    cat > "$REPORTS_DIR/impact-analysis-summary.json" << EOF
{
  "timestamp": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
  "analysis_range": {
    "from": "${FROM_COMMIT:-HEAD~1}",
    "to": "${TO_COMMIT:-HEAD}"
  },
  "summary": {
    "total_changes": $TOTAL_CHANGES,
    "total_impacted": $TOTAL_IMPACTED,
    "critical_impacts": $CRITICAL_IMPACTS,
    "high_impacts": $HIGH_IMPACTS,
    "medium_impacts": $MEDIUM_IMPACTS,
    "low_impacts": $LOW_IMPACTS
  },
  "tools": {
    "inga": {
      "enabled": $INGA_ENABLED,
      "report": "$REPORTS_DIR/inga-report.html"
    },
    "psi_analysis": {
      "enabled": $PSI_ENABLED,
      "max_depth": $MAX_DEPTH,
      "confidence_threshold": $CONFIDENCE_THRESHOLD
    },
    "call_graph": {
      "enabled": $CALL_GRAPH_ENABLED,
      "report": "$REPORTS_DIR/call-graph-report.json"
    }
  },
  "recommendations": {
    "run_tests": $([ "$CRITICAL_IMPACTS" -gt 0 ] && echo "true" || echo "false"),
    "notify_teams": $([ "$CRITICAL_IMPACTS" -gt 0 ] && echo "true" || echo "false"),
    "review_critical_paths": $([ "$CRITICAL_IMPACTS" -gt 0 ] && echo "true" || echo "false")
  }
}
EOF

    echo -e "${GREEN}✅ Combined impact report generated: $REPORTS_DIR/impact-analysis-report.html${NC}"
}

# Function to show help
show_help() {
    cat << EOF
Comprehensive Impact Analysis Script for Kotlin HMI Apps

Usage: $0 [OPTIONS]

Options:
    --diff DIFF            Use provided git diff
    --from COMMIT          Starting commit
    --to COMMIT            Ending commit
    --staged               Analyze staged changes only
    --app PATH             Analyze specific app only
    --ingra-only           Run only Inga analysis
    --psi-only             Run only PSI analysis
    --max-depth N          Maximum dependency chain depth (default: 15)
    --confidence-threshold N Confidence threshold (default: 0.6)
    --fail-on-critical     Exit with error code if critical impacts found
    --verbose              Verbose output
    --output-format FORMAT Output format (html, json, both)
    --help                 Show this help message

Examples:
    $0                     # Analyze recent changes
    $0 --from HEAD~1 --to HEAD  # Analyze specific range
    $0 --staged            # Analyze staged changes
    $0 --app apps/navigation    # Analyze specific app
    $0 --fail-on-critical  # Fail if critical impacts found

Configuration:
    Edit config/project.yml to customize analysis settings
EOF
}

# Main execution
main() {
    # Run analyses
    run_inga
    run_psi_analysis
    run_call_graph_analysis
    
    # Generate combined report
    generate_impact_report
    
    # Print summary
    echo ""
    echo -e "${BLUE}📊 Impact Analysis Summary${NC}"
    echo "============================"
    echo -e "Total Changes: ${BLUE}$TOTAL_CHANGES${NC}"
    echo -e "Total Impacted: ${BLUE}$TOTAL_IMPACTED${NC}"
    echo -e "Critical Impacts: ${RED}$CRITICAL_IMPACTS${NC}"
    echo -e "High Impacts: ${YELLOW}$HIGH_IMPACTS${NC}"
    echo -e "Medium Impacts: ${BLUE}$MEDIUM_IMPACTS${NC}"
    echo -e "Low Impacts: ${GREEN}$LOW_IMPACTS${NC}"
    echo ""
    echo -e "Reports generated in: ${GREEN}$REPORTS_DIR${NC}"
    
    # Exit with error code if requested and critical impacts found
    if [ "$FAIL_ON_CRITICAL" = true ] && [ "$CRITICAL_IMPACTS" -gt 0 ]; then
        echo -e "${RED}❌ Analysis failed due to critical impacts found${NC}"
        exit 1
    fi
    
    echo -e "${GREEN}✅ Impact analysis completed successfully${NC}"
}

# Run main function
main "$@"
