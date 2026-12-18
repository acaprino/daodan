ThisBuild / scalaVersion := "3.3.4"

// `libcore` is a project of the build in lib/, which sbt loads beside this one
lazy val libcore = ProjectRef(file("lib"), "libcore")

lazy val root = (project in file("."))
  .dependsOn(libcore)
  .settings(name := "app")
