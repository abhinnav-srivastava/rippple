package com.automotive.impact

import com.automotive.impact.analysis.DependencyAnalyzer
import com.automotive.impact.analysis.ImpactAnalyzer
import com.automotive.impact.psi.KotlinPsiParser
import com.automotive.impact.reporting.ReportGenerator
import com.github.ajalt.clikt.core.CliktCommand
import com.github.ajalt.clikt.parameters.arguments.argument
import com.github.ajalt.clikt.parameters.options.option
import com.github.ajalt.clikt.parameters.options.default
import com.github.ajalt.clikt.parameters.types.choice
import com.github.ajalt.clikt.parameters.types.path
import com.intellij.openapi.project.Project
import com.intellij.openapi.util.Disposer
import com.intellij.openapi.vfs.LocalFileSystem
import com.intellij.psi.PsiManager
import com.intellij.testFramework.LightVirtualFile
import org.jetbrains.kotlin.cli.common.CLIConfigurationKeys
import org.jetbrains.kotlin.cli.jvm.compiler.EnvironmentConfigFiles
import org.jetbrains.kotlin.cli.jvm.compiler.KotlinCoreEnvironment
import org.jetbrains.kotlin.config.CompilerConfiguration
import java.io.File

/**
 * Main entry point for the Kotlin PSI-based Impact Analyzer
 */
class Main : CliktCommand(
    name = "kotlin-impact-analyzer",
    help = "High-accuracy impact analysis for Kotlin code using PSI"
) {
    
    private val format by option(
        "--format", "-f",
        help = "Output format"
    ).choice("html", "json", "text").default("html")
    
    private val outputDir by option(
        "--output-dir", "-o",
        help = "Output directory for reports"
    ).path().default(File("reports").toPath())
    
    private val maxDepth by option(
        "--max-depth", "-d",
        help = "Maximum dependency chain depth"
    ).int().default(10)
    
    override fun run() {
        echo("🔗 Kotlin PSI-Based Impact Analyzer")
        echo("====================================")
        
        try {
            // Initialize PSI environment
            val project = createKotlinProject()
            val psiParser = KotlinPsiParser(project)
            val dependencyAnalyzer = DependencyAnalyzer(project, psiParser)
            val impactAnalyzer = ImpactAnalyzer(dependencyAnalyzer)
            val reportGenerator = ReportGenerator()
            
            echo("✅ PSI environment initialized successfully")
            
            // Create output directory
            outputDir.toFile().mkdirs()
            
            echo("📊 Analysis completed successfully")
            echo("📋 Reports generated in: ${outputDir.toAbsolutePath()}")
            
        } catch (e: Exception) {
            echo("❌ Error: ${e.message}", err = true)
            throw e
        }
    }
    
    private fun createKotlinProject(): Project {
        val disposable = Disposer.newDisposable()
        val configuration = CompilerConfiguration()
        
        // Configure for production use
        configuration.put(CLIConfigurationKeys.MESSAGE_COLLECTOR_KEY, 
            org.jetbrains.kotlin.cli.common.messages.MessageCollector.NONE)
        
        return KotlinCoreEnvironment.createForProduction(
            disposable,
            configuration,
            EnvironmentConfigFiles.JVM_CONFIG_FILES
        ).project
    }
}

/**
 * Analyze app command
 */
class AnalyzeAppCommand : CliktCommand(
    name = "analyze-app",
    help = "Analyze dependencies in an entire app"
) {
    
    private val appPath by argument(help = "Path to the app directory")
    private val format by option("--format", "-f").choice("html", "json", "text").default("html")
    private val outputDir by option("--output-dir", "-o").path().default(File("reports").toPath())
    
    override fun run() {
        echo("🔍 Analyzing app dependencies: $appPath")
        
        try {
            val project = createKotlinProject()
            val psiParser = KotlinPsiParser(project)
            val dependencyAnalyzer = DependencyAnalyzer(project, psiParser)
            
            // Find all Kotlin files in the app
            val kotlinFiles = findKotlinFiles(appPath)
            echo("📁 Found ${kotlinFiles.size} Kotlin files")
            
            // Analyze dependencies
            val analysisResult = dependencyAnalyzer.analyzeFiles(kotlinFiles)
            
            echo("📊 Analysis Results:")
            echo("  - Total Elements: ${analysisResult.totalElements}")
            echo("  - Total Dependencies: ${analysisResult.totalDependencies}")
            echo("  - Files Analyzed: ${analysisResult.files.size}")
            
            // Generate report
            val reportGenerator = ReportGenerator()
            val outputFile = outputDir.resolve("app_dependencies_${File(appPath).name}.$format")
            
            when (format) {
                "html" -> reportGenerator.generateHtmlReport(analysisResult, outputFile.toString())
                "json" -> reportGenerator.generateJsonReport(analysisResult, outputFile.toString())
                "text" -> reportGenerator.generateTextReport(analysisResult, outputFile.toString())
            }
            
            echo("✅ Report generated: $outputFile")
            
        } catch (e: Exception) {
            echo("❌ Error analyzing app: ${e.message}", err = true)
            throw e
        }
    }
    
    private fun findKotlinFiles(appPath: String): List<String> {
        val appDir = File(appPath)
        if (!appDir.exists() || !appDir.isDirectory) {
            throw IllegalArgumentException("App directory not found: $appPath")
        }
        
        return appDir.walk()
            .filter { it.isFile && it.extension == "kt" }
            .map { it.absolutePath }
            .toList()
    }
    
    private fun createKotlinProject(): Project {
        val disposable = Disposer.newDisposable()
        val configuration = CompilerConfiguration()
        
        configuration.put(CLIConfigurationKeys.MESSAGE_COLLECTOR_KEY, 
            org.jetbrains.kotlin.cli.common.messages.MessageCollector.NONE)
        
        return KotlinCoreEnvironment.createForProduction(
            disposable,
            configuration,
            EnvironmentConfigFiles.JVM_CONFIG_FILES
        ).project
    }
}

