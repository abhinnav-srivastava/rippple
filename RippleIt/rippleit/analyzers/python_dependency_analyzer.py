"""
Python-based dependency analyzer implementation.

This analyzer uses Python's built-in capabilities to analyze code dependencies
and find potential issues through pattern matching and basic AST analysis.
"""

import re
import time
import ast
from pathlib import Path
from typing import List, Dict, Any, Set

from .base import BaseAnalyzer
from ..models.analysis_result import AnalysisResult
from ..models.finding import FindingType, FindingSeverity


class PythonDependencyAnalyzer(BaseAnalyzer):
    """Python-based dependency analyzer for Kotlin/Java code."""
    
    def __init__(self, config):
        super().__init__(config)
        self.patterns = self.get_custom_param('patterns', [
            'class', 'fun', 'val', 'var', 'import', 'package'
        ])
        self.quick_mode = self.get_custom_param('quick_mode', True)
    
    def analyze(self, target_files: List[Path]) -> AnalysisResult:
        """Analyze files for dependencies and potential issues."""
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
                    
            except Exception as e:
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
                'quick_mode': self.quick_mode,
                'patterns_used': self.patterns
            }
        )
    
    def _analyze_file(self, file_path: Path) -> List[Dict[str, Any]]:
        """Analyze a single file for dependencies and issues."""
        issues = []
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # Find class definitions
            class_issues = self._analyze_classes(content, file_path)
            issues.extend(class_issues)
            
            # Find function definitions
            function_issues = self._analyze_functions(content, file_path)
            issues.extend(function_issues)
            
            # Find imports and dependencies
            import_issues = self._analyze_imports(content, file_path)
            issues.extend(import_issues)
            
            # Find potential issues
            pattern_issues = self._analyze_patterns(content, file_path)
            issues.extend(pattern_issues)
            
        except Exception as e:
            print(f"Error reading file {file_path}: {e}")
        
        return issues
    
    def _analyze_classes(self, content: str, file_path: Path) -> List[Dict[str, Any]]:
        """Analyze class definitions."""
        issues = []
        
        # Find Kotlin/Java class definitions
        class_patterns = [
            r'class\s+(\w+)',
            r'interface\s+(\w+)',
            r'enum\s+class\s+(\w+)',
            r'data\s+class\s+(\w+)'
        ]
        
        for pattern in class_patterns:
            matches = re.finditer(pattern, content)
            for match in matches:
                class_name = match.group(1)
                line_num = content[:match.start()].count('\n') + 1
                
                # Check for potential issues
                if len(class_name) > 50:
                    issues.append({
                        'type': FindingType.MAINTAINABILITY_ISSUE.value,
                        'severity': FindingSeverity.WARNING.value,
                        'file': str(file_path),
                        'line': line_num,
                        'message': f'Class name "{class_name}" is very long ({len(class_name)} chars)',
                        'confidence': 0.75,
                        'code_snippet': match.group(0)
                    })
                
                # Check for usage patterns
                usage_count = content.count(class_name)
                if usage_count > 10:
                    issues.append({
                        'type': FindingType.DEPENDENCY_ISSUE.value,
                        'severity': FindingSeverity.INFO.value,
                        'file': str(file_path),
                        'line': line_num,
                        'message': f'Class "{class_name}" has many references ({usage_count})',
                        'confidence': 0.65,
                        'code_snippet': match.group(0)
                    })
        
        return issues
    
    def _analyze_functions(self, content: str, file_path: Path) -> List[Dict[str, Any]]:
        """Analyze function definitions."""
        issues = []
        
        # Find Kotlin/Java function definitions
        function_patterns = [
            r'fun\s+(\w+)',
            r'public\s+\w+\s+(\w+)\s*\(',
            r'private\s+\w+\s+(\w+)\s*\(',
            r'protected\s+\w+\s+(\w+)\s*\('
        ]
        
        for pattern in function_patterns:
            matches = re.finditer(pattern, content)
            for match in matches:
                function_name = match.group(1)
                line_num = content[:match.start()].count('\n') + 1
                
                # Check for potential issues
                if len(function_name) > 30:
                    issues.append({
                        'type': FindingType.MAINTAINABILITY_ISSUE.value,
                        'severity': FindingSeverity.INFO.value,
                        'file': str(file_path),
                        'line': line_num,
                        'message': f'Function name "{function_name}" is long ({len(function_name)} chars)',
                        'confidence': 0.65,
                        'code_snippet': match.group(0)
                    })
        
        return issues
    
    def _analyze_imports(self, content: str, file_path: Path) -> List[Dict[str, Any]]:
        """Analyze import statements."""
        issues = []
        
        # Find import statements
        import_patterns = [
            r'import\s+([^\s;]+)',
            r'package\s+([^\s;]+)'
        ]
        
        imports = set()
        for pattern in import_patterns:
            matches = re.finditer(pattern, content)
            for match in matches:
                import_statement = match.group(1)
                imports.add(import_statement)
        
        # Check for unused imports (simplified)
        if len(imports) > 20:
            issues.append({
                'type': FindingType.CODE_SMELL.value,
                'severity': FindingSeverity.INFO.value,
                'file': str(file_path),
                'line': 1,
                'message': f'Many imports found ({len(imports)}), consider cleanup',
                'confidence': 0.6,
                'code_snippet': f'{len(imports)} imports'
            })
        
        return issues
    
    def _analyze_patterns(self, content: str, file_path: Path) -> List[Dict[str, Any]]:
        """Analyze content for specific patterns."""
        issues = []
        
        # Check for long lines
        lines = content.split('\n')
        for i, line in enumerate(lines, 1):
            if len(line) > 120:
                issues.append({
                    'type': FindingType.STYLE_VIOLATION.value,
                    'severity': FindingSeverity.INFO.value,
                    'file': str(file_path),
                    'line': i,
                    'message': f'Long line detected ({len(line)} chars)',
                    'confidence': 0.7,
                    'code_snippet': line.strip()[:100] + '...' if len(line) > 100 else line.strip()
                })
        
        # Check for TODO/FIXME comments
        todo_pattern = r'(TODO|FIXME|XXX|HACK):\s*(.+)'
        matches = re.finditer(todo_pattern, content, re.IGNORECASE)
        for match in matches:
            line_num = content[:match.start()].count('\n') + 1
            issues.append({
                'type': FindingType.DOCUMENTATION_ISSUE.value,
                'severity': FindingSeverity.INFO.value,
                'file': str(file_path),
                'line': line_num,
                'message': f'{match.group(1)} comment: {match.group(2)}',
                'confidence': 0.8,
                'code_snippet': match.group(0)
            })
        
        return issues
    
    def _should_analyze_file(self, file_path: Path) -> bool:
        """Check if a file should be analyzed."""
        if not file_path.exists() or not file_path.is_file():
            return False
        
        if file_path.suffix not in self.get_supported_file_extensions():
            return False
        
        return True
    
    def get_supported_file_extensions(self) -> List[str]:
        """Get supported file extensions."""
        return ['.kt', '.java', '.py', '.js', '.ts']
