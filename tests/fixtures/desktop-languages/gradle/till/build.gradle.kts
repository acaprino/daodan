plugins { kotlin("jvm"); id("org.jetbrains.kotlin.plugin.compose"); id("org.jetbrains.compose") }
repositories { mavenCentral(); google() }
dependencies { implementation(compose.desktop.currentOs) }
compose.desktop { application { mainClass = "MainKt" } }
