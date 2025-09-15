#!/usr/bin/env python3
"""
Code-Level Dependency Analyzer

This module analyzes internal dependencies within app source code,
tracking how changes to methods, classes, and variables affect other parts of the code.
"""

import os
import re
import json
import logging
from typing import Dict, List, Set, Tuple, Optional, Any
from dataclasses import dataclass, asdict
from pathlib import Path
from collections import defaultdict, deque

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class CodeElement:
    """Represents a code element (method, class, variable)"""
    name: str
    type: str  # 'class', 'method', 'variable', 'property'
    file_path: str
    line_number: int
    signature: str
    is_public: bool = False
    is_private: bool = False
    is_protected: bool = False

@dataclass
class Dependency:
    """Represents a dependency between code elements"""
    from_element: CodeElement
    to_element: CodeElement
    dependency_type: str  # 'method_call', 'class_usage', 'variable_access', 'inheritance'
    usage_context: str  # Context where the dependency is used

@dataclass
class ImpactChain:
    """Represents a chain of impacts from a change"""
    root_change: CodeElement
    affected_elements: List[CodeElement]
    dependency_path: List[Dependency]
    impact_level: str  # 'direct', 'indirect', 'deep'
    confidence: float  # 0.0 to 1.0

@dataclass
class CodeChange:
    """Represents a code change"""
    file_path: str
    change_type: str  # 'added', 'modified', 'deleted'
    line_number: int
    content: str
    old_content: Optional[str] = None
    element_type: Optional[str] = None  # 'method', 'class', 'variable'
    element_name: Optional[str] = None

