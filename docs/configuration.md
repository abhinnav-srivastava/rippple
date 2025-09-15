# Configuration Guide

This guide explains how to configure the Impact Analyzer for your Android Automotive HMI project.

## Project Configuration

The main configuration file is `config/project_config.json`. This file defines your project structure, applications, and analysis settings.

### Basic Structure

```json
{
  "project": {
    "name": "Your Project Name",
    "type": "android_automotive",
    "language": "kotlin",
    "root_path": "."
  },
  "apps": {
    // Application definitions
  },
  "shared_libraries": {
    // Shared library definitions
  },
  "analysis": {
    // Analysis settings
  },
  "reporting": {
    // Reporting settings
  }
}
```

## Application Configuration

Each HMI application should be defined in the `apps` section:

```json
{
  "navigation": {
    "name": "Navigation HMI",
    "path": "apps/navigation",
    "package_prefix": "com.automotive.navigation",
    "shared_components": ["BaseActivity", "NavigationManager"],
    "dependencies": ["shared", "common"],
    "critical_apis": ["NavigationService", "RouteProvider"]
  }
}
```

### Configuration Fields

- **name**: Human-readable name of the application
- **path**: Relative path to the application directory
- **package_prefix**: Kotlin package prefix for the application
- **shared_components**: List of shared components used by this app
- **dependencies**: Other apps or libraries this app depends on
- **critical_apis**: APIs that are critical for the app's functionality

## Shared Libraries

Define shared libraries that multiple apps use:

```json
{
  "shared_libraries": {
    "shared": {
      "name": "Shared Library",
      "path": "libs/shared",
      "package_prefix": "com.shared",
      "description": "Common utilities and base classes"
    }
  }
}
```

## Analysis Settings

Configure how the analysis is performed:

```json
{
  "analysis": {
    "risk_thresholds": {
      "critical": 4,
      "high": 3,
      "medium": 2,
      "low": 1
    },
    "exclude_patterns": [
      "**/test/**",
      "**/*Test.kt",
      "**/build/**"
    ],
    "include_patterns": [
      "**/*.kt",
      "**/*.java"
    ]
  }
}
```

### Risk Thresholds

Risk levels are calculated based on a scoring system:
- **Critical**: Score ≥ 4 (API changes, shared component changes)
- **High**: Score ≥ 3 (Function signature changes, cross-app dependencies)
- **Medium**: Score ≥ 2 (Class definition changes)
- **Low**: Score < 2 (Minor changes)

### File Patterns

- **exclude_patterns**: Files and directories to ignore during analysis
- **include_patterns**: Files to include in analysis (overrides exclude patterns)

## Reporting Settings

Configure report generation:

```json
{
  "reporting": {
    "formats": ["html", "json", "markdown"],
    "include_dependency_graph": true,
    "include_code_snippets": true,
    "max_report_size_mb": 10
  }
}
```

## Customizing for Your Project

### 1. Update Application Definitions

Replace the example applications with your actual HMI applications:

```json
{
  "apps": {
    "your_app_name": {
      "name": "Your App Display Name",
      "path": "path/to/your/app",
      "package_prefix": "com.yourcompany.yourapp",
      "shared_components": ["YourSharedComponent"],
      "dependencies": ["shared_lib_name"],
      "critical_apis": ["YourCriticalAPI"]
    }
  }
}
```

### 2. Configure Shared Components

Identify components that are shared across multiple apps and list them in the `shared_components` arrays. This helps the analyzer understand cross-app dependencies.

### 3. Set Critical APIs

List APIs that are critical for each application. Changes to these APIs will be flagged as high-risk.

### 4. Adjust Risk Thresholds

Modify the risk scoring thresholds based on your project's needs. Lower thresholds will flag more changes as high-risk.

### 5. Customize File Patterns

Add or modify file patterns to match your project structure:

```json
{
  "exclude_patterns": [
    "**/test/**",
    "**/tests/**",
    "**/*Test.kt",
    "**/*Tests.kt",
    "**/build/**",
    "**/.gradle/**",
    "**/your_custom_exclude/**"
  ]
}
```

## Environment Variables

You can override configuration using environment variables:

- `IMPACT_ANALYZER_CONFIG_PATH`: Path to custom configuration file
- `IMPACT_ANALYZER_PROJECT_ROOT`: Root directory of the project
- `IMPACT_ANALYZER_OUTPUT_DIR`: Directory for generated reports

## Validation

The configuration file is validated on startup. Common validation errors:

1. **Missing required fields**: Ensure all required fields are present
2. **Invalid paths**: Check that all paths exist relative to the project root
3. **Circular dependencies**: Avoid circular dependencies between apps
4. **Invalid patterns**: Ensure file patterns are valid glob patterns

## Example Configuration

See `config/project_config.json` for a complete example configuration for a 10-app Android Automotive HMI project.

## Troubleshooting

### Configuration Not Found
```
Error: Configuration file not found
```
**Solution**: Ensure `config/project_config.json` exists and is properly formatted JSON.

### Invalid Package Prefix
```
Warning: Package prefix not found in file
```
**Solution**: Verify that the `package_prefix` matches the actual package structure in your Kotlin files.

### Missing Dependencies
```
Warning: Dependency not found in configuration
```
**Solution**: Ensure all dependencies listed in app configurations are defined in the `apps` or `shared_libraries` sections.
