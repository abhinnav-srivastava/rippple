package com.automotive.impact.model

/**
 * Represents a dependency between two code elements
 */
data class Dependency(
    val fromElementId: String,
    val toElementId: String,
    val dependencyType: DependencyType,
    val usageContext: String,
    val confidence: Double,
    val lineNumber: Int? = null,
    val columnNumber: Int? = null,
    val isDirect: Boolean = true,
    val isTransitive: Boolean = false
) {
    
    /**
     * Check if this is a high-confidence dependency
     */
    fun isHighConfidence(): Boolean = confidence >= 0.8
    
    /**
     * Check if this is a medium-confidence dependency
     */
    fun isMediumConfidence(): Boolean = confidence >= 0.5 && confidence < 0.8
    
    /**
     * Check if this is a low-confidence dependency
     */
    fun isLowConfidence(): Boolean = confidence < 0.5
    
    /**
     * Get a human-readable description of the dependency type
     */
    fun getDescription(): String {
        return when (dependencyType) {
            DependencyType.METHOD_CALL -> "method call"
            DependencyType.PROPERTY_ACCESS -> "property access"
            DependencyType.INHERITANCE -> "inheritance"
            DependencyType.COMPOSITION -> "composition"
            DependencyType.TYPE_DEPENDENCY -> "type dependency"
            DependencyType.IMPORT_DEPENDENCY -> "import dependency"
            DependencyType.ANNOTATION_DEPENDENCY -> "annotation dependency"
            DependencyType.LAMBDA_CAPTURE -> "lambda capture"
            DependencyType.EXTENSION_FUNCTION -> "extension function"
            DependencyType.GENERIC_DEPENDENCY -> "generic dependency"
        }
    }
    
    /**
     * Get the risk level of this dependency
     */
    fun getRiskLevel(): RiskLevel {
        return when (dependencyType) {
            DependencyType.INHERITANCE -> RiskLevel.HIGH
            DependencyType.COMPOSITION -> RiskLevel.MEDIUM
            DependencyType.METHOD_CALL -> if (confidence >= 0.8) RiskLevel.MEDIUM else RiskLevel.LOW
            DependencyType.PROPERTY_ACCESS -> if (confidence >= 0.8) RiskLevel.LOW else RiskLevel.LOW
            DependencyType.TYPE_DEPENDENCY -> RiskLevel.LOW
            DependencyType.IMPORT_DEPENDENCY -> RiskLevel.LOW
            DependencyType.ANNOTATION_DEPENDENCY -> RiskLevel.LOW
            DependencyType.LAMBDA_CAPTURE -> RiskLevel.MEDIUM
            DependencyType.EXTENSION_FUNCTION -> RiskLevel.MEDIUM
            DependencyType.GENERIC_DEPENDENCY -> RiskLevel.LOW
        }
    }
}

/**
 * Types of dependencies between code elements
 */
enum class DependencyType {
    METHOD_CALL,           // Function calls another function
    PROPERTY_ACCESS,       // Accessing a property or field
    INHERITANCE,           // Class inheritance or interface implementation
    COMPOSITION,           // Class has a property of another class type
    TYPE_DEPENDENCY,       // Using a type in parameters, return types, etc.
    IMPORT_DEPENDENCY,     // Importing from another file/package
    ANNOTATION_DEPENDENCY, // Using annotations
    LAMBDA_CAPTURE,        // Lambda capturing variables from outer scope
    EXTENSION_FUNCTION,    // Extension functions
    GENERIC_DEPENDENCY     // Generic type parameters
}

/**
 * Risk levels for dependencies
 */
enum class RiskLevel {
    LOW,    // Low risk of breaking changes
    MEDIUM, // Medium risk, should be monitored
    HIGH    // High risk, likely to cause breaking changes
}

/**
 * Represents a chain of dependencies
 */
data class DependencyChain(
    val chain: List<String>, // List of element IDs in the chain
    val dependencies: List<Dependency>, // Dependencies between consecutive elements
    val totalConfidence: Double,
    val maxRiskLevel: RiskLevel,
    val chainType: ChainType
) {
    
    /**
     * Get the length of the dependency chain
     */
    fun getLength(): Int = chain.size
    
    /**
     * Check if this is a short chain (≤ 3 elements)
     */
    fun isShortChain(): Boolean = getLength() <= 3
    
    /**
     * Check if this is a medium chain (4-6 elements)
     */
    fun isMediumChain(): Boolean = getLength() in 4..6
    
    /**
     * Check if this is a long chain (> 6 elements)
     */
    fun isLongChain(): Boolean = getLength() > 6
    
    /**
     * Check if this chain has high confidence
     */
    fun hasHighConfidence(): Boolean = totalConfidence >= 0.8
    
    /**
     * Check if this chain has medium confidence
     */
    fun hasMediumConfidence(): Boolean = totalConfidence >= 0.5 && totalConfidence < 0.8
    
    /**
     * Check if this chain has low confidence
     */
    fun hasLowConfidence(): Boolean = totalConfidence < 0.5
    
    /**
     * Get a description of the chain
     */
    fun getDescription(): String {
        val lengthDesc = when {
            isShortChain() -> "short"
            isMediumChain() -> "medium"
            isLongChain() -> "long"
            else -> "unknown"
        }
        
        val confidenceDesc = when {
            hasHighConfidence() -> "high confidence"
            hasMediumConfidence() -> "medium confidence"
            hasLowConfidence() -> "low confidence"
            else -> "unknown confidence"
        }
        
        return "$lengthDesc chain with $confidenceDesc (risk: ${maxRiskLevel.name.lowercase()})"
    }
}

/**
 * Types of dependency chains
 */
enum class ChainType {
    DIRECT,     // Direct dependency chain
    TRANSITIVE, // Transitive dependency chain
    CIRCULAR,   // Circular dependency chain
    BRANCHED    // Branched dependency chain
}
