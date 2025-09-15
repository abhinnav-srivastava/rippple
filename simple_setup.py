#!/usr/bin/env python3
"""
Simple Setup Script for Code-Level Impact Analyzer

This script sets up the code-level dependency analysis tool.
"""

import os
import sys
import subprocess
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 7):
        print("❌ Python 3.7+ is required. Found Python {}.{}".format(version.major, version.minor))
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} is compatible")
    return True

def create_directories():
    """Create necessary directories"""
    directories = ['reports', 'logs', 'config']
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created directory: {directory}")

def install_dependencies():
    """Install required dependencies"""
    try:
        print("📦 Installing dependencies...")
        subprocess.run([sys.executable, '-m', 'pip', 'install', '--upgrade', 'pip'], check=True)
        print("✅ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        return False

def create_example_config():
    """Create example configuration"""
    config_content = """{
  "analysis": {
    "max_chain_depth": 10,
    "confidence_threshold": 0.5,
    "exclude_patterns": [
      "**/test/**",
      "**/*Test.kt",
      "**/build/**"
    ]
  },
  "reporting": {
    "formats": ["html", "json", "text"],
    "include_code_snippets": true,
    "max_chains_displayed": 10
  }
}"""
    
    config_file = Path("config/analysis_config.json")
    if not config_file.exists():
        config_file.write_text(config_content)
        print("✅ Created example configuration: config/analysis_config.json")
    else:
        print("✅ Configuration file already exists")

def create_convenience_scripts():
    """Create convenience scripts"""
    
    # Python script for easy analysis
    script_content = """#!/usr/bin/env python3
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from cli.code_impact_analyzer import CodeImpactAnalyzerCLI

def main():
    cli = CodeImpactAnalyzerCLI()
    
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python analyze.py app <app_path>           # Analyze app dependencies")
        print("  python analyze.py changes                  # Analyze recent changes")
        print("  python analyze.py staged                   # Analyze staged changes")
        print("  python analyze.py file <file_path>         # Analyze specific file")
        return
    
    command = sys.argv[1]
    
    try:
        if command == "app" and len(sys.argv) > 2:
            cli.analyze_app(sys.argv[2])
        elif command == "changes":
            cli.analyze_changes()
        elif command == "staged":
            cli.analyze_staged_changes()
        elif command == "file" and len(sys.argv) > 2:
            cli.analyze_file(sys.argv[2])
        else:
            print("Invalid command or missing arguments")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
"""
    
    script_file = Path("analyze.py")
    script_file.write_text(script_content)
    print("✅ Created convenience script: analyze.py")

def test_installation():
    """Test the installation"""
    try:
        print("🧪 Testing installation...")
        
        # Test import
        sys.path.insert(0, str(Path("src")))
        from core.code_dependency_analyzer import CodeImpactAnalyzer
        print("✅ Core modules imported successfully")
        
        return True
    except Exception as e:
        print(f"❌ Installation test failed: {e}")
        return False

def main():
    """Main setup function"""
    print("🚗 Setting up Code-Level Impact Analyzer...")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Create directories
    create_directories()
    
    # Install dependencies
    if not install_dependencies():
        sys.exit(1)
    
    # Create configuration
    create_example_config()
    
    # Create convenience scripts
    create_convenience_scripts()
    
    # Test installation
    if not test_installation():
        sys.exit(1)
    
    print("\n" + "=" * 50)
    print("🎉 Setup completed successfully!")
    print("\nUsage:")
    print("  python analyze.py app apps/navigation        # Analyze app dependencies")
    print("  python analyze.py changes                     # Analyze recent changes")
    print("  python analyze.py staged                      # Analyze staged changes")
    print("  python analyze.py file path/to/file.kt        # Analyze specific file")
    print("\nReports will be generated in the 'reports/' directory")
    print("=" * 50)

if __name__ == "__main__":
    main()
