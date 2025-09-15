#!/usr/bin/env python3
"""
Recursive Impact Analyzer

This module performs recursive impact analysis to find all elements
that are affected by a change, following dependency chains.
"""

import logging
from typing import List, Set, Dict, Any, Optional
from dataclasses import dataclass, asdict
from collections import defaultdict, deque
from pathlib import Path

from .code_dependency_analyzer import CodeElement, Dependency, DependencyGraph, ImpactChain
from .change_detector import ElementChange

logger = logging.getLogger(__name__)

@dataclass
class RecursiveImpactResult:
    """Result of recursive impact analysis"""
    root_change: ElementChange
    impact_chains: List[ImpactChain]
    total_affected_elements: int
    max_chain_depth: int
    critical_paths: List[List[CodeElement]]
    risk_assessment: Dict[str, Any]

class RecursiveImpactAnalyzer:
    """Analyzes recursive impacts of code changes"""
    
    def __init__(self, dependency_graph: DependencyGraph):
        self.graph = dependency_graph
        self.visited_elements: Set[str] = set()
        self.impact_cache: Dict[str, RecursiveImpactResult] = {}
    
    def analyze_recursive_impact(self, change: ElementChange, max_depth: int = 10) -> RecursiveImpactResult:
        """Analyze recursive impact of a code change"""
        cache_key = self._get_cache_key(change)
        
        if cache_key in self.impact_cache:
            logger.info(f"Using cached result for {cache_key}")
            return self.impact_cache[cache_key]
        
        logger.info(f"Analyzing recursive impact for {change.element_name} ({change.element_type})")
        
        # Find the changed element in the graph
        changed_element = self._find_element_in_graph(change)
        if not changed_element:
            logger.warning(f"Could not find element {change.element_name} in dependency graph")
            return self._create_empty_result(change)
        
        # Find all impact chains
        impact_chains = self._find_all_impact_chains(changed_element, max_depth)
        
        # Find critical paths
        critical_paths = self._find_critical_paths(changed_element, max_depth)
        
        # Assess risk
        risk_assessment = self._assess_risk(change, impact_chains, critical_paths)
        
        result = RecursiveImpactResult(
            root_change=change,
            impact_chains=impact_chains,
            total_affected_elements=self._count_unique_affected_elements(impact_chains),
            max_chain_depth=self._get_max_chain_depth(impact_chains),
            critical_paths=critical_paths,
            risk_assessment=risk_assessment
        )
        
        # Cache the result
        self.impact_cache[cache_key] = result
        
        return result
    
    def _find_element_in_graph(self, change: ElementChange) -> Optional[CodeElement]:
        """Find the changed element in the dependency graph"""
        # Try exact match first
        for element in self.graph.elements.values():
            if (element.name == change.element_name and 
                element.type == change.element_type and
                element.file_path == change.file_path):
                return element
        
        # Try fuzzy match (same name and type, different file)
        for element in self.graph.elements.values():
            if (element.name == change.element_name and 
                element.type == change.element_type):
                logger.info(f"Found element {element.name} in different file: {element.file_path}")
                return element
        
        return None
    
    def _find_all_impact_chains(self, root_element: CodeElement, max_depth: int) -> List[ImpactChain]:
        """Find all impact chains starting from the root element"""
        impact_chains = []
        self.visited_elements.clear()
        
        # Use BFS to find all impact paths
        queue = deque([(root_element, 0, [])])  # (element, depth, path)
        
        while queue:
            current_element, depth, path = queue.popleft()
            
            if depth >= max_depth:
                continue
            
            element_key = self.graph._get_element_key(current_element)
            if element_key in self.visited_elements:
                continue
            
            self.visited_elements.add(element_key)
            
            # Find all elements that depend on current element
            dependents = self.graph.get_dependents(current_element)
            
            if not dependents:
                # End of chain
                if len(path) > 0:
                    impact_chain = self._create_impact_chain(root_element, path + [current_element])
                    impact_chains.append(impact_chain)
            else:
                # Continue the chain
                for dependent in dependents:
                    new_path = path + [current_element]
                    queue.append((dependent, depth + 1, new_path))
        
        return impact_chains
    
    def _find_critical_paths(self, root_element: CodeElement, max_depth: int) -> List[List[CodeElement]]:
        """Find critical paths that have the highest impact"""
        critical_paths = []
        
        # Find all paths and score them
        all_paths = self._find_all_paths(root_element, max_depth)
        
        # Score paths based on impact
        scored_paths = []
        for path in all_paths:
            score = self._score_path(path)
            scored_paths.append((score, path))
        
        # Sort by score and take top paths
        scored_paths.sort(key=lambda x: x[0], reverse=True)
        
        # Take top 5 paths as critical
        for score, path in scored_paths[:5]:
            if score > 0.5:  # Only include paths with significant impact
                critical_paths.append(path)
        
        return critical_paths
    
    def _find_all_paths(self, root_element: CodeElement, max_depth: int) -> List[List[CodeElement]]:
        """Find all possible paths from root element"""
        all_paths = []
        visited = set()
        
        def dfs(element: CodeElement, path: List[CodeElement], depth: int):
            if depth >= max_depth:
                return
            
            element_key = self.graph._get_element_key(element)
            if element_key in visited:
                return
            
            visited.add(element_key)
            current_path = path + [element]
            
            dependents = self.graph.get_dependents(element)
            
            if not dependents:
                # End of path
                all_paths.append(current_path)
            else:
                # Continue exploring
                for dependent in dependents:
                    dfs(dependent, current_path, depth + 1)
            
            visited.remove(element_key)
        
        dfs(root_element, [], 0)
        return all_paths
    
    def _score_path(self, path: List[CodeElement]) -> float:
        """Score a path based on its potential impact"""
        if not path:
            return 0.0
        
        score = 0.0
        
        for element in path:
            # Higher score for public elements
            if element.is_public:
                score += 0.3
            
            # Higher score for classes
            if element.type == 'class':
                score += 0.2
            
            # Higher score for methods
            if element.type == 'method':
                score += 0.1
            
            # Lower score for private elements
            if element.is_private:
                score -= 0.1
        
        # Normalize by path length
        return score / len(path) if len(path) > 0 else 0.0
    
    def _create_impact_chain(self, root_element: CodeElement, path: List[CodeElement]) -> ImpactChain:
        """Create an impact chain from a path"""
        if len(path) <= 1:
            impact_level = 'direct'
        elif len(path) <= 3:
            impact_level = 'indirect'
        else:
            impact_level = 'deep'
        
        # Calculate confidence based on path characteristics
        confidence = self._calculate_chain_confidence(path)
        
        # Create dependency path
        dependency_path = []
        for i in range(len(path) - 1):
            dependency = self.graph._find_dependency(path[i], path[i + 1])
            if dependency:
                dependency_path.append(dependency)
        
        return ImpactChain(
            root_change=root_element,
            affected_elements=path[1:] if len(path) > 1 else [],  # Exclude root
            dependency_path=dependency_path,
            impact_level=impact_level,
            confidence=confidence
        )
    
    def _calculate_chain_confidence(self, path: List[CodeElement]) -> float:
        """Calculate confidence in an impact chain"""
        if not path:
            return 0.0
        
        confidence = 1.0
        
        # Reduce confidence for long chains
        if len(path) > 5:
            confidence -= 0.2
        
        # Reduce confidence if chain contains private elements
        private_count = sum(1 for element in path if element.is_private)
        if private_count > 0:
            confidence -= 0.1 * private_count
        
        # Increase confidence for public elements
        public_count = sum(1 for element in path if element.is_public)
        if public_count > 0:
            confidence += 0.05 * public_count
        
        return max(0.0, min(1.0, confidence))
    
    def _count_unique_affected_elements(self, impact_chains: List[ImpactChain]) -> int:
        """Count unique elements affected across all chains"""
        unique_elements = set()
        
        for chain in impact_chains:
            for element in chain.affected_elements:
                element_key = self.graph._get_element_key(element)
                unique_elements.add(element_key)
        
        return len(unique_elements)
    
    def _get_max_chain_depth(self, impact_chains: List[ImpactChain]) -> int:
        """Get the maximum depth of impact chains"""
        max_depth = 0
        
        for chain in impact_chains:
            depth = len(chain.affected_elements)
            max_depth = max(max_depth, depth)
        
        return max_depth
    
    def _assess_risk(self, change: ElementChange, impact_chains: List[ImpactChain], critical_paths: List[List[CodeElement]]) -> Dict[str, Any]:
        """Assess the overall risk of a change"""
        risk_factors = {
            'change_type_risk': self._assess_change_type_risk(change),
            'impact_chain_risk': self._assess_impact_chain_risk(impact_chains),
            'critical_path_risk': self._assess_critical_path_risk(critical_paths),
            'element_visibility_risk': self._assess_visibility_risk(change)
        }
        
        # Calculate overall risk score
        total_risk = sum(risk_factors.values()) / len(risk_factors)
        
        # Determine risk level
        if total_risk >= 0.8:
            risk_level = 'critical'
        elif total_risk >= 0.6:
            risk_level = 'high'
        elif total_risk >= 0.4:
            risk_level = 'medium'
        else:
            risk_level = 'low'
        
        return {
            'risk_level': risk_level,
            'risk_score': total_risk,
            'risk_factors': risk_factors,
            'total_chains': len(impact_chains),
            'critical_paths_count': len(critical_paths),
            'max_affected_elements': max([len(chain.affected_elements) for chain in impact_chains], default=0)
        }
    
    def _assess_change_type_risk(self, change: ElementChange) -> float:
        """Assess risk based on change type"""
        if change.change_type == 'deleted':
            return 1.0  # Highest risk
        elif change.change_type == 'modified':
            return 0.7
        elif change.change_type == 'added':
            return 0.3
        else:
            return 0.5
    
    def _assess_impact_chain_risk(self, impact_chains: List[ImpactChain]) -> float:
        """Assess risk based on impact chains"""
        if not impact_chains:
            return 0.0
        
        # Risk increases with number of chains and their depth
        total_elements = sum(len(chain.affected_elements) for chain in impact_chains)
        max_depth = max(len(chain.affected_elements) for chain in impact_chains)
        
        # Normalize risk (0.0 to 1.0)
        chain_risk = min(1.0, (total_elements * 0.1) + (max_depth * 0.2))
        
        return chain_risk
    
    def _assess_critical_path_risk(self, critical_paths: List[List[CodeElement]]) -> float:
        """Assess risk based on critical paths"""
        if not critical_paths:
            return 0.0
        
        # Risk increases with number of critical paths
        return min(1.0, len(critical_paths) * 0.2)
    
    def _assess_visibility_risk(self, change: ElementChange) -> float:
        """Assess risk based on element visibility"""
        if change.impact_level == 'high':
            return 0.8
        elif change.impact_level == 'medium':
            return 0.5
        elif change.impact_level == 'low':
            return 0.2
        else:
            return 0.5
    
    def _create_empty_result(self, change: ElementChange) -> RecursiveImpactResult:
        """Create an empty result when element is not found"""
        return RecursiveImpactResult(
            root_change=change,
            impact_chains=[],
            total_affected_elements=0,
            max_chain_depth=0,
            critical_paths=[],
            risk_assessment={
                'risk_level': 'unknown',
                'risk_score': 0.0,
                'risk_factors': {},
                'total_chains': 0,
                'critical_paths_count': 0,
                'max_affected_elements': 0
            }
        )
    
    def _get_cache_key(self, change: ElementChange) -> str:
        """Get cache key for a change"""
        return f"{change.file_path}:{change.element_name}:{change.element_type}:{change.change_type}"
