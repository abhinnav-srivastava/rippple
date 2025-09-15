"""
File discovery utilities for the impact analyzer.

This module handles finding and filtering files for analysis,
including Git integration for change detection.
"""

import subprocess
from pathlib import Path
from typing import List, Set
import fnmatch

from ..models.project_config import FileFilterConfig


class FileDiscovery:
    """Handles file discovery and filtering for analysis."""
    
    def __init__(self, file_filters: FileFilterConfig):
        """
        Initialize file discovery with filters.
        
        Args:
            file_filters: Configuration for file filtering
        """
        self.file_filters = file_filters
    
    def get_all_source_files(self, project_root: Path) -> List[Path]:
        """
        Get all source files in the project.
        
        Args:
            project_root: Root directory of the project
            
        Returns:
            List of source files to analyze
        """
        files = []
        
        for pattern in self.file_filters.include_patterns:
            # Convert glob pattern to path
            if '**' in pattern:
                # Recursive pattern
                base_pattern = pattern.replace('**/*', '')
                if base_pattern:
                    # Pattern like '**/*.kt' -> find all .kt files recursively
                    extension = base_pattern
                    for file_path in project_root.rglob(f'*{extension}'):
                        if self._should_include_file(file_path, project_root):
                            files.append(file_path)
                else:
                    # Pattern like '**/*' -> find all files recursively
                    for file_path in project_root.rglob('*'):
                        if self._should_include_file(file_path, project_root):
                            files.append(file_path)
            else:
                # Non-recursive pattern
                for file_path in project_root.glob(pattern):
                    if self._should_include_file(file_path, project_root):
                        files.append(file_path)
        
        # Remove duplicates and sort
        return sorted(list(set(files)))
    
    def get_uncommitted_files(self, project_root: Path) -> List[Path]:
        """
        Get uncommitted files using Git.
        
        Args:
            project_root: Root directory of the project
            
        Returns:
            List of uncommitted files
        """
        try:
            result = subprocess.run(
                ['git', 'diff', '--name-only', 'HEAD'],
                cwd=project_root,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode != 0:
                print(f"Git command failed: {result.stderr}")
                return []
            
            files = result.stdout.strip().split('\n')
            file_paths = []
            
            for file_path in files:
                if file_path:
                    full_path = project_root / file_path
                    if full_path.exists() and self._should_include_file(full_path, project_root):
                        file_paths.append(full_path)
            
            return file_paths
            
        except subprocess.TimeoutExpired:
            print("Git command timed out")
            return []
        except Exception as e:
            print(f"Error getting uncommitted files: {e}")
            return []
    
    def get_commit_files(self, project_root: Path, commit_hash: str) -> List[Path]:
        """
        Get files changed in a specific commit.
        
        Args:
            project_root: Root directory of the project
            commit_hash: Commit hash to analyze
            
        Returns:
            List of files changed in the commit
        """
        try:
            result = subprocess.run(
                ['git', 'diff', '--name-only', f'{commit_hash}~1', commit_hash],
                cwd=project_root,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode != 0:
                print(f"Git command failed: {result.stderr}")
                return []
            
            files = result.stdout.strip().split('\n')
            file_paths = []
            
            for file_path in files:
                if file_path:
                    full_path = project_root / file_path
                    if full_path.exists() and self._should_include_file(full_path, project_root):
                        file_paths.append(full_path)
            
            return file_paths
            
        except subprocess.TimeoutExpired:
            print("Git command timed out")
            return []
        except Exception as e:
            print(f"Error getting commit files: {e}")
            return []
    
    def _should_include_file(self, file_path: Path, project_root: Path) -> bool:
        """
        Check if a file should be included in analysis.
        
        Args:
            file_path: Path to the file
            project_root: Root directory of the project
            
        Returns:
            True if file should be included, False otherwise
        """
        if not file_path.exists() or not file_path.is_file():
            return False
        
        # Check file size
        max_size_bytes = self.file_filters.max_file_size_kb * 1024
        if file_path.stat().st_size > max_size_bytes:
            return False
        
        # Skip binary files
        if self.file_filters.skip_binary_files and self._is_binary_file(file_path):
            return False
        
        # Check include patterns
        relative_path = file_path.relative_to(project_root)
        matches_include = any(
            fnmatch.fnmatch(str(relative_path), pattern)
            for pattern in self.file_filters.include_patterns
        )
        
        if not matches_include:
            return False
        
        # Check exclude patterns
        matches_exclude = any(
            fnmatch.fnmatch(str(relative_path), pattern)
            for pattern in self.file_filters.exclude_patterns
        )
        
        if matches_exclude:
            return False
        
        return True
    
    def _is_binary_file(self, file_path: Path) -> bool:
        """
        Check if a file is binary.
        
        Args:
            file_path: Path to the file
            
        Returns:
            True if file is binary, False otherwise
        """
        try:
            with open(file_path, 'rb') as f:
                chunk = f.read(1024)
                return b'\0' in chunk
        except Exception:
            return True  # Assume binary if we can't read it
