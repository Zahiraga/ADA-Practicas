plugins {
    kotlin("jvm") version "2.3.21"
    application // Habilita la ejecución directa
}

group = "org.example"
version = "1.0-SNAPSHOT"

repositories {
    mavenCentral()
}

dependencies {
    testImplementation(kotlin("test"))
}

kotlin {
    jvmToolchain(25)
}

tasks.test {
    useJUnitPlatform()
}

// Define la clase principal para que Gradle sepa qué ejecutar
application {
    mainClass.set("MainKt")
}