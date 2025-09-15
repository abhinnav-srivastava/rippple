plugins {
    kotlin("jvm") version "1.9.20"
    application
    id("org.jetbrains.kotlin.plugin.serialization") version "1.9.20"
}

group = "com.automotive"
version = "1.0.0"

repositories {
    mavenCentral()
    maven("https://maven.pkg.jetbrains.space/public/p/kotlinx-html/maven")
}

dependencies {
    // Kotlin PSI and Compiler API
    implementation("org.jetbrains.kotlin:kotlin-compiler-embeddable:1.9.20")
    implementation("org.jetbrains.kotlin:kotlin-stdlib:1.9.20")
    implementation("org.jetbrains.kotlin:kotlin-reflect:1.9.20")
    
    // IntelliJ Platform Core (for PSI)
    implementation("com.jetbrains.intellij.idea:ideaIC:2023.2.5") {
        exclude(group = "org.jetbrains.kotlin")
    }
    
    // Kotlin Analysis API
    implementation("org.jetbrains.kotlin:analysis-api-standalone:1.9.20")
    
    // CLI and Utilities
    implementation("com.github.ajalt.clikt:clikt:4.2.1")
    implementation("org.jetbrains.kotlinx:kotlinx-serialization-json:1.6.0")
    implementation("org.jetbrains.kotlinx:kotlinx-html-jvm:0.9.1")
    
    // Git integration
    implementation("org.eclipse.jgit:org.eclipse.jgit:6.7.0.202309050840-r")
    
    // Logging
    implementation("ch.qos.logback:logback-classic:1.4.14")
    implementation("org.slf4j:slf4j-api:2.0.9")
    
    // Testing
    testImplementation("org.jetbrains.kotlin:kotlin-test:1.9.20")
    testImplementation("org.junit.jupiter:junit-jupiter:5.10.1")
    testImplementation("org.mockito:mockito-core:5.6.0")
    testImplementation("org.mockito.kotlin:mockito-kotlin:5.2.1")
}

application {
    mainClass.set("com.automotive.impact.MainKt")
}

tasks.test {
    useJUnitPlatform()
}

tasks.compileKotlin {
    kotlinOptions {
        jvmTarget = "11"
        freeCompilerArgs = listOf("-Xjsr305=strict")
    }
}

tasks.compileTestKotlin {
    kotlinOptions {
        jvmTarget = "11"
    }
}

// JVM options for PSI analysis
tasks.run {
    jvmArgs = listOf(
        "-Xmx2G",
        "-XX:+UseG1GC",
        "-Didea.is.internal=true"
    )
}

// Create a fat JAR for easy distribution
tasks.jar {
    manifest {
        attributes(
            "Main-Class" to "com.automotive.impact.MainKt",
            "Implementation-Version" to project.version
        )
    }
    
    from(configurations.runtimeClasspath.get().map { if (it.isDirectory) it else zipTree(it) })
    duplicatesStrategy = DuplicatesStrategy.EXCLUDE
}
