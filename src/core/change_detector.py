#!/usr/bin/env python3
"""
Change Detector for Code Analysis

This module detects and analyzes code changes to identify what specific
elements (methods, classes, variables) were modified.
"""

import re
import subprocess
from typing import List, Optional, Dict, Any
from dataclasses import dataclass
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

@dataclass
class ElementChange:
    """Represents a change to a specific code element"""
    element_name: str
    element_type: str  # 'method', 'class', 'variable', 'property'
    change_type: str   # 'added', 'modified', 'deleted'
    file_path: str
    line_number: int
    old_signature: Optional[str] = None
    new_signature: Optional[str] = None
    impact_level: str = 'unknown'  # 'high', 'medium', 'low'

class ChangeDetector:
    """Detects and analyzes code changes from Git diffs"""
    
    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
    
    def detect_changes(self, from_commit: str = None, to_commit: str = "HEAD") -> List[ElementChange]:
        """Detect code changes between commits"""
        try:
            # Get git diff
            if from_commit is None:
                cmd = ["git", "diff", "HEAD~1", to_commit]
            else:
                cmd = ["git", "diff", from_commit, to_commit]
            
            result = subprocess.run(cmd, capture_output=True, text=True, cwd=self.project_root)
            
            if result.returncode != 0:
                logger.error(f"Git diff failed: {result.stderr}")
                return []
            
            return self._parse_diff(result.stdout)
            
        except Exception as e:
            logger.error(f"Error running git diff: {e}")
            return []
    
    def detect_staged_changes(self) -> List[ElementChange]:
        """Detect staged changes"""
        try:
            cmd = ["git", "diff", "--cached"]
            result = subprocess.run(cmd, capture_output=True, text=True, cwd=self.project_root)
            
            if result.returncode != 0:
                logger.error(f"Git diff --cached failed: {result.stderr}")
                return []
            
            return self._parse_diff(result.stdout)
            
        except Exception as e:
            logger.error(f"Error running git diff --cached: {e}")
            return []
    
    def _parse_diff(self, diff_output: str) -> List[ElementChange]:
        """Parse git diff output to extract element changes"""
        changes = []
        current_file = None
        current_line = 0
        in_hunk = False
        hunk_context = []
        
        for line in diff_output.split('\n'):
            if line.startswith('diff --git'):
                # New file section
                parts = line.split()
                if len(parts) >= 4:
                    current_file = parts[3][2:]  # Remove 'b/' prefix
                    current_line = 0
                    in_hunk = False
                    hunk_context = []
            
            elif line.startswith('@@'):
                # Hunk header - reset context
                match = re.search(r'@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@', line)
                if match:
                    current_line = int(match.group(1))
                    in_hunk = True
                    hunk_context = []
            
            elif in_hunk and current_file and current_file.endswith('.kt'):
                if line.startswith('+'):
                    # Added line
                    element_change = self._analyze_added_line(line[1:], current_file, current_line)
                    if element_change:
                        changes.append(element_change)
                    current_line += 1
                
                elif line.startswith('-'):
                    # Removed line
                    element_change = self._analyze_removed_line(line[1:], current_file, current_line)
                    if element_change:
                        changes.append(element_change)
                
                elif line.startswith(' '):
                    # Context line
                    hunk_context.append(line[1:])
                    current_line += 1
        
        return changes
    
    def _analyze_added_line(self, content: str, file_path: str, line_number: int) -> Optional[ElementChange]:
        """Analyze an added line to detect element changes"""
        content = content.strip()
        
        # Check for method addition/modification
        method_match = re.search(r'(?:public\s+|private\s+|internal\s+|protected\s+)?(?:override\s+|open\s+|abstract\s+)?fun\s+(\w+)\s*\([^)]*\)', content)
        if method_match:
            return ElementChange(
                element_name=method_match.group(1),
                element_type='method',
                change_type='added',
                file_path=file_path,
                line_number=line_number,
                new_signature=content,
                impact_level=self._assess_method_impact(content)
            )
        
        # Check for class addition/modification
        class_match = re.search(r'(?:public\s+|private\s+|internal\s+|protected\s+)?(?:open\s+|abstract\s+|data\s+|sealed\s+)?class\s+(\w+)', content)
        if class_match:
            return ElementChange(
                element_name=class_match.group(1),
                element_type='class',
                change_type='added',
                file_path=file_path,
                line_number=line_number,
                new_signature=content,
                impact_level=self._assess_class_impact(content)
            )
        
        # Check for variable/property addition
        var_match = re.search(r'(?:public\s+|private\s+|internal\s+|protected\s+)?(?:val\s+|var\s+)(\w+)', content)
        if var_match:
            return ElementChange(
                element_name=var_match.group(1),
                element_type='variable',
                change_type='added',
                file_path=file_path,
                line_number=line_number,
                new_signature=content,
                impact_level=self._assess_variable_impact(content)
            )
        
        # Check for method signature modification
        if 'fun ' in content and '(' in content:
            # Try to extract method name from context
            method_name_match = re.search(r'(\w+)\s*\(', content)
            if method_name_match:
                return ElementChange(
                    element_name=method_name_match.group(1),
                    element_type='method',
                    change_type='modified',
                    file_path=file_path,
                    line_number=line_number,
                    new_signature=content,
                    impact_level='high'  # Method signature changes are high impact
                )
        
        return None
    
    def _analyze_removed_line(self, content: str, file_path: str, line_number: int) -> Optional[ElementChange]:
        """Analyze a removed line to detect element changes"""
        content = content.strip()
        
        # Check for method removal
        method_match = re.search(r'(?:public\s+|private\s+|internal\s+|protected\s+)?(?:override\s+|open\s+|abstract\s+)?fun\s+(\w+)\s*\([^)]*\)', content)
        if method_match:
            return ElementChange(
                element_name=method_match.group(1),
                element_type='method',
                change_type='deleted',
                file_path=file_path,
                line_number=line_number,
                old_signature=content,
                impact_level='high'  # Method deletion is high impact
            )
        
        # Check for class removal
        class_match = re.search(r'(?:public\s+|private\s+|internal\s+|protected\s+)?(?:open\s+|abstract\s+|data\s+|sealed\s+)?class\s+(\w+)', content)
        if class_match:
            return ElementChange(
                element_name=class_match.group(1),
                element_type='class',
                change_type='deleted',
                file_path=file_path,
                line_number=line_number,
                old_signature=content,
                impact_level='high'  # Class deletion is high impact
            )
        
        # Check for variable removal
        var_match = re.search(r'(?:public\s+|private\s+|internal\s+|protected\s+)?(?:val\s+|var\s+)(\w+)', content)
        if var_match:
            return ElementChange(
                element_name=var_match.group(1),
                element_type='variable',
                change_type='deleted',
                file_path=file_path,
                line_number=line_number,
                old_signature=content,
                impact_level=self._assess_variable_impact(content)
            )
        
        return None
    
    def _assess_method_impact(self, signature: str) -> str:
        """Assess the impact level of a method change"""
        # Public methods have higher impact
        if 'public' in signature:
            return 'high'
        
        # Override methods have high impact
        if 'override' in signature:
            return 'high'
        
        # Abstract methods have high impact
        if 'abstract' in signature:
            return 'high'
        
        # Open methods have medium impact
        if 'open' in signature:
            return 'medium'
        
        # Private methods have low impact
        if 'private' in signature:
            return 'low'
        
        # Default to medium for internal/protected
        return 'medium'
    
    def _assess_class_impact(self, signature: str) -> str:
        """Assess the impact level of a class change"""
        # Public classes have higher impact
        if 'public' in signature:
            return 'high'
        
        # Abstract classes have high impact
        if 'abstract' in signature:
            return 'high'
        
        # Data classes have medium impact
        if 'data' in signature:
            return 'medium'
        
        # Sealed classes have high impact
        if 'sealed' in signature:
            return 'high'
        
        # Private classes have low impact
        if 'private' in signature:
            return 'low'
        
        return 'medium'
    
    def _assess_variable_impact(self, signature: str) -> str:
        """Assess the impact level of a variable change"""
        # Public variables have higher impact
        if 'public' in signature:
            return 'high'
        
        # Mutable variables (var) have higher impact than immutable (val)
        if 'var' in signature:
            return 'medium'
        
        # Private variables have low impact
        if 'private' in signature:
            return 'low'
        
        return 'low'
    
    def analyze_file_change(self, file_path: str) -> List[ElementChange]:
        """Analyze changes in a specific file"""
        try:
            # Get the current content and compare with previous version
            cmd = ["git", "diff", "HEAD~1", "--", file_path]
            result = subprocess.run(cmd, capture_output=True, text=True, cwd=self.project_root)
            
            if result.returncode != 0:
                logger.error(f"Git diff failed for {file_path}: {result.stderr}")
                return []
            
            return self._parse_diff(result.stdout)
            
        except Exception as e:
            logger.error(f"Error analyzing file {file_path}: {e}")
            return []
