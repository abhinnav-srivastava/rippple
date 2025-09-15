"""
Base analyzer interface.

This module defines the abstract base class that all analysis techniques must implement.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any
from pathlib import Path

from ..models.analysis_result import AnalysisResult
from ..models.project_config import TechniqueConfig


class BaseAnalyzer(ABC):
    """
    Abstract base class for all analysis techniques.
    
    This class defines the interface that all analyzers must implement,
    ensuring consistency across different analysis techniques.
    """
    
    def __init__(self, config: TechniqueConfig):
        """
        Initialize the analyzer with configuration.
        
        Args:
            config: Configuration for this analysis technique
        """
        self.config = config
        self.name = self.__class__.__name__.replace("Analyzer", "").lower()
    
    @abstractmethod
    def analyze(self, target_files: List[Path]) -> AnalysisResult:
        """
        Analyze the target files and return results.
        
        Args:
            target_files: List of files to analyze
            
        Returns:
            AnalysisResult containing the findings and metadata
        """
        pass
    
    @abstractmethod
    def get_supported_file_extensions(self) -> List[str]:
        """
        Get the file extensions supported by this analyzer.
        
        Returns:
            List of supported file extensions (e.g., ['.kt', '.java'])
        """
        pass
    
    def is_enabled(self) -> bool:
        """
        Check if this analyzer is enabled.
        
        Returns:
            True if the analyzer is enabled, False otherwise
        """
        return self.config.enabled
    
    def get_confidence_weight(self) -> float:
        """
        Get the confidence weight for this analyzer.
        
        Returns:
            Confidence weight between 0.0 and 1.0
        """
        return self.config.confidence_weight
    
    def get_timeout(self) -> int:
        """
        Get the timeout for this analyzer.
        
        Returns:
            Timeout in seconds
        """
        return self.config.timeout_seconds
    
    def get_max_files(self) -> int:
        """
        Get the maximum number of files this analyzer should process.
        
        Returns:
            Maximum number of files
        """
        return self.config.max_files
    
    def get_custom_param(self, key: str, default: Any = None) -> Any:
        """
        Get a custom parameter from the configuration.
        
        Args:
            key: Parameter key
            default: Default value if key not found
            
        Returns:
            Parameter value or default
        """
        return self.config.custom_params.get(key, default)
    
    def __str__(self) -> str:
        """String representation of the analyzer."""
        return f"{self.__class__.__name__}(enabled={self.is_enabled()})"
    
    def __repr__(self) -> str:
        """Detailed string representation of the analyzer."""
        return (f"{self.__class__.__name__}("
                f"enabled={self.is_enabled()}, "
                f"confidence_weight={self.get_confidence_weight()}, "
                f"timeout={self.get_timeout()})")
