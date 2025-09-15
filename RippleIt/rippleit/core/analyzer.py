"""
Main analyzer orchestrator.

This module contains the UnifiedAnalyzer class that orchestrates all analysis techniques
and provides the main interface for running comprehensive code analysis.
"""

import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import List, Dict, Optional

from ..models.analysis_result import AnalysisResult, AnalysisSummary
from ..models.finding import UnifiedFinding, FindingSeverity, FindingType
from ..models.project_config import ProjectConfig, TechniqueConfig
from .file_discovery import FileDiscovery


class UnifiedAnalyzer:
    """
    Main unified analysis engine that orchestrates all analysis techniques.
    
    This class coordinates multiple analysis techniques, unifies their results,
    and generates comprehensive reports.
    """
    
    def __init__(self, config: ProjectConfig):
        """
        Initialize the unified analyzer.
        
        Args:
            config: Project configuration
        """
        self.config = config
        self.file_discovery = FileDiscovery(config.file_filters)
        self.results: Dict[str, AnalysisResult] = {}
        self.unified_findings: List[UnifiedFinding] = []
        self._analyzers = self._initialize_analyzers()
    
    def _initialize_analyzers(self) -> Dict[str, 'BaseAnalyzer']:
        """Initialize all available analyzers."""
        from ..analyzers import (
            TextGrepAnalyzer,
            PythonDependencyAnalyzer,
            # Add other analyzers as they are implemented
        )
        
        analyzers = {}
        
        # Initialize text grep analyzer
        if 'text_grep' in self.config.analysis_config.techniques:
            analyzers['text_grep'] = TextGrepAnalyzer(
                self.config.analysis_config.techniques['text_grep']
            )
        
        # Initialize Python dependency analyzer
        if 'python_dependency' in self.config.analysis_config.techniques:
            analyzers['python_dependency'] = PythonDependencyAnalyzer(
                self.config.analysis_config.techniques['python_dependency']
            )
        
        # TODO: Initialize other analyzers as they are implemented
        # analyzers['ast_psi'] = ASTPSIAnalyzer(...)
        # analyzers['k2_fir'] = K2FIRAnalyzer(...)
        # analyzers['antlr'] = ANTLRAnalyzer(...)
        # analyzers['inga'] = IngaAnalyzer(...)
        # analyzers['depends_kotlin'] = DependsKotlinAnalyzer(...)
        # analyzers['call_graph'] = CallGraphAnalyzer(...)
        
        return analyzers
    
    def analyze(self, 
                commit_hash: Optional[str] = None, 
                uncommitted: bool = False,
                files: Optional[List[str]] = None) -> AnalysisSummary:
        """
        Run unified analysis combining all techniques.
        
        Args:
            commit_hash: Specific commit hash to analyze
            uncommitted: Analyze uncommitted changes
            files: Specific files to analyze
            
        Returns:
            AnalysisSummary containing the results
        """
        start_time = time.time()
        
        # Get files to analyze
        target_files = self._get_target_files(commit_hash, uncommitted, files)
        
        # Run all analysis techniques in parallel
        self._run_parallel_analysis(target_files)
        
        # Unify results
        self._unify_results()
        
        # Generate summary
        summary = self._generate_summary(start_time)
        
        return summary
    
    def _get_target_files(self, 
                         commit_hash: Optional[str], 
                         uncommitted: bool,
                         files: Optional[List[str]]) -> List[Path]:
        """Get list of files to analyze."""
        if files:
            # Specific files provided
            return [Path(self.config.project_root / f) for f in files 
                   if (self.config.project_root / f).exists()]
        
        if uncommitted:
            # Uncommitted changes
            return self.file_discovery.get_uncommitted_files(self.config.project_root)
        
        if commit_hash:
            # Specific commit
            return self.file_discovery.get_commit_files(self.config.project_root, commit_hash)
        
        # All source files in project
        return self.file_discovery.get_all_source_files(self.config.project_root)
    
    def _run_parallel_analysis(self, target_files: List[Path]):
        """Run all analysis techniques in parallel."""
        enabled_analyzers = [(name, analyzer) for name, analyzer in self._analyzers.items() 
                           if analyzer.is_enabled()]
        
        max_workers = min(len(enabled_analyzers), 
                         self.config.analysis_config.performance.max_parallel_workers)
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_to_analyzer = {
                executor.submit(self._run_analyzer, name, analyzer, target_files): name
                for name, analyzer in enabled_analyzers
            }
            
            for future in as_completed(future_to_analyzer):
                analyzer_name = future_to_analyzer[future]
                try:
                    result = future.result()
                    self.results[analyzer_name] = result
                    print(f"✅ {analyzer_name} completed: {len(result.issues)} findings")
                except Exception as e:
                    print(f"❌ {analyzer_name} failed: {e}")
                    # Create empty result for failed analyzer
                    self.results[analyzer_name] = AnalysisResult(
                        technique=analyzer_name,
                        issues=[],
                        confidence=0.0,
                        execution_time=0.0,
                        coverage=0.0,
                        metadata={'error': str(e)}
                    )
    
    def _run_analyzer(self, name: str, analyzer: 'BaseAnalyzer', 
                     target_files: List[Path]) -> AnalysisResult:
        """Run a specific analyzer."""
        try:
            return analyzer.analyze(target_files)
        except Exception as e:
            print(f"Error running {name}: {e}")
            return AnalysisResult(
                technique=name,
                issues=[],
                confidence=analyzer.get_confidence_weight(),
                execution_time=0.0,
                coverage=0.0,
                metadata={'error': str(e)}
            )
    
    def _unify_results(self):
        """Unify results from all analyzers."""
        # Group similar findings
        finding_groups = {}
        
        for analyzer_name, result in self.results.items():
            for issue in result.issues:
                # Create a key for grouping similar issues
                key = f"{issue.get('file', '')}:{issue.get('line', 0)}:{issue.get('type', '')}"
                
                if key not in finding_groups:
                    finding_groups[key] = []
                
                finding_groups[key].append({
                    'analyzer': analyzer_name,
                    'issue': issue,
                    'confidence': result.confidence
                })
        
        # Create unified findings
        for key, group in finding_groups.items():
            if len(group) > 0:
                # Calculate unified confidence
                total_confidence = sum(item['confidence'] for item in group)
                avg_confidence = total_confidence / len(group)
                
                # Determine severity
                severities = [item['issue'].get('severity', 'info') for item in group]
                severity = self._determine_severity(severities)
                
                # Get the most detailed issue
                main_issue = max(group, key=lambda x: len(str(x['issue'])))['issue']
                
                unified_finding = UnifiedFinding(
                    id=f"unified_{len(self.unified_findings)}",
                    type=FindingType(main_issue.get('type', 'unknown')),
                    severity=FindingSeverity(severity),
                    confidence=avg_confidence,
                    techniques_agreeing=[item['analyzer'] for item in group],
                    description=main_issue.get('message', 'No description'),
                    file_path=main_issue.get('file', ''),
                    line_number=main_issue.get('line', 0),
                    column_number=main_issue.get('column', 0),
                    code_snippet=main_issue.get('code_snippet', ''),
                    recommendations=self._generate_recommendations(severity, len(group))
                )
                
                self.unified_findings.append(unified_finding)
    
    def _determine_severity(self, severities: List[str]) -> str:
        """Determine the unified severity from a list of severities."""
        severity_order = ['critical', 'high', 'medium', 'low', 'info']
        
        for severity in severity_order:
            if severity in severities:
                return severity
        
        return 'info'
    
    def _generate_recommendations(self, severity: str, technique_count: int) -> List[str]:
        """Generate recommendations based on severity and technique agreement."""
        recommendations = []
        
        if severity == 'critical':
            recommendations.extend([
                "Address immediately before merging",
                "Run full test suite",
                "Notify all affected teams",
                "Consider backward compatibility"
            ])
        elif severity == 'high':
            recommendations.extend([
                "Review before merging",
                "Run relevant tests",
                "Notify affected teams"
            ])
        elif severity == 'medium':
            recommendations.extend([
                "Review when convenient",
                "Consider in next iteration"
            ])
        else:
            recommendations.append("Monitor for future changes")
        
        if technique_count >= 3:
            recommendations.append("High confidence - multiple techniques agree")
        
        return recommendations
    
    def _generate_summary(self, start_time: float) -> AnalysisSummary:
        """Generate analysis summary."""
        total_findings = len(self.unified_findings)
        high_confidence = len([f for f in self.unified_findings if f.confidence >= 0.8])
        medium_confidence = len([f for f in self.unified_findings if 0.6 <= f.confidence < 0.8])
        low_confidence = len([f for f in self.unified_findings if f.confidence < 0.6])
        critical_issues = len([f for f in self.unified_findings if f.severity == FindingSeverity.CRITICAL])
        
        # Calculate technique agreement
        technique_agreement = {}
        for analyzer_name in self._analyzers.keys():
            if analyzer_name in self.results:
                agreeing_findings = len([f for f in self.unified_findings 
                                       if analyzer_name in f.techniques_agreeing])
                technique_agreement[analyzer_name] = agreeing_findings / max(total_findings, 1)
        
        # Calculate average coverage
        total_coverage = sum(result.coverage for result in self.results.values())
        avg_coverage = total_coverage / max(len(self.results), 1)
        
        return AnalysisSummary(
            total_findings=total_findings,
            high_confidence=high_confidence,
            medium_confidence=medium_confidence,
            low_confidence=low_confidence,
            critical_issues=critical_issues,
            technique_agreement=technique_agreement,
            execution_time=time.time() - start_time,
            coverage_percentage=avg_coverage
        )
