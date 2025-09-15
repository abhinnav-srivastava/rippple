package com.automotive.impact.analysis

import com.automotive.impact.model.*
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.atomic.AtomicInteger

/**
 * Analyzes the impact of code changes using dependency analysis
 */
class ImpactAnalyzer(
    private val dependencyAnalyzer: DependencyAnalyzer
) {
    
    private val impactCache = ConcurrentHashMap<String, ImpactAnalysisResult>()
    
    /**
     * Analyze the impact of changing a specific element
     */
    fun analyzeImpact(changedElementId: String, maxDepth: Int = 10): ImpactAnalysisResult {
        // Check cache first
        val cacheKey = "$changedElementId:$maxDepth"
        impactCache[cacheKey]?.let { return it }
        
        val changedElement = dependencyAnalyzer.getAllElements()[changedElementId]
            ?: return ImpactAnalysisResult.empty()
        
        val affectedElements = mutableSetOf<String>()
        val dependencyChains = mutableListOf<DependencyChain>()
        val criticalPaths = mutableListOf<List<String>>()
        
        // Find all elements that depend on the changed element
        val directDependents = dependencyAnalyzer.getDependents(changedElementId)
        
        // Build dependency chains recursively
        directDependents.forEach { dependentId ->
            val chain = buildDependencyChain(changedElementId, dependentId, maxDepth)
            if (chain.isNotEmpty()) {
                dependencyChains.add(chain)
                affectedElements.addAll(chain.chain)
            }
        }
        
        // Find critical paths (high-impact chains)
        criticalPaths.addAll(findCriticalPaths(dependencyChains))
        
        // Calculate impact metrics
        val impactMetrics = calculateImpactMetrics(
            changedElement,
            affectedElements,
            dependencyChains,
            criticalPaths
        )
        
        val result = ImpactAnalysisResult(
            changedElement = changedElement,
            affectedElements = affectedElements.toList(),
            dependencyChains = dependencyChains,
            criticalPaths = criticalPaths,
            impactMetrics = impactMetrics
        )
        
        // Cache the result
        impactCache[cacheKey] = result
        
        return result
    }
    
    /**
     * Analyze the impact of multiple changes
     */
    fun analyzeMultipleImpacts(changedElementIds: List<String>, maxDepth: Int = 10): List<ImpactAnalysisResult> {
        return changedElementIds.map { analyzeImpact(it, maxDepth) }
    }
    
    /**
     * Build a dependency chain from a changed element to a dependent element
     */
    private fun buildDependencyChain(
        fromElementId: String,
        toElementId: String,
        maxDepth: Int,
        visited: MutableSet<String> = mutableSetOf()
    ): DependencyChain {
        if (maxDepth <= 0 || toElementId in visited) {
            return DependencyChain.empty()
        }
        
        visited.add(toElementId)
        
        val dependencies = dependencyAnalyzer.getDependencies(toElementId)
        if (dependencies.isEmpty()) {
            // End of chain
            return DependencyChain(
                chain = listOf(fromElementId, toElementId),
                dependencies = emptyList(),
                totalConfidence = 1.0,
                maxRiskLevel = RiskLevel.LOW,
                chainType = ChainType.DIRECT
            )
        }
        
        // Find the best dependency chain (highest confidence)
        var bestChain = DependencyChain.empty()
        var bestConfidence = 0.0
        
        dependencies.forEach { dependency ->
            val subChain = buildDependencyChain(
                fromElementId,
                dependency.toElementId,
                maxDepth - 1,
                visited.toMutableSet()
            )
            
            if (subChain.totalConfidence > bestConfidence) {
                bestChain = subChain
                bestConfidence = subChain.totalConfidence
            }
        }
        
        // Extend the best chain with current dependency
        val extendedChain = listOf(toElementId) + bestChain.chain
        val extendedDependencies = listOf(
            dependencies.find { it.toElementId == bestChain.chain.firstOrNull() }
        ).filterNotNull() + bestChain.dependencies
        
        return DependencyChain(
            chain = extendedChain,
            dependencies = extendedDependencies,
            totalConfidence = calculateChainConfidence(extendedDependencies),
            maxRiskLevel = calculateMaxRiskLevel(extendedDependencies),
            chainType = determineChainType(extendedChain)
        )
    }
    
    /**
     * Find critical paths (high-impact dependency chains)
     */
    private fun findCriticalPaths(dependencyChains: List<DependencyChain>): List<List<String>> {
        return dependencyChains
            .filter { it.maxRiskLevel == RiskLevel.HIGH || it.totalConfidence >= 0.8 }
            .sortedByDescending { it.totalConfidence }
            .take(5) // Top 5 critical paths
            .map { it.chain }
    }
    
    /**
     * Calculate impact metrics
     */
    private fun calculateImpactMetrics(
        changedElement: CodeElement,
        affectedElements: Set<String>,
        dependencyChains: List<DependencyChain>,
        criticalPaths: List<List<String>>
    ): ImpactMetrics {
        val totalAffectedElements = affectedElements.size
        val maxChainDepth = dependencyChains.maxOfOrNull { it.getLength() } ?: 0
        val criticalPathsCount = criticalPaths.size
        val highRiskChains = dependencyChains.count { it.maxRiskLevel == RiskLevel.HIGH }
        val mediumRiskChains = dependencyChains.count { it.maxRiskLevel == RiskLevel.MEDIUM }
        val lowRiskChains = dependencyChains.count { it.maxRiskLevel == RiskLevel.LOW }
        
        // Calculate overall risk level
        val overallRiskLevel = when {
            highRiskChains > 0 -> RiskLevel.HIGH
            mediumRiskChains > 0 -> RiskLevel.MEDIUM
            else -> RiskLevel.LOW
        }
        
        // Calculate confidence score
        val confidenceScore = if (dependencyChains.isNotEmpty()) {
            dependencyChains.map { it.totalConfidence }.average()
        } else {
            0.0
        }
        
        // Calculate impact score (0.0 to 1.0)
        val impactScore = calculateImpactScore(
            changedElement,
            totalAffectedElements,
            maxChainDepth,
            criticalPathsCount,
            overallRiskLevel
        )
        
        return ImpactMetrics(
            totalAffectedElements = totalAffectedElements,
            maxChainDepth = maxChainDepth,
            criticalPathsCount = criticalPathsCount,
            highRiskChains = highRiskChains,
            mediumRiskChains = mediumRiskChains,
            lowRiskChains = lowRiskChains,
            overallRiskLevel = overallRiskLevel,
            confidenceScore = confidenceScore,
            impactScore = impactScore
        )
    }
    
    /**
     * Calculate impact score based on various factors
     */
    private fun calculateImpactScore(
        changedElement: CodeElement,
        totalAffectedElements: Int,
        maxChainDepth: Int,
        criticalPathsCount: Int,
        overallRiskLevel: RiskLevel
    ): Double {
        var score = 0.0
        
        // Base score from number of affected elements
        score += minOf(totalAffectedElements * 0.1, 0.4)
        
        // Score from chain depth
        score += minOf(maxChainDepth * 0.05, 0.2)
        
        // Score from critical paths
        score += minOf(criticalPathsCount * 0.1, 0.2)
        
        // Score from element visibility
        when (changedElement.visibility) {
            Visibility.PUBLIC -> score += 0.2
            Visibility.PROTECTED -> score += 0.15
            Visibility.INTERNAL -> score += 0.1
            Visibility.PRIVATE -> score += 0.05
        }
        
        // Score from risk level
        when (overallRiskLevel) {
            RiskLevel.HIGH -> score += 0.2
            RiskLevel.MEDIUM -> score += 0.1
            RiskLevel.LOW -> score += 0.0
        }
        
        return minOf(score, 1.0)
    }
    
    /**
     * Calculate chain confidence
     */
    private fun calculateChainConfidence(dependencies: List<Dependency>): Double {
        if (dependencies.isEmpty()) return 1.0
        return dependencies.map { it.confidence }.average()
    }
    
    /**
     * Calculate maximum risk level in a chain
     */
    private fun calculateMaxRiskLevel(dependencies: List<Dependency>): RiskLevel {
        if (dependencies.isEmpty()) return RiskLevel.LOW
        
        val riskLevels = dependencies.map { it.getRiskLevel() }
        return when {
            riskLevels.contains(RiskLevel.HIGH) -> RiskLevel.HIGH
            riskLevels.contains(RiskLevel.MEDIUM) -> RiskLevel.MEDIUM
            else -> RiskLevel.LOW
        }
    }
    
    /**
     * Determine chain type
     */
    private fun determineChainType(chain: List<String>): ChainType {
        if (chain.size <= 2) return ChainType.DIRECT
        if (chain.first() == chain.last()) return ChainType.CIRCULAR
        if (chain.size > 6) return ChainType.BRANCHED
        return ChainType.TRANSITIVE
    }
    
    /**
     * Clear impact cache
     */
    fun clearCache() {
        impactCache.clear()
    }
}

