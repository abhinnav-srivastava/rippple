#!/usr/bin/env python3
"""
Core Impact Analysis Engine for Android Automotive HMI Projects

This module provides the main analysis functionality for detecting code changes
and their potential impact across multiple HMI applications.
"""

import os
import ast
import json
import logging
import subprocess
from typing import Dict, List, Set, Tuple, Optional, Any
from dataclasses import dataclass, asdict
from pathlib import Path
import re
from collections import defaultdict

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class CodeChange:
    """Represents a single code change"""
    file_path: str
    change_type: str  # 'added', 'modified', 'deleted'
    line_number: int
    content: str
    old_content: Optional[str] = None

@dataclass
class ImpactResult:
    """Represents the impact of a code change"""
    affected_files: List[str]
    affected_apps: List[str]
    risk_level: str  # 'low', 'medium', 'high', 'critical'
    impact_type: str  # 'direct', 'indirect', 'breaking'
    description: str
    recommendations: List[str]

@dataclass
class AnalysisReport:
    """Complete analysis report"""
    changes: List[CodeChange]
    impacts: List[ImpactResult]
    summary: Dict[str, Any]
    timestamp: str
    git_info: Dict[str, str]

class KotlinAnalyzer:
    """Analyzes Kotlin code for dependencies and potential impacts"""
    
    def __init__(self, project_root: str, apps_config: Dict[str, Any]):
        self.project_root = Path(project_root)
        self.apps_config = apps_config
        self.dependency_graph = defaultdict(set)
        self.api_definitions = {}
        self.shared_components = set()
        
    def analyze_kotlin_file(self, file_path: Path) -> Dict[str, Any]:
        """Analyze a single Kotlin file for dependencies and APIs"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            analysis = {
                'imports': self._extract_imports(content),
                'classes': self._extract_classes(content),
                'functions': self._extract_functions(content),
                'dependencies': self._extract_dependencies(content),
                'apis': self._extract_apis(content),
                'shared_components': self._extract_shared_components(content)
            }
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing {file_path}: {e}")
            return {}
    
    def _extract_imports(self, content: str) -> List[str]:
        """Extract import statements from Kotlin code"""
        import_pattern = r'import\s+([^\s;]+)'
        return re.findall(import_pattern, content)
    
    def _extract_classes(self, content: str) -> List[Dict[str, str]]:
        """Extract class definitions"""
        class_pattern = r'(?:public\s+|private\s+|internal\s+|protected\s+)?(?:open\s+|abstract\s+|data\s+|sealed\s+)?class\s+(\w+)(?:\s*:\s*([^{]+))?'
        classes = []
        for match in re.finditer(class_pattern, content):
            classes.append({
                'name': match.group(1),
                'inheritance': match.group(2).strip() if match.group(2) else None
            })
        return classes
    
    def _extract_functions(self, content: str) -> List[Dict[str, str]]:
        """Extract function definitions"""
        func_pattern = r'(?:public\s+|private\s+|internal\s+|protected\s+)?(?:override\s+|open\s+|abstract\s+)?fun\s+(\w+)\s*\([^)]*\)\s*(?::\s*([^{=]+))?'
        functions = []
        for match in re.finditer(func_pattern, content):
            functions.append({
                'name': match.group(1),
                'return_type': match.group(2).strip() if match.group(2) else 'Unit'
            })
        return functions
    
    def _extract_dependencies(self, content: str) -> List[str]:
        """Extract dependencies between modules/apps"""
        dependencies = []
        
        # Look for cross-app references
        for app_name in self.apps_config.keys():
            if app_name in content and app_name != self._get_current_app(content):
                dependencies.append(app_name)
        
        # Look for shared library references
        shared_lib_pattern = r'import\s+com\.shared\.(\w+)'
        shared_libs = re.findall(shared_lib_pattern, content)
        dependencies.extend(shared_libs)
        
        return list(set(dependencies))
    
    def _extract_apis(self, content: str) -> List[Dict[str, str]]:
        """Extract API definitions (public interfaces, functions)"""
        apis = []
        
        # Public functions
        public_func_pattern = r'public\s+fun\s+(\w+)\s*\([^)]*\)\s*(?::\s*([^{=]+))?'
        for match in re.finditer(public_func_pattern, content):
            apis.append({
                'type': 'function',
                'name': match.group(1),
                'signature': match.group(0),
                'return_type': match.group(2).strip() if match.group(2) else 'Unit'
            })
        
        # Public classes
        public_class_pattern = r'public\s+class\s+(\w+)'
        for match in re.finditer(public_class_pattern, content):
            apis.append({
                'type': 'class',
                'name': match.group(1),
                'signature': match.group(0)
            })
        
        return apis
    
    def _extract_shared_components(self, content: str) -> List[str]:
        """Extract references to shared components"""
        shared_patterns = [
            r'com\.shared\.(\w+)',
            r'Shared(\w+)',
            r'Base(\w+)',
            r'Common(\w+)'
        ]
        
        shared_components = []
        for pattern in shared_patterns:
            matches = re.findall(pattern, content)
            shared_components.extend(matches)
        
        return list(set(shared_components))
    
    def _get_current_app(self, content: str) -> Optional[str]:
        """Determine which app this file belongs to based on package structure"""
        package_pattern = r'package\s+([^\s]+)'
        match = re.search(package_pattern, content)
        if match:
            package = match.group(1)
            for app_name, app_config in self.apps_config.items():
                if app_config.get('package_prefix', '') in package:
                    return app_name
        return None

class ImpactAnalyzer:
    """Main impact analysis engine"""
    
    def __init__(self, project_root: str, config_path: str):
        self.project_root = Path(project_root)
        self.config = self._load_config(config_path)
        self.kotlin_analyzer = KotlinAnalyzer(project_root, self.config['apps'])
        self.dependency_cache = {}
        
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from JSON file"""
        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading config: {e}")
            return {'apps': {}}
    
    def analyze_git_diff(self, from_commit: str = None, to_commit: str = "HEAD") -> List[CodeChange]:
        """Analyze git diff to extract code changes"""
        try:
            if from_commit is None:
                # Compare with previous commit
                cmd = ["git", "diff", "HEAD~1", to_commit]
            else:
                cmd = ["git", "diff", from_commit, to_commit]
            
            result = subprocess.run(cmd, capture_output=True, text=True, cwd=self.project_root)
            
            if result.returncode != 0:
                logger.error(f"Git diff failed: {result.stderr}")
                return []
            
            return self._parse_git_diff(result.stdout)
            
        except Exception as e:
            logger.error(f"Error running git diff: {e}")
            return []
    
    def _parse_git_diff(self, diff_output: str) -> List[CodeChange]:
        """Parse git diff output into CodeChange objects"""
        changes = []
        current_file = None
        current_line = 0
        
        for line in diff_output.split('\n'):
            if line.startswith('diff --git'):
                # New file section
                parts = line.split()
                if len(parts) >= 4:
                    current_file = parts[3][2:]  # Remove 'b/' prefix
                    current_line = 0
            elif line.startswith('@@'):
                # Line number information
                match = re.search(r'@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@', line)
                if match:
                    current_line = int(match.group(1))
            elif line.startswith('+') and not line.startswith('+++'):
                # Added line
                if current_file and current_file.endswith('.kt'):
                    changes.append(CodeChange(
                        file_path=current_file,
                        change_type='added',
                        line_number=current_line,
                        content=line[1:]
                    ))
                current_line += 1
            elif line.startswith('-') and not line.startswith('---'):
                # Removed line
                if current_file and current_file.endswith('.kt'):
                    changes.append(CodeChange(
                        file_path=current_file,
                        change_type='deleted',
                        line_number=current_line,
                        content=line[1:],
                        old_content=line[1:]
                    ))
            elif line.startswith(' '):
                # Context line
                current_line += 1
        
        return changes
    
    def analyze_impact(self, changes: List[CodeChange]) -> List[ImpactResult]:
        """Analyze the impact of code changes"""
        impacts = []
        
        for change in changes:
            impact = self._analyze_single_change(change)
            if impact:
                impacts.append(impact)
        
        return impacts
    
    def _analyze_single_change(self, change: CodeChange) -> Optional[ImpactResult]:
        """Analyze the impact of a single code change"""
        file_path = Path(change.file_path)
        
        # Skip if not a Kotlin file
        if not file_path.suffix == '.kt':
            return None
        
        # Analyze the file for dependencies
        analysis = self.kotlin_analyzer.analyze_kotlin_file(file_path)
        
        # Determine affected apps
        affected_apps = self._get_affected_apps(change, analysis)
        
        # Determine risk level
        risk_level = self._assess_risk_level(change, analysis)
        
        # Generate impact description
        description = self._generate_impact_description(change, analysis)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(change, risk_level)
        
        return ImpactResult(
            affected_files=[change.file_path],
            affected_apps=affected_apps,
            risk_level=risk_level,
            impact_type=self._determine_impact_type(change, analysis),
            description=description,
            recommendations=recommendations
        )
    
    def _get_affected_apps(self, change: CodeChange, analysis: Dict[str, Any]) -> List[str]:
        """Determine which apps are affected by the change"""
        affected_apps = set()
        
        # Direct dependencies
        for dep in analysis.get('dependencies', []):
            if dep in self.config['apps']:
                affected_apps.add(dep)
        
        # Shared components
        for component in analysis.get('shared_components', []):
            # Find apps that use this shared component
            for app_name, app_config in self.config['apps'].items():
                if component in app_config.get('shared_components', []):
                    affected_apps.add(app_name)
        
        # API changes
        if analysis.get('apis'):
            # If this file defines APIs, all apps using these APIs are affected
            for app_name in self.config['apps'].keys():
                if app_name != self._get_app_from_path(change.file_path):
                    affected_apps.add(app_name)
        
        return list(affected_apps)
    
    def _assess_risk_level(self, change: CodeChange, analysis: Dict[str, Any]) -> str:
        """Assess the risk level of a change"""
        risk_score = 0
        
        # API changes are high risk
        if analysis.get('apis'):
            risk_score += 3
        
        # Shared component changes are high risk
        if analysis.get('shared_components'):
            risk_score += 2
        
        # Cross-app dependencies are medium risk
        if analysis.get('dependencies'):
            risk_score += 1
        
        # Function signature changes are high risk
        if 'fun ' in change.content and ('(' in change.content or ')' in change.content):
            risk_score += 2
        
        # Class definition changes are medium risk
        if 'class ' in change.content:
            risk_score += 1
        
        if risk_score >= 4:
            return 'critical'
        elif risk_score >= 3:
            return 'high'
        elif risk_score >= 2:
            return 'medium'
        else:
            return 'low'
    
    def _generate_impact_description(self, change: CodeChange, analysis: Dict[str, Any]) -> str:
        """Generate a human-readable impact description"""
        descriptions = []
        
        if analysis.get('apis'):
            descriptions.append("This change affects public APIs")
        
        if analysis.get('shared_components'):
            descriptions.append("This change affects shared components")
        
        if analysis.get('dependencies'):
            descriptions.append("This change has cross-app dependencies")
        
        if change.change_type == 'deleted':
            descriptions.append("This is a deletion that may break dependent code")
        
        if not descriptions:
            descriptions.append("This change has minimal impact")
        
        return "; ".join(descriptions)
    
    def _generate_recommendations(self, change: CodeChange, risk_level: str) -> List[str]:
        """Generate recommendations based on the change"""
        recommendations = []
        
        if risk_level in ['high', 'critical']:
            recommendations.append("Run full test suite before merging")
            recommendations.append("Notify affected app teams")
            recommendations.append("Consider backward compatibility")
        
        if change.change_type == 'deleted':
            recommendations.append("Verify no other code depends on deleted functionality")
        
        if 'fun ' in change.content:
            recommendations.append("Check function signature compatibility")
        
        if 'class ' in change.content:
            recommendations.append("Verify class inheritance and usage")
        
        return recommendations
    
    def _determine_impact_type(self, change: CodeChange, analysis: Dict[str, Any]) -> str:
        """Determine the type of impact"""
        if analysis.get('apis') or change.change_type == 'deleted':
            return 'breaking'
        elif analysis.get('shared_components') or analysis.get('dependencies'):
            return 'indirect'
        else:
            return 'direct'
    
    def _get_app_from_path(self, file_path: str) -> Optional[str]:
        """Determine which app a file belongs to based on its path"""
        for app_name, app_config in self.config['apps'].items():
            if app_config.get('path', '') in file_path:
                return app_name
        return None
    
    def generate_report(self, changes: List[CodeChange], impacts: List[ImpactResult]) -> AnalysisReport:
        """Generate a comprehensive analysis report"""
        # Get git information
        git_info = self._get_git_info()
        
        # Generate summary
        summary = {
            'total_changes': len(changes),
            'total_impacts': len(impacts),
            'risk_distribution': self._calculate_risk_distribution(impacts),
            'affected_apps': self._get_all_affected_apps(impacts),
            'critical_issues': len([i for i in impacts if i.risk_level == 'critical'])
        }
        
        return AnalysisReport(
            changes=changes,
            impacts=impacts,
            summary=summary,
            timestamp=self._get_timestamp(),
            git_info=git_info
        )
    
    def _get_git_info(self) -> Dict[str, str]:
        """Get current git information"""
        try:
            commit_hash = subprocess.run(
                ["git", "rev-parse", "HEAD"], 
                capture_output=True, text=True, cwd=self.project_root
            ).stdout.strip()
            
            branch = subprocess.run(
                ["git", "branch", "--show-current"], 
                capture_output=True, text=True, cwd=self.project_root
            ).stdout.strip()
            
            return {
                'commit': commit_hash,
                'branch': branch
            }
        except Exception as e:
            logger.error(f"Error getting git info: {e}")
            return {'commit': 'unknown', 'branch': 'unknown'}
    
    def _calculate_risk_distribution(self, impacts: List[ImpactResult]) -> Dict[str, int]:
        """Calculate distribution of risk levels"""
        distribution = {'low': 0, 'medium': 0, 'high': 0, 'critical': 0}
        for impact in impacts:
            distribution[impact.risk_level] += 1
        return distribution
    
    def _get_all_affected_apps(self, impacts: List[ImpactResult]) -> List[str]:
        """Get all unique affected apps"""
        affected_apps = set()
        for impact in impacts:
            affected_apps.update(impact.affected_apps)
        return list(affected_apps)
    
    def _get_timestamp(self) -> str:
        """Get current timestamp"""
        from datetime import datetime
        return datetime.now().isoformat()
