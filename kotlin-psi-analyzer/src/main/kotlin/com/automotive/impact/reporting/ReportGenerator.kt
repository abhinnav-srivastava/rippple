package com.automotive.impact.reporting

import com.automotive.impact.analysis.ProjectAnalysisResult
import com.automotive.impact.model.*
import kotlinx.html.*
import kotlinx.html.stream.createHTML
import kotlinx.serialization.json.Json
import kotlinx.serialization.json.buildJsonObject
import kotlinx.serialization.json.put
import java.io.File
import java.time.LocalDateTime
import java.time.format.DateTimeFormatter

/**
 * Generates comprehensive reports for PSI-based analysis
 */
class ReportGenerator {
    
    /**
     * Generate HTML report
     */
    fun generateHtmlReport(analysisResult: ProjectAnalysisResult, outputPath: String) {
        val html = createHTML().html {
            head {
                title("Kotlin PSI Impact Analysis Report")
                style {
                    +getCssStyles()
                }
                script(src = "https://cdn.jsdelivr.net/npm/chart.js") {}
                script(src = "https://cdn.jsdelivr.net/npm/vis-network@latest/dist/vis-network.min.js") {}
            }
            
            body {
                div("container") {
                    // Header
                    header("report-header") {
                        h1 { +"🔗 Kotlin PSI Impact Analysis Report" }
                        div("report-meta") {
                            span("timestamp") { +"Generated: ${LocalDateTime.now().format(DateTimeFormatter.ISO_LOCAL_DATE_TIME)}" }
                            span("elements-count") { +"Elements: ${analysisResult.totalElements}" }
                            span("dependencies-count") { +"Dependencies: ${analysisResult.totalDependencies}" }
                        }
                    }
                    
                    // Summary Cards
                    div("summary-section") {
                        h2 { +"📊 Analysis Summary" }
                        div("summary-cards") {
                            div("summary-card") {
                                h3 { +"Total Elements" }
                                div("number") { +"${analysisResult.totalElements}" }
                            }
                            div("summary-card") {
                                h3 { +"Total Dependencies" }
                                div("number") { +"${analysisResult.totalDependencies}" }
                            }
                            div("summary-card") {
                                h3 { +"Files Analyzed" }
                                div("number") { +"${analysisResult.files.size}" }
                            }
                            div("summary-card") {
                                h3 { +"Average Dependencies" }
                                div("number") { 
                                    +"${if (analysisResult.files.isNotEmpty()) 
                                        analysisResult.totalDependencies / analysisResult.files.size 
                                        else 0}" 
                                }
                            }
                        }
                    }
                    
                    // Files Analysis
                    div("files-section") {
                        h2 { +"📁 File Analysis" }
                        analysisResult.files.forEach { fileResult ->
                            div("file-item") {
                                div("file-header") {
                                    h3 { +File(fileResult.filePath).name }
                                    span("package-name") { +fileResult.packageName }
                                }
                                
                                div("file-stats") {
                                    div("stat-item") {
                                        span("stat-label") { +"Elements:" }
                                        span("stat-value") { +"${fileResult.elements.size}" }
                                    }
                                    div("stat-item") {
                                        span("stat-label") { +"Dependencies:" }
                                        span("stat-value") { +"${fileResult.dependencies.size}" }
                                    }
                                }
                                
                                if (fileResult.elements.isNotEmpty()) {
                                    div("elements-list") {
                                        h4 { +"Elements" }
                                        fileResult.elements.forEach { element ->
                                            div("element-item") {
                                                span("element-type") { +element.type.name.lowercase() }
                                                span("element-name") { +element.name }
                                                span("element-visibility") { +element.visibility.name.lowercase() }
                                            }
                                        }
                                    }
                                }
                                
                                if (fileResult.dependencies.isNotEmpty()) {
                                    div("dependencies-list") {
                                        h4 { +"Dependencies" }
                                        fileResult.dependencies.take(10).forEach { dependency ->
                                            div("dependency-item") {
                                                span("dependency-type") { +dependency.dependencyType.name }
                                                span("dependency-context") { +dependency.usageContext }
                                                span("dependency-confidence") { +"${(dependency.confidence * 100).toInt()}%" }
                                            }
                                        }
                                        if (fileResult.dependencies.size > 10) {
                                            p("more-deps") { +"... and ${fileResult.dependencies.size - 10} more dependencies" }
                                        }
                                    }
                                }
                            }
                        }
                    }
                    
                    // Dependency Graph
                    div("graph-section") {
                        h2 { +"📈 Dependency Graph" }
                        div("graph-container") {
                            id = "dependencyGraph"
                            style = "height: 500px; border: 1px solid #ddd;"
                        }
                    }
                    
                    // Statistics
                    div("stats-section") {
                        h2 { +"📊 Statistics" }
                        div("stats-charts") {
                            div("chart-container") {
                                canvas {
                                    id = "dependencyChart"
                                    width = "400"
                                    height = "200"
                                }
                            }
                        }
                    }
                }
                
                script {
                    +getJavaScriptCode(analysisResult)
                }
            }
        }
        
