"""Small JVM model responses for tests of the consumers. Source tests replay recorded tool output."""
import json
from pathlib import PurePosixPath

from daodan.core.premap import gradle


def gradle_answer(name, projects, configured=False):
    """Gradle's settings record for explicit pairs of project path and build file (None for a fileless root); with
    `configured`, the record of each project with a build file too, as once Gradle configured the build."""
    def answer(commands):
        [command] = commands
        assert command["tool"] == "gradle"
        root = PurePosixPath("/work") / command["cwd"]
        record = {"kind": "build", "name": name, "root": str(root), "nested": False, "gradle": gradle.VERSION,
                  "projects": [{"path": path, "dir": str((root / (script or "build.gradle")).parent),
                                "buildFile": str(root / (script or "build.gradle")), "buildFileExists": bool(script)}
                               for path, script in projects.items()]}
        evaluated = [{"kind": "project", "build": None, "path": path, "buildFile": str(root / script), "uses": [],
                      "platforms": [], "facts": {}, "applies": [], "repositories": []}
                     for path, script in projects.items() if script and configured]
        stdout = "".join(gradle.SEPARATOR + json.dumps(item) + "\n" for item in (record, *evaluated))
        return [{"returncode": 0, "root": "/work", "stderr": "", "stdout": stdout}]
    return answer


def maven_answer(projects, gradle_runner=None):
    """Maven effective POMs by directory, with optional Gradle output for a mixed repository."""
    def answer(commands):
        [command] = commands
        if command["tool"] == "gradle":
            return gradle_runner(commands)
        assert command["tool"] == "maven"
        poms = "".join(f'<project xmlns="http://maven.apache.org/POM/4.0.0"><groupId>com.acme</groupId>'
                       f'<artifactId>{artifact}</artifactId><description>Module {artifact}</description>'
                       f'<build><directory>{PurePosixPath("/work") / folder / "target"}</directory></build></project>'
                       for folder, artifact in projects.items())
        return [{"returncode": 0, "root": "/work", "stderr": "", "stdout": f"<projects>{poms}</projects>"}]
    return answer
