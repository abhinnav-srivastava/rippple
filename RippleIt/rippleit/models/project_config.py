"""
Project configuration models for RippleIt.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Any


@dataclass
class TechniqueConfig:
    """Configuration for a specific analysis technique."""
    
    enabled: bool = True
    confidence_weight: float = 1.0
    parameters: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.parameters is None:
            self.parameters = {}


@dataclass
class AnalysisConfig:
    """Configuration for analysis techniques."""
    
    techniques: Dict[str, TechniqueConfig] = None
    parallel_execution: bool = True
    max_workers: int = 4
    timeout_seconds: int = 300
    
    def __post_init__(self):
        if self.techniques is None:
            self.techniques = {
                "text_grep": TechniqueConfig(confidence_weight=0.6),
                "python_dependency": TechniqueConfig(confidence_weight=0.85),
                "ast_psi": TechniqueConfig(confidence_weight=0.98),
                "k2_fir": TechniqueConfig(confidence_weight=0.99),
                "antlr": TechniqueConfig(confidence_weight=0.95),
                "inga": TechniqueConfig(confidence_weight=0.90),
                "depends_kotlin": TechniqueConfig(confidence_weight=0.97),
                "call_graph": TechniqueConfig(confidence_weight=0.92),
            }


@dataclass
class FileFilters:
    """File filtering configuration."""
    
    include_patterns: List[str] = None
    exclude_patterns: List[str] = None
    max_file_size_mb: int = 10
    supported_extensions: List[str] = None
    
    def __post_init__(self):
        if self.include_patterns is None:
            self.include_patterns = ["**/*.kt", "**/*.java", "**/*.py"]
        
        if self.exclude_patterns is None:
            self.exclude_patterns = [
                "**/build/**",
                "**/target/**",
                "**/node_modules/**",
                "**/.git/**",
                "**/venv/**",
                "**/__pycache__/**"
            ]
        
        if self.supported_extensions is None:
            self.supported_extensions = [".kt", ".java", ".py"]


@dataclass
class ProjectConfig:
    """Main project configuration."""
    
    project_root: Path
    file_filters: FileFilters = None
    analysis_config: AnalysisConfig = None
    output_dir: Path = None
    
    def __post_init__(self):
        if self.file_filters is None:
            self.file_filters = FileFilters()
        
        if self.analysis_config is None:
            self.analysis_config = AnalysisConfig()
        
        if self.output_dir is None:
            self.output_dir = self.project_root / "rippleit_reports"
        
        # Ensure project_root is a Path object
        if isinstance(self.project_root, str):
            self.project_root = Path(self.project_root)