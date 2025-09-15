package com.automotive.impact.psi

import com.intellij.openapi.project.Project
import com.intellij.psi.PsiManager
import com.intellij.psi.PsiFile
import com.intellij.psi.PsiElement
import com.intellij.psi.util.PsiTreeUtil
import com.intellij.openapi.vfs.VirtualFile
import com.intellij.openapi.vfs.LocalFileSystem
import com.intellij.psi.search.FilenameIndex
import com.intellij.psi.search.GlobalSearchScope
import com.intellij.openapi.util.Disposer
import org.jetbrains.kotlin.idea.KotlinFileType
import org.jetbrains.kotlin.psi.*
import org.jetbrains.kotlin.psi.psiUtil.getStrictParentOfType
import org.jetbrains.kotlin.psi.psiUtil.collectDescendantsOfType
import org.jetbrains.kotlin.name.Name
import java.io.File
import java.util.concurrent.ConcurrentHashMap

/**
 * High-accuracy Kotlin PSI parser for comprehensive code analysis
 */
class KotlinPsiParser(private val project: Project) {
    
    private val fileCache = ConcurrentHashMap<String, KtFile>()
    private val elementCache = ConcurrentHashMap<String, List<PsiElement>>()
    
    /**
     * Parse a Kotlin file and return PSI representation
     */
    fun parseFile(filePath: String): KtFile? {
        return fileCache.getOrPut(filePath) {
            try {
                val virtualFile = LocalFileSystem.getInstance().findFileByPath(filePath)
                if (virtualFile != null) {
                    PsiManager.getInstance(project).findFile(virtualFile) as? KtFile
                } else {
                    null
                }
            } catch (e: Exception) {
                null
            }
        }
    }
    
    /**
     * Parse multiple files in parallel
     */
    fun parseFiles(filePaths: List<String>): Map<String, KtFile> {
        return filePaths.parallelStream().collect(
            java.util.stream.Collectors.toMap(
                { it },
                { parseFile(it) },
                { existing, _ -> existing },
                { ConcurrentHashMap() }
            )
        ).filterValues { it != null }
    }
    
    /**
     * Extract all classes from a Kotlin file
     */
    fun extractClasses(ktFile: KtFile): List<KtClass> {
        return ktFile.collectDescendantsOfType<KtClass>()
    }
    
    /**
     * Extract all functions from a Kotlin file
     */
    fun extractFunctions(ktFile: KtFile): List<KtNamedFunction> {
        return ktFile.collectDescendantsOfType<KtNamedFunction>()
    }
    
    /**
     * Extract all properties from a Kotlin file
     */
    fun extractProperties(ktFile: KtFile): List<KtProperty> {
        return ktFile.collectDescendantsOfType<KtProperty>()
    }
    
    /**
     * Extract all import statements from a Kotlin file
     */
    fun extractImports(ktFile: KtFile): List<KtImportDirective> {
        return ktFile.importDirectives.toList()
    }
    
    /**
     * Find all references to a specific element
     */
    fun findReferences(element: KtNamedDeclaration): List<KtReferenceExpression> {
        val references = mutableListOf<KtReferenceExpression>()
        
        // Search in the same file
        references.addAll(findReferencesInFile(element.containingKtFile, element))
        
        // Search in other files (simplified - in real implementation, use proper indexing)
        // This would require more sophisticated search infrastructure
        
        return references
    }
    
    /**
     * Find references to an element within a specific file
     */
    private fun findReferencesInFile(file: KtFile, target: KtNamedDeclaration): List<KtReferenceExpression> {
        val references = mutableListOf<KtReferenceExpression>()
        val targetName = target.name ?: return references
        
        file.collectDescendantsOfType<KtReferenceExpression> { refExpr ->
            when (refExpr) {
                is KtNameReferenceExpression -> {
                    if (refExpr.getReferencedName() == targetName) {
                        references.add(refExpr)
                    }
                }
                is KtCallExpression -> {
                    val callee = refExpr.calleeExpression
                    if (callee is KtNameReferenceExpression && callee.getReferencedName() == targetName) {
                        references.add(refExpr)
                    }
                }
            }
            true
        }
        
        return references
    }
    
    /**
     * Analyze method calls within a function
     */
    fun analyzeMethodCalls(function: KtNamedFunction): List<MethodCall> {
        val methodCalls = mutableListOf<MethodCall>()
        
        function.collectDescendantsOfType<KtCallExpression> { callExpr ->
            val callee = callExpr.calleeExpression
            if (callee is KtNameReferenceExpression) {
                methodCalls.add(
                    MethodCall(
                        callerFunction = function,
                        calledMethod = callee.getReferencedName(),
                        callSite = callExpr,
                        arguments = callExpr.valueArguments.map { it.text }
                    )
                )
            }
            true
        }
        
        return methodCalls
    }
    
