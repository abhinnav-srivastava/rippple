# Setup script for Impact Analyzer (Windows PowerShell)
# This script sets up the environment for running impact analysis

Write-Host "🚗 Setting up Impact Analyzer for Android Automotive HMI..." -ForegroundColor Green

# Check if Python 3.9+ is available
function Test-Python {
    try {
        $pythonVersion = python --version 2>&1
        Write-Host "Found $pythonVersion" -ForegroundColor Yellow
        
        # Check if version is 3.9 or higher
        $version = python -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')"
        $versionParts = $version.Split('.')
        $major = [int]$versionParts[0]
        $minor = [int]$versionParts[1]
        
        if ($major -gt 3 -or ($major -eq 3 -and $minor -ge 9)) {
            Write-Host "✅ Python version is compatible" -ForegroundColor Green
            return $true
        } else {
            Write-Host "❌ Python 3.9+ is required. Found $version" -ForegroundColor Red
            return $false
        }
    } catch {
        Write-Host "❌ Python is not installed or not in PATH" -ForegroundColor Red
        return $false
    }
}

# Create virtual environment
function Setup-VirtualEnvironment {
    Write-Host "📦 Setting up virtual environment..." -ForegroundColor Yellow
    
    if (-not (Test-Path ".venv")) {
        python -m venv .venv
        Write-Host "✅ Virtual environment created" -ForegroundColor Green
    } else {
        Write-Host "✅ Virtual environment already exists" -ForegroundColor Green
    }
    
    # Activate virtual environment
    & ".venv\Scripts\Activate.ps1"
    
    # Upgrade pip
    python -m pip install --upgrade pip
    
    Write-Host "✅ Virtual environment activated" -ForegroundColor Green
}

# Install dependencies
function Install-Dependencies {
    Write-Host "📚 Installing dependencies..." -ForegroundColor Yellow
    
    if (Test-Path "requirements.txt") {
        pip install -r requirements.txt
        Write-Host "✅ Dependencies installed successfully" -ForegroundColor Green
    } else {
        Write-Host "❌ requirements.txt not found" -ForegroundColor Red
        exit 1
    }
}

# Create necessary directories
function New-Directories {
    Write-Host "📁 Creating necessary directories..." -ForegroundColor Yellow
    
    New-Item -ItemType Directory -Force -Path "reports" | Out-Null
    New-Item -ItemType Directory -Force -Path "logs" | Out-Null
    New-Item -ItemType Directory -Force -Path "config" | Out-Null
    
    Write-Host "✅ Directories created" -ForegroundColor Green
}

# Setup Git hooks
function Setup-GitHooks {
    Write-Host "🪝 Setting up Git hooks..." -ForegroundColor Yellow
    
    if (Test-Path ".git") {
        # Create pre-commit hook
        $preCommitHook = @"
#!/bin/bash
echo "🔍 Running impact analysis on staged changes..."

# Activate virtual environment if it exists
if [ -f ".venv/Scripts/activate" ]; then
    source .venv/Scripts/activate
fi

# Run impact analysis on staged changes
python cli/impact_analyzer.py analyze-staged --format markdown --output-dir reports

# Check for critical issues
CRITICAL_COUNT=`python -c "
import json
try:
    with open('reports/latest_report.json', 'r') as f:
        data = json.load(f)
        print(data['summary']['critical_issues'])
except:
    print('0')
" 2>/dev/null`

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
"@
        
        $preCommitHook | Out-File -FilePath ".git\hooks\pre-commit" -Encoding UTF8
        Write-Host "✅ Pre-commit hook installed" -ForegroundColor Green
    } else {
        Write-Host "⚠️  Not in a Git repository, skipping Git hooks setup" -ForegroundColor Yellow
    }
}

# Create configuration template
function Test-Configuration {
    Write-Host "⚙️  Checking configuration..." -ForegroundColor Yellow
    
    if (-not (Test-Path "config/project_config.json")) {
        Write-Host "❌ Project configuration not found. Please ensure config/project_config.json exists." -ForegroundColor Red
        Write-Host "You can use the provided template and customize it for your project." -ForegroundColor Yellow
        exit 1
    } else {
        Write-Host "✅ Project configuration found" -ForegroundColor Green
    }
}

# Test installation
function Test-Installation {
    Write-Host "🧪 Testing installation..." -ForegroundColor Yellow
    
    # Activate virtual environment
    & ".venv\Scripts\Activate.ps1"
    
    # Test import
    try {
        python -c "import sys; sys.path.insert(0, 'src'); from core.analyzer import ImpactAnalyzer; print('✅ Core modules imported successfully')"
        Write-Host "✅ Installation test passed" -ForegroundColor Green
    } catch {
        Write-Host "❌ Installation test failed" -ForegroundColor Red
        exit 1
    }
}

# Create convenience scripts
function New-ConvenienceScripts {
    Write-Host "📝 Creating convenience scripts..." -ForegroundColor Yellow
    
    # Create analyze.ps1 script
    $analyzeScript = @"
# Convenience script to run impact analysis

# Activate virtual environment if it exists
if (Test-Path ".venv\Scripts\Activate.ps1") {
    & ".venv\Scripts\Activate.ps1"
}

# Run impact analysis with provided arguments
python cli/impact_analyzer.py @args
"@
    
    $analyzeScript | Out-File -FilePath "analyze.ps1" -Encoding UTF8
    
    # Create quick-analyze.ps1 script
    $quickAnalyzeScript = @"
# Quick impact analysis on recent changes

# Activate virtual environment if it exists
if (Test-Path ".venv\Scripts\Activate.ps1") {
    & ".venv\Scripts\Activate.ps1"
}

# Run analysis on last commit
python cli/impact_analyzer.py analyze --format html --output-dir reports

# Open report in browser
if (Test-Path "reports\latest_report.html") {
    Start-Process "reports\latest_report.html"
} else {
    Write-Host "Report generated: reports\latest_report.html" -ForegroundColor Yellow
}
"@
    
    $quickAnalyzeScript | Out-File -FilePath "quick-analyze.ps1" -Encoding UTF8
    
    Write-Host "✅ Convenience scripts created" -ForegroundColor Green
}

# Main setup function
function Start-Setup {
    Write-Host "Starting Impact Analyzer setup..." -ForegroundColor Green
    Write-Host "==================================" -ForegroundColor Green
    
    # Check Python
    if (-not (Test-Python)) {
        Write-Host "Please install Python 3.9+ and try again" -ForegroundColor Red
        exit 1
    }
    
    # Setup steps
    Setup-VirtualEnvironment
    Install-Dependencies
    New-Directories
    Test-Configuration
    Setup-GitHooks
    New-ConvenienceScripts
    Test-Installation
    
    Write-Host ""
    Write-Host "🎉 Setup completed successfully!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Usage:" -ForegroundColor Yellow
    Write-Host "  .\analyze.ps1 analyze                    # Analyze recent changes"
    Write-Host "  .\analyze.ps1 analyze-staged            # Analyze staged changes"
    Write-Host "  .\quick-analyze.ps1                     # Quick analysis and open report"
    Write-Host "  .\analyze.ps1 analyze-file <file>       # Analyze specific file"
    Write-Host ""
    Write-Host "Configuration:" -ForegroundColor Yellow
    Write-Host "  Edit config/project_config.json to customize for your project"
    Write-Host ""
    Write-Host "Reports:" -ForegroundColor Yellow
    Write-Host "  HTML reports: reports\latest_report.html"
    Write-Host "  JSON reports: reports\latest_report.json"
    Write-Host "  Markdown reports: reports\latest_report.md"
    Write-Host ""
}

# Run main setup
Start-Setup
