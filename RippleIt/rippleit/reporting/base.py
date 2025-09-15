"""
Base reporter interface.

This module defines the abstract base class that all reporters must implement.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any

from ..models.analysis_result import AnalysisSummary
from ..core.analyzer import UnifiedAnalyzer


class BaseReporter(ABC):
    """
    Abstract base class for all report generators.
    
    This class defines the interface that all reporters must implement,
    ensuring consistency across different output formats.
    """
    
    @abstractmethod
    def generate_report(self, analyzer: UnifiedAnalyzer, summary: AnalysisSummary, 
                       output_path: str) -> None:
        """
        Generate a report from the analysis results.
        
        Args:
            analyzer: The unified analyzer instance
            summary: Analysis summary
            output_path: Path where the report should be saved
        """
        pass
    
    @abstractmethod
    def get_supported_formats(self) -> list:
        """
        Get the supported output formats for this reporter.
        
        Returns:
            List of supported format strings (e.g., ['html', 'json'])
        """
        pass
    
    def _format_file_path(self, file_path: str) -> str:
        """
        Format file path for display in reports.
        
        Args:
            file_path: Raw file path
            
        Returns:
            Formatted file path
        """
        # Convert absolute paths to relative paths for better readability
        if file_path.startswith('/'):
            # Unix-style absolute path
            return file_path
        elif len(file_path) > 2 and file_path[1] == ':':
            # Windows-style absolute path
            return file_path
        
        return file_path
    
    def _truncate_text(self, text: str, max_length: int = 100) -> str:
        """
        Truncate text to maximum length.
        
        Args:
            text: Text to truncate
            max_length: Maximum length
            
        Returns:
            Truncated text with ellipsis if needed
        """
        if len(text) <= max_length:
            return text
        
        return text[:max_length-3] + '...'
