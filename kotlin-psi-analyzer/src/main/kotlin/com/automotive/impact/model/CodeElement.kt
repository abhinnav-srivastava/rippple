package com.automotive.impact.model

import com.automotive.impact.psi.*
import org.jetbrains.kotlin.psi.*

/**
 * Represents a code element (class, function, property) with PSI-based analysis
 */
data class CodeElement(
    val id: String,
    val name: String,
    val type: ElementType,
    val filePath: String,
    val lineNumber: Int,
    val visibility: Visibility,
    val isAbstract: Boolean,
    val isOpen: Boolean,
    val isFinal: Boolean,
    val containingClass: String?,
    val packageName: String,
    val signature: String,
    val parameters: List<Parameter>,
    val returnType: String?,
    val annotations: List<String>
) {
    
    companion object {
        /**
         * Create CodeElement from KtClass
         */
        fun fromKtClass(ktClass: KtClass, psiParser: KotlinPsiParser): CodeElement {
            return CodeElement(
                id = getId(ktClass, psiParser),
                name = ktClass.name ?: "Anonymous",
                type = ElementType.CLASS,
                filePath = ktClass.containingFile.virtualFile?.path ?: "",
                lineNumber = ktClass.lineNumber,
                visibility = psiParser.getVisibility(ktClass),
                isAbstract = psiParser.isAbstract(ktClass),
                isOpen = psiParser.isOpen(ktClass),
                isFinal = psiParser.isFinal(ktClass),
                containingClass = psiParser.getContainingClass(ktClass)?.name,
                packageName = psiParser.getPackageName(ktClass.containingKtFile),
                signature = ktClass.text,
                parameters = emptyList(), // Classes don't have parameters
                returnType = null,
                annotations = ktClass.annotationEntries.map { it.text }
            )
        }
        
        /**
         * Create CodeElement from KtNamedFunction
         */
        fun fromKtFunction(function: KtNamedFunction, psiParser: KotlinPsiParser): CodeElement {
            return CodeElement(
                id = getId(function, psiParser),
                name = function.name ?: "Anonymous",
                type = ElementType.FUNCTION,
                filePath = function.containingFile.virtualFile?.path ?: "",
                lineNumber = function.lineNumber,
                visibility = psiParser.getVisibility(function),
                isAbstract = psiParser.isAbstract(function),
                isOpen = psiParser.isOpen(function),
                isFinal = psiParser.isFinal(function),
                containingClass = psiParser.getContainingClass(function)?.name,
                packageName = psiParser.getPackageName(function.containingKtFile),
                signature = function.text,
                parameters = function.valueParameters.map { 
                    Parameter(
                        name = it.name ?: "",
                        type = it.typeReference?.text ?: "",
                        hasDefaultValue = it.defaultValue != null,
                        isVarArg = it.isVarArg
                    )
                },
                returnType = function.typeReference?.text,
                annotations = function.annotationEntries.map { it.text }
            )
        }
        
        /**
         * Create CodeElement from KtProperty
         */
        fun fromKtProperty(property: KtProperty, psiParser: KotlinPsiParser): CodeElement {
            return CodeElement(
                id = getId(property, psiParser),
                name = property.name ?: "Anonymous",
                type = ElementType.PROPERTY,
                filePath = property.containingFile.virtualFile?.path ?: "",
                lineNumber = property.lineNumber,
                visibility = psiParser.getVisibility(property),
                isAbstract = psiParser.isAbstract(property),
                isOpen = psiParser.isOpen(property),
                isFinal = psiParser.isFinal(property),
                containingClass = psiParser.getContainingClass(property)?.name,
                packageName = psiParser.getPackageName(property.containingKtFile),
                signature = property.text,
                parameters = emptyList(), // Properties don't have parameters
                returnType = property.typeReference?.text,
                annotations = property.annotationEntries.map { it.text }
            )
        }
        
        /**
         * Generate unique ID for a PSI element
         */
        fun getId(element: KtNamedDeclaration, psiParser: KotlinPsiParser): String {
            val packageName = psiParser.getPackageName(element.containingKtFile)
            val fileName = element.containingFile.name
            val lineNumber = element.lineNumber
            val elementName = element.name ?: "Anonymous"
            val elementType = when (element) {
                is KtClass -> "class"
                is KtNamedFunction -> "function"
                is KtProperty -> "property"
                else -> "unknown"
            }
            
            return "$packageName.$fileName:$lineNumber:$elementType:$elementName"
        }
    }
    
    /**
     * Check if this element is public
     */
    fun isPublic(): Boolean = visibility == Visibility.PUBLIC
    
    /**
     * Check if this element is private
     */
    fun isPrivate(): Boolean = visibility == Visibility.PRIVATE
    
    /**
     * Check if this element is protected
     */
    fun isProtected(): Boolean = visibility == Visibility.PROTECTED
    
    /**
     * Check if this element is internal
     */
    fun isInternal(): Boolean = visibility == Visibility.INTERNAL
    
    /**
     * Check if this element can be overridden
     */
    fun canBeOverridden(): Boolean = isOpen && !isFinal
    
    /**
     * Check if this element must be overridden
     */
    fun mustBeOverridden(): Boolean = isAbstract
    
    /**
     * Get the full qualified name
     */
    fun getFullQualifiedName(): String {
        return if (containingClass != null) {
            "$packageName.$containingClass.$name"
        } else {
            "$packageName.$name"
        }
    }
    
    /**
     * Get a short display name
     */
    fun getDisplayName(): String {
        return if (containingClass != null) {
            "$containingClass.$name"
        } else {
            name
        }
    }
    
    /**
     * Check if this element is a constructor
     */
    fun isConstructor(): Boolean {
        return type == ElementType.FUNCTION && name == "constructor"
    }
    
    /**
     * Check if this element is a getter
     */
    fun isGetter(): Boolean {
        return type == ElementType.FUNCTION && name.startsWith("get")
    }
    
    /**
     * Check if this element is a setter
     */
    fun isSetter(): Boolean {
        return type == ElementType.FUNCTION && name.startsWith("set")
    }
}

/**
 * Represents a function parameter
 */
data class Parameter(
    val name: String,
    val type: String,
    val hasDefaultValue: Boolean,
    val isVarArg: Boolean
)

/**
 * Element types
 */
enum class ElementType {
    CLASS,
    FUNCTION,
    PROPERTY,
    CONSTRUCTOR,
    GETTER,
    SETTER
}

/**
 * Visibility levels
 */
enum class Visibility {
    PUBLIC,
    PRIVATE,
    PROTECTED,
    INTERNAL
}