/**
 * Result of impact analysis
 */
data class ImpactAnalysisResult(
    val changedElement: CodeElement,
    val affectedElements: List<String>,
    val dependencyChains: List<DependencyChain>,
    val criticalPaths: List<List<String>>,
    val impactMetrics: ImpactMetrics
) {
    companion object {
        fun empty() = ImpactAnalysisResult(
            changedElement = CodeElement(
                id = "",
                name = "",
                type = ElementType.FUNCTION,
                filePath = "",
                lineNumber = 0,
                visibility = Visibility.PRIVATE,
                isAbstract = false,
                isOpen = false,
                isFinal = false,
                containingClass = null,
                packageName = "",
                signature = "",
                parameters = emptyList(),
                returnType = null,
                annotations = emptyList()
            ),
            affectedElements = emptyList(),
            dependencyChains = emptyList(),
            criticalPaths = emptyList(),
            impactMetrics = ImpactMetrics.empty()
        )
    }
}

/**
 * Impact metrics
 */
data class ImpactMetrics(
    val totalAffectedElements: Int,
    val maxChainDepth: Int,
    val criticalPathsCount: Int,
    val highRiskChains: Int,
    val mediumRiskChains: Int,
    val lowRiskChains: Int,
    val overallRiskLevel: RiskLevel,
    val confidenceScore: Double,
    val impactScore: Double
) {
    companion object {
        fun empty() = ImpactMetrics(
            totalAffectedElements = 0,
            maxChainDepth = 0,
            criticalPathsCount = 0,
            highRiskChains = 0,
            mediumRiskChains = 0,
            lowRiskChains = 0,
            overallRiskLevel = RiskLevel.LOW,
            confidenceScore = 0.0,
            impactScore = 0.0
        )
    }
}
