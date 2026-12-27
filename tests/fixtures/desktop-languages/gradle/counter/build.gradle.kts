plugins { application; id("org.openjfx.javafxplugin") }
repositories { mavenCentral() }
application { mainClass.set("Counter") }
javafx { version = "21.0.5"; modules("javafx.controls") }
