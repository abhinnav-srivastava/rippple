package com.automotive.impact.analysis

import com.automotive.impact.psi.*
import com.automotive.impact.model.*
import com.intellij.openapi.project.Project
import com.intellij.psi.PsiElement
import com.intellij.psi.util.PsiTreeUtil
import org.jetbrains.kotlin.psi.*
import org.jetbrains.kotlin.psi.psiUtil.collectDescendantsOfType
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.atomic.AtomicInteger

/**
 * Comprehensive dependency analyzer using PSI for accurate analysis
 */
class DependencyAnalyzer(
    private val project: Project,
    private val psiParser: KotlinPsiParser
) {
    
    private val dependencyGraph = ConcurrentHashMap<String, MutableSet<Dependency>>()
    private val elementRegistry = ConcurrentHashMap<String, CodeElement>()
    private val reverseDependencies = ConcurrentHashMap<String, MutableSet<String>>()
    
    /**
     * Analyze dependencies in a single file
     */
    fun analyzeFile(filePath: String): FileAnalysisResult {
        val ktFile = psiParser.parseFile(filePath) ?: return FileAnalysisResult.empty()
        
        val classes = psiParser.extractClasses(ktFile)
        val functions = psiParser.extractFunctions(ktFile)
        val properties = psiParser.extractProperties(ktFile)
        val imports = psiParser.extractImports(ktFile)
        
        val elements = mutableListOf<CodeElement>()
        val dependencies = mutableListOf<Dependency>()
        
        // Register all elements
        classes.forEach { ktClass ->
            val element = CodeElement.fromKtClass(ktClass, psiParser)
            elements.add(element)
            elementRegistry[element.id] = element
        }
        
        functions.forEach { function ->
            val element = CodeElement.fromKtFunction(function, psiParser)
            elements.add(element)
            elementRegistry[element.id] = element
        }
        
        properties.forEach { property ->
            val element = CodeElement.fromKtProperty(property, psiParser)
            elements.add(element)
            elementRegistry[element.id] = element
        }
        
        // Analyze dependencies
        functions.forEach { function ->
            dependencies.addAll(analyzeFunctionDependencies(function))
        }
        
        classes.forEach { ktClass ->
            dependencies.addAll(analyzeClassDependencies(ktClass))
        }
        
        properties.forEach { property ->
            dependencies.addAll(analyzePropertyDependencies(property))
        }
        
        // Update dependency graph
        dependencies.forEach { dependency ->
            dependencyGraph.getOrPut(dependency.fromElementId) { mutableSetOf() }.add(dependency)
            reverseDependencies.getOrPut(dependency.toElementId) { mutableSetOf() }.add(dependency.fromElementId)
        }
        
        return FileAnalysisResult(
            filePath = filePath,
            packageName = psiParser.getPackageName(ktFile),
            elements = elements,
            dependencies = dependencies,
            imports = imports.map { it.text }
        )
    }
    
    /**
     * Analyze dependencies in multiple files
     */
    fun analyzeFiles(filePaths: List<String>): ProjectAnalysisResult {
        val fileResults = filePaths.map { analyzeFile(it) }
        
        return ProjectAnalysisResult(
            files = fileResults,
            totalElements = elementRegistry.size,
            totalDependencies = dependencyGraph.values.sumOf { it.size },
            dependencyGraph = dependencyGraph.toMap(),
            reverseDependencies = reverseDependencies.toMap()
        )
    }
    
    /**
     * Analyze dependencies within a function
     */
    private fun analyzeFunctionDependencies(function: KtNamedFunction): List<Dependency> {
        val dependencies = mutableListOf<Dependency>()
        val functionId = CodeElement.getId(function, psiParser)
        
        // Analyze method calls
        val methodCalls = psiParser.analyzeMethodCalls(function)
        methodCalls.forEach { methodCall ->
            // Try to find the target function
            val targetFunction = findFunctionByName(methodCall.calledMethod, function.containingKtFile)
            if (targetFunction != null) {
                val targetId = CodeElement.getId(targetFunction, psiParser)
                dependencies.add(
                    Dependency(
                        fromElementId = functionId,
                        toElementId = targetId,
                        dependencyType = DependencyType.METHOD_CALL,
                        usageContext = methodCall.callSite.text,
                        confidence = 0.9
                    )
                )
            }
        }
        
        // Analyze property access
        val propertyAccesses = psiParser.analyzePropertyAccess(function)
        propertyAccesses.forEach { propertyAccess ->
            val targetProperty = findPropertyByName(propertyAccess.propertyName, function.containingKtFile)
            if (targetProperty != null) {
                val targetId = CodeElement.getId(targetProperty, psiParser)
                dependencies.add(
                    Dependency(
                        fromElementId = functionId,
                        toElementId = targetId,
                        dependencyType = DependencyType.PROPERTY_ACCESS,
                        usageContext = propertyAccess.accessSite.text,
                        confidence = 0.8
                    )
                )
            }
        }
        
        return dependencies
    }
    
    /**
     * Analyze dependencies within a class
     */
    private fun analyzeClassDependencies(ktClass: KtClass): List<Dependency> {
        val dependencies = mutableListOf<Dependency>()
        val classId = CodeElement.getId(ktClass, psiParser)
        
        // Analyze inheritance
        val superTypes = ktClass.superTypeListEntries
        superTypes.forEach { superType ->
            val superClassName = extractClassName(superType.text)
            if (superClassName != null) {
                val superClass = findClassByName(superClassName, ktClass.containingKtFile)
                if (superClass != null) {
                    val superClassId = CodeElement.getId(superClass, psiParser)
                    dependencies.add(
                        Dependency(
                            fromElementId = classId,
                            toElementId = superClassId,
                            dependencyType = DependencyType.INHERITANCE,
                            usageContext = superType.text,
                            confidence = 1.0
                        )
                    )
                }
            }
        }
        
        // Analyze class composition (properties of class type)
        ktClass.collectDescendantsOfType<KtProperty> { property ->
            val propertyType = property.typeReference?.text
            if (propertyType != null && !propertyType.startsWith("List<") && !propertyType.startsWith("Set<")) {
                val referencedClass = findClassByName(propertyType, ktClass.containingKtFile)
                if (referencedClass != null) {
                    val referencedClassId = CodeElement.getId(referencedClass, psiParser)
                    dependencies.add(
                        Dependency(
                            fromElementId = classId,
                            toElementId = referencedClassId,
                            dependencyType = DependencyType.COMPOSITION,
                            usageContext = property.text,
                            confidence = 0.8
                        )
                    )
                }
            }
            true
        }
        
        return dependencies
    }
    
    /**
     * Analyze dependencies within a property
     */
    private fun analyzePropertyDependencies(property: KtProperty): List<Dependency> {
        val dependencies = mutableListOf<Dependency>()
        val propertyId = CodeElement.getId(property, psiParser)
        
        // Analyze property type dependencies
        val propertyType = property.typeReference?.text
        if (propertyType != null) {
            val referencedClass = findClassByName(propertyType, property.containingKtFile)
            if (referencedClass != null) {
                val referencedClassId = CodeElement.getId(referencedClass, psiParser)
                dependencies.add(
                    Dependency(
                        fromElementId = propertyId,
                        toElementId = referencedClassId,
                        dependencyType = DependencyType.TYPE_DEPENDENCY,
                        usageContext = property.text,
                        confidence = 0.7
                    )
                )
            }
        }
        
        // Analyze property getter/setter dependencies
        property.getter?.let { getter ->
            getter.collectDescendantsOfType<KtCallExpression> { callExpr ->
                val callee = callExpr.calleeExpression
                if (callee is KtNameReferenceExpression) {
                    val targetFunction = findFunctionByName(callee.getReferencedName(), property.containingKtFile)
                    if (targetFunction != null) {
                        val targetId = CodeElement.getId(targetFunction, psiParser)
                        dependencies.add(
                            Dependency(
                                fromElementId = propertyId,
                                toElementId = targetId,
                                dependencyType = DependencyType.METHOD_CALL,
                                usageContext = callExpr.text,
                                confidence = 0.8
                            )
                        )
                    }
                }
                true
            }
        }
        
        property.setter?.let { setter ->
            setter.collectDescendantsOfType<KtCallExpression> { callExpr ->
                val callee = callExpr.calleeExpression
                if (callee is KtNameReferenceExpression) {
                    val targetFunction = findFunctionByName(callee.getReferencedName(), property.containingKtFile)
                    if (targetFunction != null) {
                        val targetId = CodeElement.getId(targetFunction, psiParser)
                        dependencies.add(
                            Dependency(
                                fromElementId = propertyId,
                                toElementId = targetId,
                                dependencyType = DependencyType.METHOD_CALL,
                                usageContext = callExpr.text,
                                confidence = 0.8
                            )
                        )
                    }
                }
                true
            }
        }
        
        return dependencies
    }
    
    /**
     * Find a function by name in a file
     */
    private fun findFunctionByName(name: String, ktFile: KtFile): KtNamedFunction? {
        return ktFile.collectDescendantsOfType<KtNamedFunction>().find { it.name == name }
    }
    
    /**
     * Find a class by name in a file
     */
    private fun findClassByName(name: String, ktFile: KtFile): KtClass? {
        return ktFile.collectDescendantsOfType<KtClass>().find { it.name == name }
    }
    
    /**
     * Find a property by name in a file
     */
    private fun findPropertyByName(name: String, ktFile: KtFile): KtProperty? {
        return ktFile.collectDescendantsOfType<KtProperty>().find { it.name == name }
    }
    
    /**
     * Extract class name from type reference
     */
    private fun extractClassName(typeText: String): String? {
        // Simple extraction - in real implementation, would use proper type resolution
        val cleanText = typeText.replace("()", "").trim()
        return if (cleanText.matches(Regex("[A-Z][a-zA-Z0-9]*"))) cleanText else null
    }
    
    /**
     * Get all dependencies of an element
     */
    fun getDependencies(elementId: String): Set<Dependency> {
        return dependencyGraph[elementId] ?: emptySet()
    }
    
    /**
     * Get all elements that depend on the given element
     */
    fun getDependents(elementId: String): Set<String> {
        return reverseDependencies[elementId] ?: emptySet()
    }
    
    /**
     * Get the dependency graph
     */
    fun getDependencyGraph(): Map<String, Set<Dependency>> {
        return dependencyGraph.mapValues { it.value.toSet() }
    }
    
    /**
     * Get all registered elements
     */
    fun getAllElements(): Map<String, CodeElement> {
        return elementRegistry.toMap()
    }
    
    /**
     * Clear all analysis data
     */
    fun clear() {
        dependencyGraph.clear()
        elementRegistry.clear()
        reverseDependencies.clear()
    }
}

/**
 * Data classes for analysis results
 */
data class FileAnalysisResult(
    val filePath: String,
    val packageName: String,
    val elements: List<CodeElement>,
    val dependencies: List<Dependency>,
    val imports: List<String>
) {
    companion object {
        fun empty() = FileAnalysisResult("", "", emptyList(), emptyList(), emptyList())
    }
}

data class ProjectAnalysisResult(
    val files: List<FileAnalysisResult>,
    val totalElements: Int,
    val totalDependencies: Int,
    val dependencyGraph: Map<String, Set<Dependency>>,
    val reverseDependencies: Map<String, Set<String>>
)
