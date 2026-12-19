plugins { java }

// configures, then fails: the included build it configured is not answered by this run
tasks.named("help") { doFirst { error("help fails after configuration") } }
