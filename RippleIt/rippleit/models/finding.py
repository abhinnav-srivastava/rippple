"""
RippleIt Finding Models

Defines the core data structures for representing analysis findings.
"""

from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Dict, Any, Optional


class FindingSeverity(Enum):
    """Severity levels for findings."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class FindingType(Enum):
    """Types of findings."""
    IMPACT_CHAIN = "impact_chain"
    DEPENDENCY = "dependency"
    NAMING_ISSUE = "naming_issue"
    COMPLEXITY = "complexity"
    SECURITY = "security"
    PERFORMANCE = "performance"
    MAINTAINABILITY = "maintainability"


@dataclass
class RippleFinding:
    """
    Represents a single finding from the analysis.
    
    This is the unified structure that consolidates findings from all
    analysis techniques into a consistent format.
    """
    id: str
    title: str
    description: str
    severity: FindingSeverity
    finding_type: FindingType
    file_path: Path
    line_number: Optional[int] = None
    column_number: Optional[int] = None
    confidence_score: float = 1.0
    analyzer_name: str = ""
    technique: str = ""
    context: Optional[Dict[str, Any]] = None
    
    @property
    def is_critical(self) -> bool:
        """Check if this finding is critical."""
        return self.severity == FindingSeverity.CRITICAL
    
    @property
    def is_high_confidence(self) -> bool:
        """Check if this finding has high confidence."""
        return self.confidence_score >= 0.8
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'severity': self.severity.value,
            'finding_type': self.finding_type.value,
            'file_path': str(self.file_path),
            'line_number': self.line_number,
            'column_number': self.column_number,
            'confidence_score': self.confidence_score,
            'analyzer_name': self.analyzer_name,
            'technique': self.technique,
            'context': self.context,
            'is_critical': self.is_critical,
            'is_high_confidence': self.is_high_confidence
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'RippleFinding':
        """Create from dictionary."""
        return cls(
            id=data['id'],
            title=data['title'],
            description=data['description'],
            severity=FindingSeverity(data['severity']),
            finding_type=FindingType(data['finding_type']),
            file_path=Path(data['file_path']),
            line_number=data.get('line_number'),
            column_number=data.get('column_number'),
            confidence_score=data.get('confidence_score', 1.0),
            analyzer_name=data.get('analyzer_name', ''),
            technique=data.get('technique', ''),
            context=data.get('context')
        )