class KotlinCodeParser:
    """Parses Kotlin code to extract code elements and dependencies"""
    
    def __init__(self):
        self.elements: List[CodeElement] = []
        self.dependencies: List[Dependency] = []
        
    def parse_file(self, file_path: Path) -> Tuple[List[CodeElement], List[Dependency]]:
        """Parse a Kotlin file and extract elements and dependencies"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            elements = self._extract_elements(content, file_path)
            dependencies = self._extract_dependencies(content, elements, file_path)
            
            return elements, dependencies
            
        except Exception as e:
            logger.error(f"Error parsing {file_path}: {e}")
            return [], []
    
    def _extract_elements(self, content: str, file_path: Path) -> List[CodeElement]:
        """Extract code elements from Kotlin content"""
        elements = []
        lines = content.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            # Extract classes
            class_match = re.search(r'(?:public\s+|private\s+|internal\s+|protected\s+)?(?:open\s+|abstract\s+|data\s+|sealed\s+)?class\s+(\w+)', line)
            if class_match:
                elements.append(CodeElement(
                    name=class_match.group(1),
                    type='class',
                    file_path=str(file_path),
                    line_number=line_num,
                    signature=line.strip(),
                    is_public='public' in line,
                    is_private='private' in line,
                    is_protected='protected' in line
                ))
            
            # Extract functions/methods
            func_match = re.search(r'(?:public\s+|private\s+|internal\s+|protected\s+)?(?:override\s+|open\s+|abstract\s+)?fun\s+(\w+)\s*\([^)]*\)\s*(?::\s*([^{=]+))?', line)
            if func_match:
                elements.append(CodeElement(
                    name=func_match.group(1),
                    type='method',
                    file_path=str(file_path),
                    line_number=line_num,
                    signature=line.strip(),
                    is_public='public' in line,
                    is_private='private' in line,
                    is_protected='protected' in line
                ))
            
            # Extract variables/properties
            var_match = re.search(r'(?:public\s+|private\s+|internal\s+|protected\s+)?(?:val\s+|var\s+)(\w+)\s*(?::\s*([^=\s]+))?', line)
            if var_match:
                elements.append(CodeElement(
                    name=var_match.group(1),
                    type='variable',
                    file_path=str(file_path),
                    line_number=line_num,
                    signature=line.strip(),
                    is_public='public' in line,
                    is_private='private' in line,
                    is_protected='protected' in line
                ))
        
        return elements
    
    def _extract_dependencies(self, content: str, elements: List[CodeElement], file_path: Path) -> List[Dependency]:
        """Extract dependencies between code elements"""
        dependencies = []
        lines = content.split('\n')
        
        for line_num, line in enumerate(lines, 1):
            # Find method calls
            method_calls = re.findall(r'(\w+)\s*\(', line)
            for method_name in method_calls:
                # Find the method element
                method_element = next((e for e in elements if e.name == method_name and e.type == 'method'), None)
                if method_element:
                    # Create dependency from current line to the method
                    caller_element = self._get_element_at_line(elements, line_num)
                    if caller_element:
                        dependencies.append(Dependency(
                            from_element=caller_element,
                            to_element=method_element,
                            dependency_type='method_call',
                            usage_context=line.strip()
                        ))
            
            # Find variable/field access
            var_access = re.findall(r'(\w+)\.(\w+)', line)
            for obj_name, var_name in var_access:
                # Find the variable element
                var_element = next((e for e in elements if e.name == var_name and e.type == 'variable'), None)
                if var_element:
                    caller_element = self._get_element_at_line(elements, line_num)
                    if caller_element:
                        dependencies.append(Dependency(
                            from_element=caller_element,
                            to_element=var_element,
                            dependency_type='variable_access',
                            usage_context=line.strip()
                        ))
            
            # Find class usage/instantiation
            class_usage = re.findall(r'(\w+)\s*\(', line)
            for class_name in class_usage:
                class_element = next((e for e in elements if e.name == class_name and e.type == 'class'), None)
                if class_element:
                    caller_element = self._get_element_at_line(elements, line_num)
                    if caller_element:
                        dependencies.append(Dependency(
                            from_element=caller_element,
                            to_element=class_element,
                            dependency_type='class_usage',
                            usage_context=line.strip()
                        ))
        
        return dependencies
    
    def _get_element_at_line(self, elements: List[CodeElement], line_number: int) -> Optional[CodeElement]:
        """Get the code element that contains the specified line"""
        for element in elements:
            if element.line_number <= line_number:
                # Find the next element to determine the end of current element
                next_element = None
                for e in elements:
                    if e.line_number > line_number and e.line_number > element.line_number:
                        if next_element is None or e.line_number < next_element.line_number:
                            next_element = e
                
                if next_element is None or line_number < next_element.line_number:
                    return element
        
        return None

class DependencyGraph:
    """Manages the dependency graph of code elements"""
    
    def __init__(self):
        self.elements: Dict[str, CodeElement] = {}
        self.dependencies: List[Dependency] = []
        self.dependency_map: Dict[str, List[Dependency]] = defaultdict(list)
        self.reverse_dependency_map: Dict[str, List[Dependency]] = defaultdict(list)
    
    def add_element(self, element: CodeElement):
        """Add a code element to the graph"""
        key = self._get_element_key(element)
        self.elements[key] = element
    
    def add_dependency(self, dependency: Dependency):
        """Add a dependency to the graph"""
        self.dependencies.append(dependency)
        
        from_key = self._get_element_key(dependency.from_element)
        to_key = self._get_element_key(dependency.to_element)
        
        self.dependency_map[from_key].append(dependency)
        self.reverse_dependency_map[to_key].append(dependency)
    
    def get_dependents(self, element: CodeElement) -> List[CodeElement]:
        """Get all elements that depend on the given element"""
        key = self._get_element_key(element)
        dependents = []
        
        for dependency in self.reverse_dependency_map[key]:
            dependents.append(dependency.from_element)
        
        return dependents
    
    def get_dependencies(self, element: CodeElement) -> List[CodeElement]:
        """Get all elements that the given element depends on"""
        key = self._get_element_key(element)
        dependencies = []
        
        for dependency in self.dependency_map[key]:
            dependencies.append(dependency.to_element)
        
        return dependencies
    
    def find_impact_chain(self, changed_element: CodeElement, max_depth: int = 5) -> ImpactChain:
        """Find the complete impact chain for a changed element"""
        visited = set()
        impact_path = []
        affected_elements = []
        
        def dfs(element: CodeElement, depth: int):
            if depth > max_depth or self._get_element_key(element) in visited:
                return
            
            visited.add(self._get_element_key(element))
            affected_elements.append(element)
            
            # Find all elements that depend on this element
            dependents = self.get_dependents(element)
            for dependent in dependents:
                if self._get_element_key(dependent) not in visited:
                    # Find the dependency that connects them
                    dependency = self._find_dependency(dependent, element)
                    if dependency:
                        impact_path.append(dependency)
                    dfs(dependent, depth + 1)
        
        dfs(changed_element, 0)
        
        # Determine impact level
        if len(affected_elements) == 1:
            impact_level = 'direct'
        elif len(affected_elements) <= 3:
            impact_level = 'indirect'
        else:
            impact_level = 'deep'
        
        # Calculate confidence based on dependency types and visibility
        confidence = self._calculate_confidence(changed_element, affected_elements, impact_path)
        
        return ImpactChain(
            root_change=changed_element,
            affected_elements=affected_elements,
            dependency_path=impact_path,
            impact_level=impact_level,
            confidence=confidence
        )
    
    def _find_dependency(self, from_element: CodeElement, to_element: CodeElement) -> Optional[Dependency]:
        """Find the dependency between two elements"""
        from_key = self._get_element_key(from_element)
        
        for dependency in self.dependency_map[from_key]:
            if self._get_element_key(dependency.to_element) == self._get_element_key(to_element):
                return dependency
        
        return None
    
    def _calculate_confidence(self, root: CodeElement, affected: List[CodeElement], path: List[Dependency]) -> float:
        """Calculate confidence in the impact analysis"""
        if not affected:
            return 0.0
        
        # Base confidence
        confidence = 0.8
        
        # Reduce confidence for deep chains
        if len(affected) > 5:
            confidence -= 0.2
        
        # Increase confidence for public elements
        if root.is_public:
            confidence += 0.1
        
        # Reduce confidence for private elements (less likely to have external impact)
        if root.is_private:
            confidence -= 0.2
        
        return max(0.0, min(1.0, confidence))
    
    def _get_element_key(self, element: CodeElement) -> str:
        """Get a unique key for an element"""
        return f"{element.file_path}:{element.line_number}:{element.name}:{element.type}"

class CodeImpactAnalyzer:
    """Main analyzer for code-level impact analysis"""
    
    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
        self.parser = KotlinCodeParser()
        self.graph = DependencyGraph()
        self.analyzed_files: Set[str] = set()
    
    def analyze_project(self, app_path: str) -> Dict[str, Any]:
        """Analyze an entire app for dependencies"""
        app_dir = self.project_root / app_path
        if not app_dir.exists():
            logger.error(f"App directory not found: {app_dir}")
            return {}
        
        logger.info(f"Analyzing app: {app_path}")
        
        # Find all Kotlin files
        kotlin_files = list(app_dir.rglob("*.kt"))
        
        # Parse all files and build dependency graph
        for file_path in kotlin_files:
            self._analyze_file(file_path)
        
        return {
            'total_elements': len(self.graph.elements),
            'total_dependencies': len(self.graph.dependencies),
            'analyzed_files': len(self.analyzed_files)
        }
    
    def _analyze_file(self, file_path: Path):
        """Analyze a single file and add to dependency graph"""
        if str(file_path) in self.analyzed_files:
            return
        
        logger.info(f"Analyzing file: {file_path}")
        
        elements, dependencies = self.parser.parse_file(file_path)
        
        # Add elements to graph
        for element in elements:
            self.graph.add_element(element)
        
        # Add dependencies to graph
        for dependency in dependencies:
            self.graph.add_dependency(dependency)
        
        self.analyzed_files.add(str(file_path))
    
    def analyze_change(self, change: CodeChange) -> ImpactChain:
        """Analyze the impact of a specific code change"""
        # Find the element that was changed
        changed_element = self._find_changed_element(change)
        
        if not changed_element:
            logger.warning(f"Could not find changed element for: {change}")
            return ImpactChain(
                root_change=CodeElement(
                    name=change.element_name or "unknown",
                    type=change.element_type or "unknown",
                    file_path=change.file_path,
                    line_number=change.line_number,
                    signature=change.content
                ),
                affected_elements=[],
                dependency_path=[],
                impact_level='unknown',
                confidence=0.0
            )
        
        # Find impact chain
        impact_chain = self.graph.find_impact_chain(changed_element)
        
        return impact_chain
    
    def _find_changed_element(self, change: CodeChange) -> Optional[CodeElement]:
        """Find the code element that corresponds to a change"""
        # First, analyze the file if not already analyzed
        file_path = Path(change.file_path)
        if str(file_path) not in self.analyzed_files:
            self._analyze_file(file_path)
        
        # Look for element at the change location
        for element in self.graph.elements.values():
            if (element.file_path == change.file_path and 
                abs(element.line_number - change.line_number) <= 5):  # Within 5 lines
                return element
        
        # If not found, try to create a temporary element
        if change.element_name and change.element_type:
            return CodeElement(
                name=change.element_name,
                type=change.element_type,
                file_path=change.file_path,
                line_number=change.line_number,
                signature=change.content
            )
        
        return None
    
    def generate_dependency_report(self, output_path: str):
        """Generate a comprehensive dependency report"""
        report = {
            'summary': {
                'total_elements': len(self.graph.elements),
                'total_dependencies': len(self.graph.dependencies),
                'analyzed_files': len(self.analyzed_files),
                'elements_by_type': self._count_elements_by_type(),
                'dependencies_by_type': self._count_dependencies_by_type()
            },
            'elements': [asdict(element) for element in self.graph.elements.values()],
            'dependencies': [asdict(dependency) for dependency in self.graph.dependencies],
            'files': list(self.analyzed_files)
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Dependency report generated: {output_path}")
    
    def _count_elements_by_type(self) -> Dict[str, int]:
        """Count elements by type"""
        counts = defaultdict(int)
        for element in self.graph.elements.values():
            counts[element.type] += 1
        return dict(counts)
    
    def _count_dependencies_by_type(self) -> Dict[str, int]:
        """Count dependencies by type"""
        counts = defaultdict(int)
        for dependency in self.graph.dependencies:
            counts[dependency.dependency_type] += 1
        return dict(counts)
