#!/usr/bin/env python3
"""
Setup script for Impact Analyzer

This script installs the Impact Analyzer as a Python package
and sets up the development environment.
"""

from setuptools import setup, find_packages
import os

# Read the contents of README file
this_directory = os.path.abspath(os.path.dirname(__file__))
with open(os.path.join(this_directory, 'README.md'), encoding='utf-8') as f:
    long_description = f.read()

# Read requirements
with open(os.path.join(this_directory, 'requirements.txt'), encoding='utf-8') as f:
    requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]

setup(
    name="impact-analyzer",
    version="1.0.0",
    author="Impact Analyzer Team",
    author_email="impact-analyzer@example.com",
    description="Impact analysis tool for Android Automotive HMI projects",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/your-org/impact-analyzer",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Software Development :: Quality Assurance",
        "Topic :: Software Development :: Testing",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    python_requires=">=3.9",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=6.0.0",
            "pytest-cov>=2.12.0",
            "black>=21.0.0",
            "flake8>=3.9.0",
            "mypy>=0.910",
        ],
        "security": [
            "safety>=1.10.0",
            "bandit>=1.7.0",
        ],
        "performance": [
            "memory-profiler>=0.60.0",
            "psutil>=5.8.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "impact-analyzer=cli.impact_analyzer:main",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["config/*.json", "docs/*.md", "scripts/*.sh", "scripts/*.ps1"],
    },
    project_urls={
        "Bug Reports": "https://github.com/your-org/impact-analyzer/issues",
        "Source": "https://github.com/your-org/impact-analyzer",
        "Documentation": "https://github.com/your-org/impact-analyzer/blob/main/docs/",
    },
)
