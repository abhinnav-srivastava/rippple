"""
Text-based grep analyzer implementation.

This analyzer uses simple text patterns to find potential issues in code files.
It's fast but has lower accuracy compared to semantic analyzers.
"""

import re
import time
from pathlib import Path
from typing import List, Dict, Any

from .base import BaseAnalyzer
from ..models.analysis_result import AnalysisResult
from ..models.finding import FindingType, FindingSeverity


class TextGrepAnalyzer(BaseAnalyzer):
    """Text-based grep analyzer for finding patterns in code."""
    
    def __init__(self, config):
        super().__init__(config)
        self.patterns = self.get_custom_param('patterns', [
            'TODO', 'FIXME', 'XXX', 'HACK', 'BUG', 'WARNING'
        ])
        self.case_sensitive = self.get_custom_param('case_sensitive', False)
        self.max_matches_per_file = self.get_custom_param('max_matches_per_file', 50)
    
    def analyze(self, target_files: List[Path]) -> AnalysisResult:
        """Analyze files using text pattern matching."""
        start_time = time.time()
        issues = []
        files_analyzed = 0
        
        for file_path in target_files:
            if not self._should_analyze_file(file_path):
                continue
                
            try:
                file_issues = self._analyze_file(file_path)
                issues.extend(file_issues)
                files_analyzed += 1
                
                # Limit matches per file
                if len(file_issues) > self.max_matches_per_file:
                    issues = issues[:self.max_matches_per_file]
                    
            except Exception as e:
                # Log error but continue with other files
                print(f"Error analyzing {file_path}: {e}")
        
        execution_time = time.time() - start_time
        coverage = (files_analyzed / len(target_files)) * 100 if target_files else 0
        
        return AnalysisResult(
            technique=self.name,
            issues=issues,
            confidence=self.get_confidence_weight(),
            execution_time=execution_time,
            coverage=coverage,
            metadata={
                'files_analyzed': files_analyzed,
                'patterns_used': self.patterns,
                'case_sensitive': self.case_sensitive
            }
        )
    
    def _analyze_file(self, file_path: Path) -> List[Dict[str, Any]]:
        """Analyze a single file for patterns."""
        issues = []
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
            
            for line_num, line in enumerate(lines, 1):
                for pattern in self.patterns:
                    search_pattern = pattern if self.case_sensitive else pattern.upper()
                    search_line = line if self.case_sensitive else line.upper()
                    
                    if search_pattern in search_line:
                        issues.append({
                            'type': FindingType.CODE_SMELL.value,
                            'severity': FindingSeverity.INFO.value,
                            'file': str(file_path),
                            'line': line_num,
                            'column': line.find(pattern) + 1,
                            'message': f'Found {pattern} marker',
                            'confidence': 0.6,
                            'code_snippet': line.strip()
                        })
                        
        except Exception as e:
            print(f"Error reading file {file_path}: {e}")
        
        return issues
    
    def _should_analyze_file(self, file_path: Path) -> bool:
        """Check if a file should be analyzed."""
        if not file_path.exists() or not file_path.is_file():
            return False
        
        # Check file extension
        if file_path.suffix not in self.get_supported_file_extensions():
            return False
        
        # Check file size
        max_size = self.get_custom_param('max_file_size_kb', 1024) * 1024
        if file_path.stat().st_size > max_size:
            return False
        
        return True
    
    def get_supported_file_extensions(self) -> List[str]:
        """Get supported file extensions."""
        return ['.kt', '.java', '.py', '.js', '.ts', '.cpp', '.c', '.h']
