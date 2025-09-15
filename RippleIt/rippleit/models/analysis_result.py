"""
Analysis result data models for RippleIt.
"""

from dataclasses import dataclass
from typing import Dict, List, Any


@dataclass
class AnalysisResult:
    """Result from a single analysis technique."""
    
    technique: str
    issues: List[Dict[str, Any]]
    confidence: float
    execution_time: float
    coverage: float
    metadata: Dict[str, Any]
    
    def __post_init__(self):
        """Validate the analysis result after initialization."""
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError(f"Confidence must be between 0.0 and 1.0, got {self.confidence}")
        
        if not 0.0 <= self.coverage <= 100.0:
            raise ValueError(f"Coverage must be between 0.0 and 100.0, got {self.coverage}")
        
        if self.execution_time < 0:
            raise ValueError(f"Execution time must be non-negative, got {self.execution_time}")


@dataclass
class AnalysisSummary:
    """Summary of the entire analysis."""
    
    total_findings: int
    high_confidence: int
    medium_confidence: int
    low_confidence: int
    critical_issues: int
    technique_agreement: Dict[str, float]
    execution_time: float
    coverage_percentage: float
    
    @property
    def confidence_distribution(self) -> Dict[str, int]:
        """Get the distribution of findings by confidence level."""
        return {
            "high": self.high_confidence,
            "medium": self.medium_confidence,
            "low": self.low_confidence
        }
    
    @property
    def has_critical_issues(self) -> bool:
        """Check if there are any critical issues."""
        return self.critical_issues > 0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert summary to dictionary."""
        return {
            "total_findings": self.total_findings,
            "high_confidence": self.high_confidence,
            "medium_confidence": self.medium_confidence,
            "low_confidence": self.low_confidence,
            "critical_issues": self.critical_issues,
            "technique_agreement": self.technique_agreement,
            "execution_time": self.execution_time,
            "coverage_percentage": self.coverage_percentage,
            "confidence_distribution": self.confidence_distribution,
            "has_critical_issues": self.has_critical_issues
        }