        File(outputPath).writeText(html)
    }
    
    /**
     * Generate JSON report
     */
    fun generateJsonReport(analysisResult: ProjectAnalysisResult, outputPath: String) {
        val json = buildJsonObject {
            put("metadata", buildJsonObject {
                put("timestamp", LocalDateTime.now().toString())
                put("generator", "Kotlin PSI Impact Analyzer")
                put("version", "1.0.0")
            })
            
            put("summary", buildJsonObject {
                put("totalElements", analysisResult.totalElements)
                put("totalDependencies", analysisResult.totalDependencies)
                put("filesAnalyzed", analysisResult.files.size)
            })
            
            put("files", Json.encodeToJsonElement(analysisResult.files))
            put("dependencyGraph", Json.encodeToJsonElement(analysisResult.dependencyGraph))
            put("reverseDependencies", Json.encodeToJsonElement(analysisResult.reverseDependencies))
        }
        
        File(outputPath).writeText(Json.encodeToString(ProjectAnalysisResult.serializer(), analysisResult))
    }
    
    /**
     * Generate text report
     */
    fun generateTextReport(analysisResult: ProjectAnalysisResult, outputPath: String) {
        val text = buildString {
            appendLine("=" * 60)
            appendLine("KOTLIN PSI IMPACT ANALYSIS REPORT")
            appendLine("=" * 60)
            appendLine("Generated: ${LocalDateTime.now()}")
            appendLine("")
            
            appendLine("SUMMARY:")
            appendLine("-" * 20)
            appendLine("Total Elements: ${analysisResult.totalElements}")
            appendLine("Total Dependencies: ${analysisResult.totalDependencies}")
            appendLine("Files Analyzed: ${analysisResult.files.size}")
            appendLine("")
            
            appendLine("FILE ANALYSIS:")
            appendLine("-" * 30)
            analysisResult.files.forEach { fileResult ->
                val fileName = File(fileResult.filePath).name
                appendLine("📁 $fileName")
                appendLine("   Package: ${fileResult.packageName}")
                appendLine("   Elements: ${fileResult.elements.size}")
                appendLine("   Dependencies: ${fileResult.dependencies.size}")
                
                if (fileResult.elements.isNotEmpty()) {
                    appendLine("   Elements:")
                    fileResult.elements.forEach { element ->
                        appendLine("     - ${element.type.name.lowercase()}: ${element.name} (${element.visibility.name.lowercase()})")
                    }
                }
                
                if (fileResult.dependencies.isNotEmpty()) {
                    appendLine("   Dependencies:")
                    fileResult.dependencies.take(5).forEach { dependency ->
                        appendLine("     - ${dependency.dependencyType.name}: ${dependency.usageContext}")
                    }
                    if (fileResult.dependencies.size > 5) {
                        appendLine("     ... and ${fileResult.dependencies.size - 5} more")
                    }
                }
                appendLine("")
            }
            
            appendLine("=" * 60)
        }
        
        File(outputPath).writeText(text)
    }
    
    private fun getCssStyles(): String {
        return """
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            background-color: #f5f5f5;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }

        .report-header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
            text-align: center;
        }

        .report-header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
        }

        .report-meta {
            display: flex;
            justify-content: center;
            gap: 20px;
            font-size: 0.9em;
            opacity: 0.9;
        }

        .summary-section, .files-section, .graph-section, .stats-section {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            margin-bottom: 30px;
        }

        .summary-cards {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }

        .summary-card {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
            border-left: 4px solid #007bff;
        }

        .summary-card h3 {
            color: #666;
            margin-bottom: 10px;
            font-size: 0.9em;
            text-transform: uppercase;
            letter-spacing: 1px;
        }

        .summary-card .number {
            font-size: 2em;
            font-weight: bold;
            color: #333;
        }

        .file-item {
            border: 1px solid #ddd;
            border-radius: 8px;
            margin-bottom: 20px;
            overflow: hidden;
        }

        .file-header {
            background: #f8f9fa;
            padding: 15px 20px;
            border-bottom: 1px solid #ddd;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .file-header h3 {
            color: #333;
            margin: 0;
        }

        .package-name {
            color: #666;
            font-size: 0.9em;
        }

        .file-stats {
            display: flex;
            gap: 20px;
            padding: 15px 20px;
            background: white;
        }

        .stat-item {
            display: flex;
            flex-direction: column;
            align-items: center;
        }

        .stat-label {
            font-size: 0.8em;
            color: #666;
            text-transform: uppercase;
        }

        .stat-value {
            font-size: 1.5em;
            font-weight: bold;
            color: #007bff;
        }

        .elements-list, .dependencies-list {
            padding: 15px 20px;
            background: #f8f9fa;
        }

        .elements-list h4, .dependencies-list h4 {
            margin-bottom: 10px;
            color: #333;
        }

        .element-item, .dependency-item {
            display: flex;
            gap: 10px;
            padding: 5px 0;
            border-bottom: 1px solid #eee;
        }

        .element-type, .dependency-type {
            background: #007bff;
            color: white;
            padding: 2px 8px;
            border-radius: 10px;
            font-size: 0.8em;
        }

        .element-name {
            font-weight: bold;
            color: #333;
        }

        .element-visibility {
            color: #666;
            font-size: 0.9em;
        }

        .dependency-context {
            font-family: monospace;
            font-size: 0.9em;
            color: #555;
        }

        .dependency-confidence {
            color: #28a745;
            font-weight: bold;
        }

        .more-deps {
            color: #666;
            font-style: italic;
            margin-top: 10px;
        }

        .graph-container {
            background: white;
            border-radius: 5px;
        }

        .chart-container {
            text-align: center;
        }

        h2 {
            color: #333;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid #007bff;
        }

        @media (max-width: 768px) {
            .container {
                padding: 10px;
            }
            
            .report-header h1 {
                font-size: 2em;
            }
            
            .report-meta {
                flex-direction: column;
                gap: 10px;
            }
            
            .summary-cards {
                grid-template-columns: repeat(2, 1fr);
            }
        }
        """
    }
    
    private fun getJavaScriptCode(analysisResult: ProjectAnalysisResult): String {
        return """
        // Dependency distribution chart
        const ctx = document.getElementById('dependencyChart').getContext('2d');
        const dependencyTypes = ${getDependencyTypeCounts(analysisResult)};
        
        new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: Object.keys(dependencyTypes),
                datasets: [{
                    data: Object.values(dependencyTypes),
                    backgroundColor: [
                        '#007bff',
                        '#28a745',
                        '#ffc107',
                        '#dc3545',
                        '#6f42c1',
                        '#fd7e14'
                    ]
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        position: 'bottom'
                    }
                }
            }
        });

        // Dependency graph
        const nodes = [];
        const edges = [];
        
        ${generateGraphData(analysisResult)}
        
        const container = document.getElementById('dependencyGraph');
        const data = { nodes: nodes, edges: edges };
        const options = {
            nodes: {
                shape: 'dot',
                size: 20,
                font: {
                    size: 14
                }
            },
            edges: {
                width: 2,
                color: { color: '#848484' }
            },
            physics: {
                enabled: true
            }
        };
        
        new vis.Network(container, data, options);
        """
    }
    
    private fun getDependencyTypeCounts(analysisResult: ProjectAnalysisResult): String {
        val counts = mutableMapOf<String, Int>()
        
        analysisResult.files.forEach { fileResult ->
            fileResult.dependencies.forEach { dependency ->
                counts[dependency.dependencyType.name] = counts.getOrDefault(dependency.dependencyType.name, 0) + 1
            }
        }
        
        return counts.entries.joinToString(", ") { "\"${it.key}\": ${it.value}" }.let { "{$it}" }
    }
    
    private fun generateGraphData(analysisResult: ProjectAnalysisResult): String {
        return """
        // Generate nodes and edges for the dependency graph
        const nodeIdMap = new Map();
        let nodeId = 1;
        
        // Add nodes for each element
        analysisResult.files.forEach(file => {
            file.elements.forEach(element => {
                if (!nodeIdMap.has(element.id)) {
                    nodes.push({
                        id: nodeId,
                        label: element.name,
                        group: element.type,
                        color: getColorForType(element.type)
                    });
                    nodeIdMap.set(element.id, nodeId++);
                }
            });
        });
        
        // Add edges for dependencies
        analysisResult.files.forEach(file => {
            file.dependencies.forEach(dependency => {
                const fromId = nodeIdMap.get(dependency.fromElementId);
                const toId = nodeIdMap.get(dependency.toElementId);
                if (fromId && toId) {
                    edges.push({
                        from: fromId,
                        to: toId,
                        label: dependency.dependencyType,
                        color: { color: '#848484' }
                    });
                }
            });
        });
        
        function getColorForType(type) {
            switch (type) {
                case 'CLASS': return '#007bff';
                case 'FUNCTION': return '#28a745';
                case 'PROPERTY': return '#ffc107';
                default: return '#6c757d';
            }
        }
        """
    }
}
