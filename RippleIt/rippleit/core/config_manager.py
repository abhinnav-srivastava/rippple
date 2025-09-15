"""
Configuration management for the impact analyzer.

This module handles loading and managing configuration from various sources
including YAML files, environment variables, and command-line arguments.
"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any, Optional

from ..models.project_config import ProjectConfig, AnalysisConfig, TechniqueConfig


class ConfigManager:
    """Manages configuration loading and validation."""
    
    @staticmethod
    def load_config(config_path: Optional[str] = None) -> ProjectConfig:
        """
        Load configuration from file or use defaults.
        
        Args:
            config_path: Path to configuration file
            
        Returns:
            ProjectConfig instance
        """
        if config_path and os.path.exists(config_path):
            config_data = ConfigManager._load_yaml_config(config_path)
        else:
            config_data = ConfigManager._get_default_config()
        
        return ConfigManager._create_project_config(config_data)
    
    @staticmethod
    def _load_yaml_config(config_path: str) -> Dict[str, Any]:
        """Load configuration from YAML file."""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except Exception as e:
            print(f"Error loading config file {config_path}: {e}")
            return ConfigManager._get_default_config()
    
    @staticmethod
    def _get_default_config() -> Dict[str, Any]:
        """Get default configuration."""
        return {
            'project_root': '.',
            'analysis_config': {
                'techniques': {
                    'ast_psi': {
                        'enabled': True,
                        'confidence_weight': 0.98,
                        'timeout_seconds': 300,
                        'max_files': 1000
                    },
                    'k2_fir': {
                        'enabled': True,
                        'confidence_weight': 0.99,
                        'timeout_seconds': 600,
                        'max_files': 1000
                    },
                    'python_dependency': {
                        'enabled': True,
                        'confidence_weight': 0.85,
                        'timeout_seconds': 300,
                        'max_files': 1000,
                        'quick_mode': True,
                        'patterns': ['class', 'fun', 'val', 'var', 'import', 'package']
                    },
                    'antlr': {
                        'enabled': True,
                        'confidence_weight': 0.95,
                        'timeout_seconds': 300,
                        'max_files': 1000
                    },
                    'text_grep': {
                        'enabled': True,
                        'confidence_weight': 0.60,
                        'timeout_seconds': 120,
                        'max_files': 1000,
                        'patterns': ['TODO', 'FIXME', 'XXX', 'HACK', 'BUG', 'WARNING'],
                        'case_sensitive': False,
                        'max_matches_per_file': 50
                    },
                    'inga': {
                        'enabled': True,
                        'confidence_weight': 0.90,
                        'timeout_seconds': 120,
                        'max_files': 1000
                    },
                    'depends_kotlin': {
                        'enabled': True,
                        'confidence_weight': 0.97,
                        'timeout_seconds': 300,
                        'max_files': 1000
                    },
                    'call_graph': {
                        'enabled': True,
                        'confidence_weight': 0.92,
                        'timeout_seconds': 300,
                        'max_files': 1000
                    }
                },
                'file_filters': {
                    'include_patterns': ['**/*.kt', '**/*.java', '**/*.xml', '**/*.gradle', '**/*.gradle.kts'],
                    'exclude_patterns': [
                        '**/test/**', '**/tests/**', '**/*Test.kt', '**/*Tests.kt',
                        '**/build/**', '**/.gradle/**', '**/node_modules/**',
                        '**/target/**', '**/.idea/**', '**/out/**'
                    ],
                    'max_file_size_kb': 1024,
                    'skip_binary_files': True
                },
                'performance': {
                    'max_parallel_workers': 8,
                    'memory_limit_mb': 4096,
                    'timeout_per_technique': 300,
                    'cache_results': True,
                    'cache_directory': '.analysis_cache'
                },
                'reporting': {
                    'html_template': 'comprehensive.html',
                    'include_interactive': True,
                    'max_findings_displayed': 100,
                    'generate_dashboard': True,
                    'include_code_snippets': True,
                    'include_dependency_graphs': True,
                    'export_formats': ['html', 'json', 'csv']
                },
                'agreement_threshold': 0.7,
                'confidence_threshold': 0.8,
                'cross_validation': True,
                'weight_by_accuracy': True,
                'minimum_techniques': 2
            },
            'output_directory': 'reports',
            'git_enabled': True,
            'detect_merge_conflicts': True,
            'analyze_commit_messages': False,
            'ci_cd_enabled': False,
            'fail_on_critical': True,
            'fail_on_high': False
        }
    
    @staticmethod
    def _create_project_config(config_data: Dict[str, Any]) -> ProjectConfig:
        """Create ProjectConfig from configuration data."""
        project_root = Path(config_data.get('project_root', '.'))
        output_directory = Path(config_data.get('output_directory', 'reports'))
        
        # Create analysis config
        analysis_config_data = config_data.get('analysis_config', {})
        analysis_config = ConfigManager._create_analysis_config(analysis_config_data)
        
        return ProjectConfig(
            project_root=project_root,
            analysis_config=analysis_config,
            output_directory=output_directory,
            git_enabled=config_data.get('git_enabled', True),
            detect_merge_conflicts=config_data.get('detect_merge_conflicts', True),
            analyze_commit_messages=config_data.get('analyze_commit_messages', False),
            ci_cd_enabled=config_data.get('ci_cd_enabled', False),
            fail_on_critical=config_data.get('fail_on_critical', True),
            fail_on_high=config_data.get('fail_on_high', False)
        )
    
    @staticmethod
    def _create_analysis_config(config_data: Dict[str, Any]) -> AnalysisConfig:
        """Create AnalysisConfig from configuration data."""
        from ..models.project_config import (
            TechniqueConfig, FileFilterConfig, PerformanceConfig, ReportingConfig
        )
        
        # Create technique configs
        techniques = {}
        techniques_data = config_data.get('techniques', {})
        for name, tech_data in techniques_data.items():
            techniques[name] = TechniqueConfig(
                enabled=tech_data.get('enabled', True),
                confidence_weight=tech_data.get('confidence_weight', 1.0),
                timeout_seconds=tech_data.get('timeout_seconds', 300),
                max_files=tech_data.get('max_files', 1000),
                custom_params=tech_data.get('custom_params', {})
            )
        
        # Create file filter config
        file_filters_data = config_data.get('file_filters', {})
        file_filters = FileFilterConfig(
            include_patterns=file_filters_data.get('include_patterns', ['**/*.kt', '**/*.java']),
            exclude_patterns=file_filters_data.get('exclude_patterns', ['**/test/**', '**/build/**']),
            max_file_size_kb=file_filters_data.get('max_file_size_kb', 1024),
            skip_binary_files=file_filters_data.get('skip_binary_files', True)
        )
        
        # Create performance config
        performance_data = config_data.get('performance', {})
        performance = PerformanceConfig(
            max_parallel_workers=performance_data.get('max_parallel_workers', 8),
            memory_limit_mb=performance_data.get('memory_limit_mb', 4096),
            timeout_per_technique=performance_data.get('timeout_per_technique', 300),
            cache_results=performance_data.get('cache_results', True),
            cache_directory=performance_data.get('cache_directory', '.analysis_cache')
        )
        
        # Create reporting config
        reporting_data = config_data.get('reporting', {})
        reporting = ReportingConfig(
            html_template=reporting_data.get('html_template', 'comprehensive.html'),
            include_interactive=reporting_data.get('include_interactive', True),
            max_findings_displayed=reporting_data.get('max_findings_displayed', 100),
            generate_dashboard=reporting_data.get('generate_dashboard', True),
            include_code_snippets=reporting_data.get('include_code_snippets', True),
            include_dependency_graphs=reporting_data.get('include_dependency_graphs', True),
            export_formats=reporting_data.get('export_formats', ['html', 'json', 'csv'])
        )
        
        return AnalysisConfig(
            techniques=techniques,
            file_filters=file_filters,
            performance=performance,
            reporting=reporting,
            agreement_threshold=config_data.get('agreement_threshold', 0.7),
            confidence_threshold=config_data.get('confidence_threshold', 0.8),
            cross_validation=config_data.get('cross_validation', True),
            weight_by_accuracy=config_data.get('weight_by_accuracy', True),
            minimum_techniques=config_data.get('minimum_techniques', 2)
        )