    /**
     * Analyze property access within a function
     */
    fun analyzePropertyAccess(function: KtNamedFunction): List<PropertyAccess> {
        val propertyAccesses = mutableListOf<PropertyAccess>()
        
        function.collectDescendantsOfType<KtPropertyAccessExpression> { propExpr ->
            val receiver = propExpr.receiverExpression
            val propertyName = propExpr.referencedName
            
            if (propertyName != null) {
                propertyAccesses.add(
                    PropertyAccess(
                        accessingFunction = function,
                        propertyName = propertyName,
                        receiverType = receiver?.text,
                        accessSite = propExpr
                    )
                )
            }
            true
        }
        
        return propertyAccesses
    }
    
    /**
     * Analyze class usage (instantiation, inheritance)
     */
    fun analyzeClassUsage(ktClass: KtClass): List<ClassUsage> {
        val classUsages = mutableListOf<ClassUsage>()
        
        // Find inheritance
        val superTypes = ktClass.superTypeListEntries
        superTypes.forEach { superType ->
            classUsages.add(
                ClassUsage(
                    usingClass = ktClass,
                    usedClass = superType.text,
                    usageType = ClassUsageType.INHERITANCE,
                    usageSite = superType
                )
            )
        }
        
        // Find instantiation (simplified - would need proper reference resolution)
        ktClass.containingKtFile.collectDescendantsOfType<KtCallExpression> { callExpr ->
            val callee = callExpr.calleeExpression
            if (callee is KtNameReferenceExpression && callee.getReferencedName() == ktClass.name) {
                classUsages.add(
                    ClassUsage(
                        usingClass = null, // Would need to find the containing class/function
                        usedClass = ktClass.name ?: "",
                        usageType = ClassUsageType.INSTANTIATION,
                        usageSite = callExpr
                    )
                )
            }
            true
        }
        
        return classUsages
    }
    
    /**
     * Get the visibility of a declaration
     */
    fun getVisibility(declaration: KtNamedDeclaration): Visibility {
        return when {
            declaration.hasModifier(KtTokens.PUBLIC_KEYWORD) -> Visibility.PUBLIC
            declaration.hasModifier(KtTokens.PRIVATE_KEYWORD) -> Visibility.PRIVATE
            declaration.hasModifier(KtTokens.PROTECTED_KEYWORD) -> Visibility.PROTECTED
            declaration.hasModifier(KtTokens.INTERNAL_KEYWORD) -> Visibility.INTERNAL
            else -> {
                // Default visibility rules for Kotlin
                when (declaration) {
                    is KtClass -> if (declaration.isTopLevel()) Visibility.PUBLIC else Visibility.INTERNAL
                    is KtNamedFunction -> if (declaration.isTopLevel()) Visibility.PUBLIC else Visibility.INTERNAL
                    is KtProperty -> if (declaration.isTopLevel()) Visibility.PUBLIC else Visibility.INTERNAL
                    else -> Visibility.INTERNAL
                }
            }
        }
    }
    
    /**
     * Check if a declaration is abstract
     */
    fun isAbstract(declaration: KtNamedDeclaration): Boolean {
        return declaration.hasModifier(KtTokens.ABSTRACT_KEYWORD)
    }
    
    /**
     * Check if a declaration is open (can be overridden)
     */
    fun isOpen(declaration: KtNamedDeclaration): Boolean {
        return declaration.hasModifier(KtTokens.OPEN_KEYWORD)
    }
    
    /**
     * Check if a declaration is final (cannot be overridden)
     */
    fun isFinal(declaration: KtNamedDeclaration): Boolean {
        return declaration.hasModifier(KtTokens.FINAL_KEYWORD)
    }
    
    /**
     * Get the containing class of a declaration
     */
    fun getContainingClass(declaration: KtNamedDeclaration): KtClass? {
        return declaration.getStrictParentOfType<KtClass>()
    }
    
    /**
     * Get the package name of a file
     */
    fun getPackageName(ktFile: KtFile): String {
        return ktFile.packageFqName.asString()
    }
    
    /**
     * Clear caches
     */
    fun clearCache() {
        fileCache.clear()
        elementCache.clear()
    }
}

/**
 * Data classes for analysis results
 */
data class MethodCall(
    val callerFunction: KtNamedFunction,
    val calledMethod: String,
    val callSite: KtCallExpression,
    val arguments: List<String>
)

data class PropertyAccess(
    val accessingFunction: KtNamedFunction,
    val propertyName: String,
    val receiverType: String?,
    val accessSite: KtPropertyAccessExpression
)

data class ClassUsage(
    val usingClass: KtClass?,
    val usedClass: String,
    val usageType: ClassUsageType,
    val usageSite: PsiElement
)

enum class ClassUsageType {
    INHERITANCE,
    INSTANTIATION,
    COMPOSITION,
    REFERENCE
}

enum class Visibility {
    PUBLIC,
    PRIVATE,
    PROTECTED,
    INTERNAL
}
