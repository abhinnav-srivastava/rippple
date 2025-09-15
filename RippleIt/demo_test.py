#!/usr/bin/env python3
"""
Demo script to test RippleIt on the demo project
"""

import sys
import os
from pathlib import Path

# Add the current directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

from rippleit.cli.main import main

if __name__ == "__main__":
    # Set demo project path
    demo_project = Path(__file__).parent.parent / "demo_project"
    
    # Set command line arguments for demo
    sys.argv = [
        "demo_test.py",
        "--project", str(demo_project),
        "--uncommitted",
        "--format", "html",
        "--output", "demo_reports",
        "--verbose"
    ]
    
    print("🚀 Running RippleIt Demo on Kotlin Project")
    print(f"📁 Project: {demo_project}")
    print("=" * 60)
    
    try:
        main()
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()
