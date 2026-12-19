ThisBuild / scalaVersion := "3.3.4"

// `libcore` is a project of the build in `lib dir/`, which sbt loads beside this one
lazy val libcore = ProjectRef(file("lib dir"), "libcore")

lazy val root = (project in file("."))
  .dependsOn(libcore)
  .settings(name := "app")