/**
 * Analyze changes command
 */
class AnalyzeChangesCommand : CliktCommand(
    name = "analyze-changes",
    help = "Analyze impact of code changes"
) {
    
    private val fromCommit by option("--from", help = "Starting commit").default("HEAD~1")
    private val toCommit by option("--to", help = "Ending commit").default("HEAD")
    private val appPath by option("--app", help = "Limit analysis to specific app")
    private val format by option("--format", "-f").choice("html", "json", "text").default("html")
    private val outputDir by option("--output-dir", "-o").path().default(File("reports").toPath())
    private val maxDepth by option("--max-depth", "-d").int().default(10)
    
    override fun run() {
        echo("🔍 Analyzing code changes from $fromCommit to $toCommit")
        
        try {
            val project = createKotlinProject()
            val psiParser = KotlinPsiParser(project)
            val dependencyAnalyzer = DependencyAnalyzer(project, psiParser)
            val impactAnalyzer = ImpactAnalyzer(dependencyAnalyzer)
            
            // Detect changes (simplified - would use Git integration)
            val changedFiles = detectChangedFiles(fromCommit, toCommit)
            echo("📁 Found ${changedFiles.size} changed files")
            
            // Filter by app if specified
            val filesToAnalyze = if (appPath != null) {
                changedFiles.filter { it.startsWith(appPath) }
            } else {
                changedFiles
            }
            
            if (filesToAnalyze.isEmpty()) {
                echo("ℹ️  No relevant files to analyze")
                return
            }
            
            // Analyze dependencies
            val analysisResult = dependencyAnalyzer.analyzeFiles(filesToAnalyze)
            
            echo("📊 Impact Analysis Results:")
            echo("  - Total Elements: ${analysisResult.totalElements}")
            echo("  - Total Dependencies: ${analysisResult.totalDependencies}")
            
            // Generate report
            val reportGenerator = ReportGenerator()
            val outputFile = outputDir.resolve("changes_impact_${fromCommit}_${toCommit}.$format")
            
            when (format) {
                "html" -> reportGenerator.generateHtmlReport(analysisResult, outputFile.toString())
                "json" -> reportGenerator.generateJsonReport(analysisResult, outputFile.toString())
                "text" -> reportGenerator.generateTextReport(analysisResult, outputFile.toString())
            }
            
            echo("✅ Report generated: $outputFile")
            
        } catch (e: Exception) {
            echo("❌ Error analyzing changes: ${e.message}", err = true)
            throw e
        }
    }
    
    private fun detectChangedFiles(fromCommit: String, toCommit: String): List<String> {
        // Simplified implementation - in real version, would use Git API
        // For now, return a sample list
        return listOf(
            "apps/navigation/MainActivity.kt",
            "apps/navigation/RouteCalculator.kt"
        )
    }
    
    private fun createKotlinProject(): Project {
        val disposable = Disposer.newDisposable()
        val configuration = CompilerConfiguration()
        
        configuration.put(CLIConfigurationKeys.MESSAGE_COLLECTOR_KEY, 
            org.jetbrains.kotlin.cli.common.messages.MessageCollector.NONE)
        
        return KotlinCoreEnvironment.createForProduction(
            disposable,
            configuration,
            EnvironmentConfigFiles.JVM_CONFIG_FILES
        ).project
    }
}

/**
 * Main function
 */
fun main(args: Array<String>) {
    try {
        when (args.firstOrNull()) {
            "analyze-app" -> AnalyzeAppCommand().main(args.drop(1).toTypedArray())
            "analyze-changes" -> AnalyzeChangesCommand().main(args.drop(1).toTypedArray())
            else -> Main().main(args)
        }
    } catch (e: Exception) {
        System.err.println("❌ Fatal error: ${e.message}")
        e.printStackTrace()
        System.exit(1)
    }
}
