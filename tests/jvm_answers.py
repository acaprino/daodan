"""Small JVM model responses for tests of the consumers. Source tests replay recorded tool output."""
import json
from pathlib import PurePosixPath

from daodan.core.premap import gradle


def gradle_answer(name, projects):
    """Gradle's settings record for explicit pairs of project path and build file (None for a fileless root)."""
    def answer(commands):
        [command] = commands
        assert command["tool"] == "gradle"
        root = PurePosixPath("/work") / command["cwd"]
        record = {"kind": "build", "name": name, "root": str(root), "nested": False, "gradle": gradle.VERSION,
                  "projects": [{"path": path, "dir": str((root / (script or "build.gradle")).parent),
                                "buildFile": str(root / (script or "build.gradle")), "buildFileExists": bool(script)}
                               for path, script in projects.items()]}
        return [{"returncode": 0, "root": "/work", "stderr": "", "stdout": gradle.SEPARATOR + json.dumps(record)}]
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
