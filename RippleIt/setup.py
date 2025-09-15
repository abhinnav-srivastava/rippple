"""
Setup script for RippleIt - Advanced Code Impact Analysis Tool.
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read the README file
readme_path = Path(__file__).parent / "README.md"
long_description = readme_path.read_text(encoding="utf-8") if readme_path.exists() else ""

# Read requirements
requirements_path = Path(__file__).parent / "requirements.txt"
requirements = []
if requirements_path.exists():
    requirements = requirements_path.read_text().strip().split('\n')
    requirements = [req.strip() for req in requirements if req.strip() and not req.startswith('#')]

setup(
    name="rippleit",
    version="1.0.0",
    author="RippleIt Team",
    author_email="team@rippleit.dev",
    description="Advanced Code Impact Analysis Tool",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/rippleit/rippleit",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Quality Assurance",
        "Topic :: Software Development :: Testing",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "rippleit=rippleit.cli.main:main",
        ],
    },
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
            "black>=22.0.0",
            "flake8>=5.0.0",
            "mypy>=1.0.0",
        ],
        "security": [
            "bandit>=1.7.0",
            "safety>=2.0.0",
        ],
        "performance": [
            "memory-profiler>=0.60.0",
            "line-profiler>=4.0.0",
        ],
    },
    keywords="code analysis, impact analysis, static analysis, kotlin, java, dependencies, ripple effect",
    project_urls={
        "Bug Reports": "https://github.com/rippleit/rippleit/issues",
        "Source": "https://github.com/rippleit/rippleit",
        "Documentation": "https://rippleit.readthedocs.io/",
    },
)


