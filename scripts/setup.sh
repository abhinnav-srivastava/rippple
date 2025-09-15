#!/bin/bash

# Setup script for Impact Analyzer
# This script sets up the environment for running impact analysis

set -e

echo "🚗 Setting up Impact Analyzer for Android Automotive HMI..."

# Check if Python 3.9+ is available
check_python() {
    if command -v python3 &> /dev/null; then
        PYTHON_VERSION=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
        echo "Found Python $PYTHON_VERSION"
        
        # Check if version is 3.9 or higher
        if python3 -c "import sys; exit(0 if sys.version_info >= (3, 9) else 1)"; then
            echo "✅ Python version is compatible"
            return 0
        else
            echo "❌ Python 3.9+ is required. Found $PYTHON_VERSION"
            return 1
        fi
    else
        echo "❌ Python 3 is not installed"
        return 1
    fi
}

# Create virtual environment
setup_venv() {
    echo "📦 Setting up virtual environment..."
    
    if [ ! -d ".venv" ]; then
        python3 -m venv .venv
        echo "✅ Virtual environment created"
    else
        echo "✅ Virtual environment already exists"
    fi
    
    # Activate virtual environment
    source .venv/bin/activate
    
    # Upgrade pip
    pip install --upgrade pip
    
    echo "✅ Virtual environment activated"
}

# Install dependencies
install_dependencies() {
    echo "📚 Installing dependencies..."
    
    if [ -f "requirements.txt" ]; then
        pip install -r requirements.txt
        echo "✅ Dependencies installed successfully"
    else
        echo "❌ requirements.txt not found"
        exit 1
    fi
}

# Create necessary directories
create_directories() {
    echo "📁 Creating necessary directories..."
    
    mkdir -p reports
    mkdir -p logs
    mkdir -p config
    
    echo "✅ Directories created"
}

# Setup Git hooks
setup_git_hooks() {
    echo "🪝 Setting up Git hooks..."
    
    if [ -d ".git" ]; then
        # Create pre-commit hook
        cat > .git/hooks/pre-commit << 'EOF'
#!/bin/bash
echo "🔍 Running impact analysis on staged changes..."

# Activate virtual environment if it exists
if [ -f ".venv/bin/activate" ]; then
    source .venv/bin/activate
fi

# Run impact analysis on staged changes
python cli/impact_analyzer.py analyze-staged --format markdown --output-dir reports

# Check for critical issues
CRITICAL_COUNT=$(python -c "
import json
try:
    with open('reports/latest_report.json', 'r') as f:
        data = json.load(f)
        print(data['summary']['critical_issues'])
except:
    print('0')
" 2>/dev/null)

if [ "$CRITICAL_COUNT" -gt 0 ]; then
    echo "⚠️  WARNING: $CRITICAL_COUNT critical issues detected!"
    echo "Please review the impact analysis report before committing."
    echo "Report available at: reports/latest_report.html"
    
    # Ask user if they want to continue
    read -p "Do you want to continue with the commit? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Commit cancelled."
        exit 1
    fi
fi

echo "✅ Impact analysis completed"
EOF
        
        chmod +x .git/hooks/pre-commit
        echo "✅ Pre-commit hook installed"
    else
        echo "⚠️  Not in a Git repository, skipping Git hooks setup"
    fi
}

# Create configuration template
create_config_template() {
    echo "⚙️  Creating configuration template..."
    
    if [ ! -f "config/project_config.json" ]; then
        echo "❌ Project configuration not found. Please ensure config/project_config.json exists."
        echo "You can use the provided template and customize it for your project."
        exit 1
    else
        echo "✅ Project configuration found"
    fi
}

# Test installation
test_installation() {
    echo "🧪 Testing installation..."
    
    # Activate virtual environment
    source .venv/bin/activate
    
    # Test import
    if python -c "import sys; sys.path.insert(0, 'src'); from core.analyzer import ImpactAnalyzer; print('✅ Core modules imported successfully')"; then
        echo "✅ Installation test passed"
    else
        echo "❌ Installation test failed"
        exit 1
    fi
}

# Create convenience scripts
create_convenience_scripts() {
    echo "📝 Creating convenience scripts..."
    
    # Create analyze.sh script
    cat > analyze.sh << 'EOF'
#!/bin/bash
# Convenience script to run impact analysis

# Activate virtual environment if it exists
if [ -f ".venv/bin/activate" ]; then
    source .venv/bin/activate
fi

# Run impact analysis with provided arguments
python cli/impact_analyzer.py "$@"
EOF
    
    chmod +x analyze.sh
    
    # Create quick-analyze.sh script
    cat > quick-analyze.sh << 'EOF'
#!/bin/bash
# Quick impact analysis on recent changes

# Activate virtual environment if it exists
if [ -f ".venv/bin/activate" ]; then
    source .venv/bin/activate
fi

# Run analysis on last commit
python cli/impact_analyzer.py analyze --format html --output-dir reports

# Open report in browser (if available)
if command -v xdg-open &> /dev/null; then
    xdg-open reports/latest_report.html
elif command -v open &> /dev/null; then
    open reports/latest_report.html
else
    echo "Report generated: reports/latest_report.html"
fi
EOF
    
    chmod +x quick-analyze.sh
    
    echo "✅ Convenience scripts created"
}

# Main setup function
main() {
    echo "Starting Impact Analyzer setup..."
    echo "=================================="
    
    # Check Python
    if ! check_python; then
        echo "Please install Python 3.9+ and try again"
        exit 1
    fi
    
    # Setup steps
    setup_venv
    install_dependencies
    create_directories
    create_config_template
    setup_git_hooks
    create_convenience_scripts
    test_installation
    
    echo ""
    echo "🎉 Setup completed successfully!"
    echo ""
    echo "Usage:"
    echo "  ./analyze.sh analyze                    # Analyze recent changes"
    echo "  ./analyze.sh analyze-staged            # Analyze staged changes"
    echo "  ./quick-analyze.sh                     # Quick analysis and open report"
    echo "  ./analyze.sh analyze-file <file>       # Analyze specific file"
    echo ""
    echo "Configuration:"
    echo "  Edit config/project_config.json to customize for your project"
    echo ""
    echo "Reports:"
    echo "  HTML reports: reports/latest_report.html"
    echo "  JSON reports: reports/latest_report.json"
    echo "  Markdown reports: reports/latest_report.md"
    echo ""
}

# Run main function
main "$@"
