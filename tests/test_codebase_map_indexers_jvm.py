"""scip-java for Java and Kotlin through the container operation, against the fake Docker-compatible command line
of `test_codebase_map_container.py`.

The fake never runs a command. For the two bash phases it plays what a test scripted (files written into the
container, a log, an exit code), so each test checks what `indexers.java.index` and `indexers.kotlin.index` send,
keep and return: the build only in the container, the networks of the two phases, the project unchanged, the
outputs and the contract, a gap as `unavailable`, a build failure as `failed`, and the committed fixture indexes
read back through the contract into the graphs their `expected.json` describes. Downloads are served from memory:
scip-java's classpath and the default build tools are replaced by small files with their own checksums.

The smoke test at the end runs the Java fixture in a real container and only with DAODAN_JVM_SMOKE=1:

    DAODAN_JVM_SMOKE=1 python -B -m pytest -q -p no:cacheprovider tests/test_codebase_map_indexers_jvm.py -k Smoke
"""
from __future__ import annotations

import hashlib
import io
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
SCRIPTS = HERE.parent / "daodan/core"
for path in (str(HERE),):
    if path not in sys.path:
        sys.path.insert(0, path)

from daodan.core import code_graph  # noqa: E402
from daodan.core import container  # noqa: E402
from daodan.core import egress  # noqa: E402
from daodan.core import engine_pass  # noqa: E402
from daodan.core import preparation  # noqa: E402
from daodan.core import resolve_edges  # noqa: E402
from daodan.core import engine_tools  # noqa: E402
import test_codebase_map_code_graph as graph_tests  # noqa: E402
from daodan.core.indexers import java, jvm, kotlin  # noqa: E402
from test_codebase_map_container import FAKE_CLI, PROXY, tree_digest  # noqa: E402

FIXTURES = HERE / "fixtures/code-graph"
OWN = {"index.scip", "expected.json"}  # the fixture's own files, never part of the project given to the indexer

# Before the shared fake: `start -a` of a bash phase plays `play/<phase>/` (files under `fs/` copied into the
# container, `log` printed, `code` the exit code) and keeps the script it was given in `scripts/<phase>.sh`.
PLAY = r'''
import json as _json, shutil as _shutil, sys as _sys
from pathlib import Path as _Path
_state, _args = _Path(_sys.argv[1]), _sys.argv[2:]
if _args[:2] == ["start", "-a"]:
    _box = _state / "containers" / _args[-1]
    _command = _json.loads((_box / "command.json").read_text())
    if _command[3:4] == ["daodan-workers"]:
        _command = _command[4:]
    if _command[4:5] and _command[4].startswith("/daodan/state/commands/"):  # a long script is a file of the copy
        _command[2] = (_box / "fs" / _command[4].lstrip("/")).read_text(encoding="utf-8")
    if _command[:2] == ["bash", "-c"]:
        with (_state / "calls.jsonl").open("a", encoding="utf-8") as _log:
            _log.write(_json.dumps(_args) + "\n")
        _phase = _command[2].split("\n", 1)[0].split()[-1]
        (_state / "scripts").mkdir(exist_ok=True)
        (_state / "scripts" / (_phase + ".sh")).write_text(_command[2], encoding="utf-8")
        _play = _state / "play" / _phase
        if (_play / "fs").is_dir():
            _shutil.copytree(_play / "fs", _box / "fs", dirs_exist_ok=True)
        if (_play / "log").is_file():
            _sys.stdout.write((_play / "log").read_text(encoding="utf-8"))
        _sys.exit(int((_play / "code").read_text()) if (_play / "code").is_file() else 0)
'''

JAVAP = """Classfile /work/target/classes/fx/Shapes.class
  this_class: #8                          // fx/Shapes
{
  public fx.Shapes();
    descriptor: ()V
    flags: (0x0001) ACC_PUBLIC
}
"""


def log(*steps: tuple[str, int, str], peak: int | None = 2**30) -> str:
    """A phase log as the scripts print it: each step's markers around its output, then the memory peak."""
    lines, clock = [], 100.0
    for name, code, output in steps:
        lines += [f"DAODAN_STEP begin {name} {clock:.3f}", output, f"DAODAN_STEP end {name} {code} {clock + 2.5:.3f}"]
        clock += 3
    lines.append(f"DAODAN_PEAK {peak if peak is not None else '-'}")
    return "\n".join(lines) + "\n"


def cut_log(*steps: tuple[str, int, str], begun: str = "") -> str:
    """A phase log that stops at the time limit: the steps that ended, then the one `begun`, and no memory peak."""
    return log(*steps).rpartition("DAODAN_PEAK")[0] + (
        f"DAODAN_STEP begin {begun} 900.000\nhalf of its output\n" if begun else "")


class Recorder(subprocess.Popen):
    """Every host process, by its argv."""
    calls: list[list[str]] = []

    def __init__(self, args, *rest, **options):
        Recorder.calls.append([str(item) for item in ([args] if isinstance(args, (str, Path)) else args)])
        super().__init__(args, *rest, **options)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


JAR, MAVEN_ZIP, GRADLE_ZIP = b"the scip-java jar", b"the maven distribution", b"the gradle distribution"
JDK_TAR = b"the temurin jdk"
JDK_URL = "https://github.com/adoptium/temurin17-binaries/releases/download/jdk-0.test/OpenJDK17U-jdk_x64_0.test.tar.gz"
MAVEN_URL = f"{jvm.MAVEN_SITE}0.test/apache-maven-0.test-bin.zip"
GRADLE_URL = f"{jvm.GRADLE_SITE}gradle-0.test-bin.zip"


BUILD_FILES = ("pom.xml", "build.gradle", "build.gradle.kts", "settings.gradle", "settings.gradle.kts")


def pre_map(project: Path, folder: Path) -> dict:
    """The project's pre-map, as an analysis derives it first: a snapshot outside the project, then the record."""
    from daodan.core import premap
    from daodan.core import snapshot
    manifest = folder / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    return premap.write(manifest)


class FakeEngineTest(unittest.TestCase):
    language = "java"
    CUT = {"state": "timeout", "exit_code": None}  # how the container says an execution its time limit ended

    def setUp(self):
        self.scratch = Path(tempfile.mkdtemp(prefix="daodan-jvm-test-"))
        self.addCleanup(shutil.rmtree, self.scratch, ignore_errors=True)
        self.state = self.scratch / "state"
        for name in ("containers", "images", "play"):
            (self.state / name).mkdir(parents=True)
        fake = self.scratch / "fake_docker.py"
        fake.write_text(PLAY + FAKE_CLI, encoding="utf-8")
        self.engine = container.Engine("fake", (sys.executable, str(fake), str(self.state)))
        self.fixture = FIXTURES / self.language
        self.project = self.scratch / "project" / self.language
        shutil.copytree(self.fixture, self.project, ignore=lambda folder, names: [
            name for name in names if name in OWN or name == "kotlin-configs"])
        self.work = self.scratch / "work"
        Recorder.calls = []
        self.asked: list[str] = []
        self.served = {f"{resolve_edges.MAVEN_CENTRAL}/fx/test/tool/1.0/tool-1.0.jar": JAR, MAVEN_URL: MAVEN_ZIP,
                       GRADLE_URL: GRADLE_ZIP, JDK_URL: JDK_TAR}
        self.served[preparation.MISE[0]] = b"mise"
        hosts = preparation.toolchains([], required=["java", "gradle", "maven"])["hosts"]
        for request in egress.preflight(str(self.project), hosts)[0]:
            egress.respond(request["host"], str(self.project), "once")
        cache = self.scratch / "cache"
        for patcher in (mock.patch.dict(os.environ, {"LOCALAPPDATA": str(cache), "XDG_CACHE_HOME": str(cache)}),
                        mock.patch.object(jvm, "CLASSPATH", (("fx.test:tool:1.0", digest(JAR)),)),
                        # the Analysis API's session: one small jar stands for its compiler's and its own
                        mock.patch.object(kotlin, "KOTLIN_ANALYSIS", ("fx.test:tool:1.0", digest(JAR))),
                        mock.patch.object(kotlin, "KOTLIN_RUNTIME", ()),
                        mock.patch.object(kotlin, "KOTLIN_COMPILER", (("fx.test:tool:1.0", digest(JAR)),)),
                        mock.patch.object(jvm, "MAVEN", ("0.test", digest(MAVEN_ZIP))),
                        mock.patch.object(jvm, "GRADLE", ("0.test", digest(GRADLE_ZIP))),
                        mock.patch.object(preparation, "MISE", (preparation.MISE[0], digest(b"mise"), "mise")),
                        mock.patch.object(preparation, "TEMURIN", (JDK_URL, digest(JDK_TAR))),
                        mock.patch.object(resolve_edges, "open_url", self.open_url),
                        mock.patch.object(engine_tools, "open_url", self.open_url),
                        mock.patch("time.sleep")):
            patcher.start()
            self.addCleanup(patcher.stop)

    def open_url(self, url: str, timeout: float):
        self.asked.append(url)
        if url not in self.served:
            raise OSError(f"not served: {url}")
        return io.BytesIO(self.served[url])

    def wrapper(self, relative: str, url: str, sha256: str | None = None):
        path = self.project / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"distributionUrl={url}\n" + (f"distributionSha256Sum={sha256}\n" if sha256 else ""),
                        encoding="utf-8")

    def arrived(self, phase: int = 1) -> Path:
        """The files system of a created container (0 is the proxy, 1 the preparation)."""
        call = self.created()[phase]
        return self.state / "containers" / call[call.index("--name") + 1] / "fs"

    def play(self, phase: str, *, files: dict[str, Path | str] | None = None, text: str = "", code: int = 0):
        folder = self.state / "play" / phase
        for rel, source in (files or {}).items():
            target = folder / "fs" / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(source, Path) and source.is_dir():
                shutil.copytree(source, target)
            elif isinstance(source, Path):
                shutil.copyfile(source, target)
            else:
                target.write_text(source, encoding="utf-8")
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "log").write_text(text, encoding="utf-8")
        (folder / "code").write_text(str(code))

    def play_success(self):
        """What a good build leaves: the fixture's committed index, and for Kotlin its compile tasks."""
        out, kept = jvm.OUT.lstrip("/"), jvm.KEPT.lstrip("/")
        self.play("prepare", files={f"{kept}/index.scip": self.fixture / "index.scip"},
                  text=log(("index", 0, "[INFO] BUILD SUCCESS")))
        if self.language == "java":
            self.play("execute", files={f"{out}/index.scip": self.fixture / "index.scip",  # as the script copies it
                                        f"{out}/index-forward.scip": self.fixture / "index.scip",
                                        f"{out}/javap/project.txt": JAVAP},
                      text=log(("aggregate", 0, "done"), ("javap-project", 0, ""), peak=2**28))
        else:
            self.play("execute", files={f"{out}/index.scip": self.fixture / "index.scip",
                                        f"{out}/kotlin-configs": self.fixture / "kotlin-configs"},
                      text=log(("configs", 0, ""), peak=2**28))

    def ending(self, *changes: dict):
        """What the container says of each run in turn, changed where the run went to its end: with `CUT`, the files
        and the log a test played are those the time limit left."""
        real, left = container.run_in_container, list(changes)

        def run(*given, **options):
            result, change = real(*given, **options), left.pop(0) if left else {}
            return {**result, **change} if result["state"] == "done" else result
        return mock.patch.object(container, "run_in_container", run)

    def index(self, **options) -> dict:
        module = java if self.language == "java" else kotlin
        options.setdefault("engine", self.engine)
        options.setdefault("roots", {""})
        with mock.patch.object(container, "free_memory", return_value=64 * 2**30), \
                mock.patch("subprocess.Popen", Recorder):
            return module.index(self.project, self.work, **options)

    def calls(self) -> list[list[str]]:
        path = self.state / "calls.jsonl"
        return [json.loads(row) for row in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []

    def created(self) -> list[list[str]]:
        """The containers created, but the one that only receives the run's resolver file and never starts
        (`container.name_resolver`)."""
        return [call for call in self.calls() if call[0] == "create" and call[-1] != "true"]

    def assert_led_by_the_resolver(self, call: list[str]) -> None:
        """A created container reaches the run's proxy by its resolver alone: the read-only mount of the one file,
        and no proxy variable beside it."""
        self.assertEqual([word for word in call if "_proxy=" in word.lower()], [])
        [mount] = [call[index + 1] for index, token in enumerate(call) if token == "--mount"]
        kind, source, *rest = mount.split(",")
        self.assertEqual((kind, rest), ("type=volume", ["dst=/etc/resolv.conf", "volume-subpath=resolv.conf", "readonly"]))
        self.assertTrue(source.startswith("src=daodan-dns-"), source)


class EachBuildTests:
    """One run per build folder of the pre-map, for Java and for Kotlin alike."""

    def test_each_build_the_pre_map_names_runs_in_a_container_of_its_own(self):
        """A project with its build in a subfolder, beside another: one run per build folder, over that folder
        only, its index named from the checkout by the folder."""
        shutil.copytree(self.project, self.scratch / "second")
        shutil.move(str(self.scratch / "second"), str(self.project / "services/shop"))
        self.play_success()
        result = self.index(roots={"", "services/shop"})
        self.assertNotIn("state", result)
        self.assertEqual([prefix for _path, prefix in result["indexes"]], ["", "services/shop"])
        self.assertEqual(result["builds"], [{"root": "", "state": "done"}, {"root": "services/shop", "state": "done"}])
        self.assertEqual(sorted({run["build"] for run in result["runs"]}), ["", "services/shop"])
        copied = [self.state / "containers" / call[call.index("--name") + 1] / "fs" for call in self.created()]
        roots = sorted({path.parent.relative_to(fs).as_posix() for fs in copied for name in BUILD_FILES
                        for path in fs.rglob(name) if "tools" not in path.parts} - {"."}, key=len)
        self.assertNotIn("services/shop", roots)  # the second run holds only its own folder

    def test_what_the_copy_of_the_project_left_out_is_a_gap_of_the_build(self):
        """A link Git tracks to outside the project stays out of the copy (`container.copy_perimeter`): a gap of
        the build beside the preparation's own."""
        left = {"kind": "link_outside", "path": "x.java", "target": "../y.java", "detail": "x.java links outside"}
        copied = container.copy_perimeter
        self.play_success()
        self.play("prepare", files={f"{jvm.KEPT.lstrip('/')}/index.scip": self.fixture / "index.scip"},
                  text=log(("index", 0, "[INFO] BUILD SUCCESS")) + "DAODAN-MISSING gradle@1.0\n")
        with mock.patch.object(container, "copy_perimeter", lambda *given: {**copied(*given), "gaps": [left]}):
            gaps = self.index().get("gaps", [])
        self.assertIn(left, gaps)
        self.assertIn("toolchain_unavailable", [gap["kind"] for gap in gaps])

    def test_a_build_s_container_holds_the_checkout_and_its_steps_run_in_its_folder(self):
        """A build reads what lies outside its folder as it does in a checkout (opentelemetry-demo's services read
        the protos at `../../pb`): its container holds the checkout, and its steps run in the build's folder."""
        shutil.copytree(self.project, self.scratch / "second")
        shutil.move(str(self.scratch / "second"), str(self.project / "services/shop"))
        (self.project / "pb").mkdir()
        (self.project / "pb/demo.proto").write_text('syntax = "proto3";\n', encoding="utf-8")
        self.play_success()
        self.index(roots={"services/shop"})
        fs = self.arrived(1) / "work"
        self.assertTrue((fs / "pb/demo.proto").is_file())
        self.assertTrue(any((fs / "services/shop" / name).is_file() for name in BUILD_FILES))
        for phase in ("prepare", "execute"):
            self.assertIn("\nDAODAN_ROOT=services/shop\n",
                          (self.state / f"scripts/{phase}.sh").read_text(encoding="utf-8"))

    def test_a_build_runs_on_the_jdks_its_own_files_state_not_another_build_s(self):
        """opentelemetry-demo's fraud-detection states Kotlin's JVM target 17 and no JDK; its ad service states
        Java 21: fraud-detection runs on the image's 17, as its CI's image does (on 21 its compileJava would target
        21 against compileKotlin's 17), and the ad service on 21. A file above the build states for it too."""
        self.serve_mise()
        shutil.copytree(self.project, self.scratch / "second")
        shutil.move(str(self.scratch / "second"), str(self.project / "src/fraud"))
        self.play_success()
        other = {"tool": "java", "version": "21", "declared_in": "src/ad/build.gradle#sourceCompatibility"}
        self.index(roots={"src/fraud"}, toolchains=[other])
        script = (self.state / "scripts/prepare.sh").read_text(encoding="utf-8")
        self.assertIn("\nDAODAN_JDK=17\n", script)
        self.assertNotIn("install java@21", script)
        for declared_in in ("src/fraud/build.gradle#sourceCompatibility", ".tool-versions"):
            self.index(roots={"src/fraud"}, toolchains=[other, {**other, "declared_in": declared_in}])
            script = (self.state / "scripts/prepare.sh").read_text(encoding="utf-8")
            self.assertIn("\nDAODAN_JDK=21\n", script, declared_in)

    def test_an_android_build_that_stops_on_a_missing_google_services_json_names_the_file_and_its_plugin(self):
        missing = ("* What went wrong:\nExecution failed for task ':app:processDebugGoogleServices'.\n"
                   "> File google-services.json is missing. The Google Services Plugin cannot function without it.")
        self.play("prepare", text=log(("index", 1, missing)), code=1)
        result = self.index(tools={"": ["gradle"]})
        gap = next(gap for gap in result.get("gaps", ()) if gap["kind"] == "build_input_missing")
        self.assertEqual(gap["path"], ".")
        for said in ("google-services.json", "com.google.gms.google-services"):
            self.assertIn(said, gap["detail"])

    def test_a_build_whose_protobuf_sources_only_its_dockerfile_copies_says_so_in_its_reason(self):
        """otel-demo's src/fraud-detection: the protobuf Gradle plugin generates the classes `main.kt` imports from
        src/main/proto, which the checkout has not: only the build's Dockerfile copies them there, from pb/."""
        (self.project / "build.gradle.kts").write_text(
            'plugins {\n    id("com.google.protobuf") version "0.10.1"\n}\n', encoding="utf-8")
        (self.project / "Dockerfile").write_text(
            "FROM gradle:9.8.2-jdk17 AS builder\nWORKDIR /usr/src/app/\nCOPY ./src/fraud-detection/ ./\n"
            "COPY ./pb/ ./src/main/proto/\nRUN gradle shadowJar\n", encoding="utf-8")
        error = ("e: file:///work/src/main/kotlin/frauddetection/main.kt:14:8 Unresolved reference 'oteldemo'.\n"
                 "* What went wrong:\nExecution failed for task ':compileKotlin'.")
        self.play("prepare", text=log(("index", 1, error)), code=1)
        reason = self.index(tools={"": ["gradle"]})["reason"]
        for said in ("com.google.protobuf", "src/main/proto", "Dockerfile:4", "COPY ./pb/ ./src/main/proto/",
                     "Unresolved reference 'oteldemo'"):
            self.assertIn(said, reason)
        with self.subTest("a checkout with its .proto files: another cause"):
            (self.project / "src/main/proto").mkdir(parents=True)
            (self.project / "src/main/proto/demo.proto").write_text('syntax = "proto3";\n', encoding="utf-8")
            self.assertNotIn("com.google.protobuf", self.index(tools={"": ["gradle"]})["reason"])

    def test_a_gradle_build_that_asks_for_a_newer_jvm_than_it_states_runs_again_on_the_one_its_error_names(self):
        """kotlinconf without its devcontainer: a plugin needs JVM 21, the project states no JDK and the
        build runs on the image's 17. It runs once more on JDK 21, the version Gradle's error names, and says so."""
        self.serve_mise()
        error = ("> Could not resolve dev.zacsweers.metro:gradle-plugin:1.5.2.\n      > Dependency requires at least"
                 " JVM runtime version 21. This build uses a Java 17 JVM.")
        self.play("prepare", text=log(("index", 1, error)), code=1)
        real = container.run_in_container

        def twice(*given, **options):
            result = real(*given, **options)
            if not (self.state / "play/execute").is_dir():
                self.play_success()  # the second run, on JDK 21, builds
            return result
        with mock.patch.object(container, "run_in_container", twice):
            result = self.index(tools={"": ["gradle"]})
        self.assertTrue(result["indexes"])
        script = (self.state / "scripts/prepare.sh").read_text(encoding="utf-8")
        self.assertIn("install java@21", script)
        self.assertIn("\nDAODAN_JDK=21\n", script)
        gap = next(gap for gap in result.get("gaps", ()) if gap["kind"] == "jdk_from_build_error")
        for said in ("JVM runtime version 21", "JDK 21"):
            self.assertIn(said, gap["detail"])

    def test_a_build_that_fails_keeps_the_others_and_says_which_failed(self):
        shutil.copytree(self.project, self.scratch / "second")
        shutil.move(str(self.scratch / "second"), str(self.project / "services/shop"))
        self.play_success()
        real = jvm.run
        calls = []

        def one_fails(project_dir, *args, **options):
            calls.append(Path(project_dir))
            if Path(project_dir).name == "shop":
                return {"state": "failed", "cause": "the build failed"}, [], Path(args[0]) / "nothing"
            return real(project_dir, *args, **options)

        with mock.patch.object(jvm, "run", one_fails):
            result = self.index(roots={"", "services/shop"})
        self.assertNotIn("state", result)
        self.assertEqual([prefix for _path, prefix in result["indexes"]], [""])
        self.assertEqual(result["builds"][1]["root"], "services/shop")
        self.assertEqual(result["builds"][1]["state"], "failed")

    FIRST_STEP = {"java": "aggregate", "kotlin": "configs"}  # the execution's, once it has copied the index

    def test_of_two_builds_the_one_cut_at_its_time_limit_keeps_its_index_and_its_gap_names_it(self):
        """The shop builds its site in the root and its warehouse in services/shop. Both indexes are ready, then the
        warehouse's first step after its index reaches the time limit: both indexes are read, and one gap says which
        build is incomplete and why."""
        shutil.copytree(self.project, self.scratch / "second")
        shutil.move(str(self.scratch / "second"), str(self.project / "services/shop"))
        self.play_success()
        self.then(lambda: self.play("execute", text=cut_log(begun=self.FIRST_STEP[self.language])))
        with self.ending({}, self.CUT):
            result = self.index(roots={"", "services/shop"})
        self.assertNotIn("state", result)
        self.assertEqual([prefix for _path, prefix in result["indexes"]], ["", "services/shop"])
        [gap] = [gap for gap in result["gaps"] if gap["kind"] in engine_pass.INCOMPLETE_GAP_KINDS]
        self.assertEqual(gap["path"], "services/shop")
        self.assertIn("cut off at its time limit", gap["detail"])

    def test_an_index_that_may_not_have_come_back_whole_is_not_read_and_the_reason_says_what_stopped_it(self):
        """The shop's index is ready when its preparation ends, and the execution copies it out before anything else.
        When the time limit comes during that copy, the copy fails for want of disk or the engine loses the outputs,
        the file that came back may be half an index: none is read, whatever the file holds."""
        half = self.scratch / "half.scip"
        half.write_bytes((self.fixture / "index.scip").read_bytes()[:200])
        lost = "copy of /daodan/out failed with code 1: engine connection lost"
        self.play_success()
        for case, text, change, said in (
                ("during the copy", cut_log(), self.CUT, "cut off at its time limit"),
                ("in the head's step, before the copy", cut_log(begun="jdk"), self.CUT, "cut off at its time limit"),
                ("the copy failed", log(), {"exit_code": 70}, "exit code 70"),
                ("the engine lost the outputs", log((self.FIRST_STEP[self.language], 0, "")),
                 {"state": "failed", "exit_code": None, "cause": lost}, lost)):
            with self.subTest(case=case):
                self.play("execute", files={f"{jvm.OUT.lstrip('/')}/index.scip": half}, text=text)
                with self.ending(change):
                    result = self.index()
                self.assertEqual((result["state"], result["indexes"]), ("failed", []))
                self.assertIn(said, result["reason"])

    def test_without_a_build_in_the_pre_map_nothing_runs_and_the_cause_is_said(self):
        result = self.index(roots=set())
        self.assertEqual(result["state"], "unavailable")
        self.assertIn("no Gradle or Maven build", result["reason"])
        self.assertEqual(self.created(), [])

    def test_the_builds_are_the_outermost_gradle_and_maven_units_of_the_pre_map(self):
        record = {"units": [{"kind": "gradle-project", "root": "."}, {"kind": "gradle-project", "root": "app"},
                            {"kind": "maven-module", "root": "svc"}, {"kind": "maven-module", "root": "svc/core"},
                            {"kind": "gradle-project", "root": "tools/plugin"}, {"kind": "npm-package", "root": "web"}]}
        both = {"units": [{"kind": "gradle-project", "root": "."}, {"kind": "maven-module", "root": "."},
                          {"kind": "maven-module", "root": "core"}]}  # one folder, two builds
        for module in (java, kotlin):
            self.assertEqual(module.structure(record)["roots"], {"", "svc"})
            self.assertEqual(module.structure(record)["tools"], {"": ["gradle"], "svc": ["maven"]})
            self.assertEqual(module.structure(both)["tools"], {"": ["gradle", "maven"]})

    def test_a_folder_two_build_tools_build_is_built_by_the_next_only_when_one_gives_no_index(self):
        """A folder with a Gradle build and a Maven one: scip-java is told which (`--build-tool`), Gradle first;
        both compile the same files, so Maven builds only when Gradle gave no index, and Gradle's cause stays."""
        self.play_success()
        real, tools = jvm.run, []

        def gradle_fails(project_dir, work_dir, prepare, *args, **options):
            tools.append(re.search(r"^DAODAN_TOOL=(\w*)$", prepare, re.M).group(1))
            if tools[-1] == "gradle":
                return {"state": "failed", "cause": "no toolchain"}, [], Path(work_dir) / "nothing"
            return real(project_dir, work_dir, prepare, *args, **options)

        with mock.patch.object(jvm, "run", gradle_fails):
            result = self.index(roots={""}, tools={"": ["gradle", "maven"]})
        self.assertEqual(tools, ["gradle", "maven"])
        self.assertEqual([prefix for _path, prefix in result["indexes"]], [""])
        self.assertEqual([(build["tool"], build["state"]) for build in result["builds"]],
                         [("gradle", "failed"), ("maven", "done")])
        tools.clear()
        with mock.patch.object(jvm, "run", gradle_fails):
            result = self.index(roots={""}, tools={"": ["maven", "gradle"]})
        self.assertEqual(tools, ["maven"])  # the first gave an index: the second does not build
        self.assertEqual([build["tool"] for build in result["builds"]], ["maven"])

    def test_scip_java_is_told_the_build_tool_of_the_folder(self):
        self.play_success()
        self.index(roots={""}, tools={"": ["maven"]})
        script = (self.state / "scripts/prepare.sh").read_text(encoding="utf-8")
        self.assertIn("\nDAODAN_TOOL=maven\n", script)
        self.assertIn('"$SCIP_JAVA" index --output "$OUT/index.scip" ${DAODAN_TOOL:+--build-tool=$DAODAN_TOOL}',
                      script)


class PreparationTests:
    """A JVM build takes the preparation's steps (`preparation`): its proxy for the JVM, the restore of the
    dependencies before scip-java, a JDK the pre-map states above the image's from mise; what they could not do is
    a gap of the stage, and the build goes on."""

    def manager(self) -> str:
        return "maven" if self.language == "java" else "gradle"

    def serve_mise(self):
        tool = b"mise"
        self.served[preparation.MISE[0]] = tool
        patcher = mock.patch.object(preparation, "MISE", (preparation.MISE[0], digest(tool), "mise"))
        patcher.start()
        self.addCleanup(patcher.stop)
        return tool

    def test_the_build_restores_its_dependencies_with_the_preparation_before_scip_java(self):
        self.play_success()
        self.index()
        script = (self.state / "scripts/prepare.sh").read_text(encoding="utf-8")
        line = preparation.restore(self.manager(), ["."])
        self.assertIn(preparation.JAVA_USER_HOME, line)  # the JVM's home: the one setting the restore gives Java
        self.assertNotIn("proxy", script.lower())  # no program is told a proxy: the run's network leads to the gateway
        self.assertIn(line, script)
        called = re.compile(r"\bscip_index\b(?! *\(\))")  # scip-java's index, defined above the restore
        self.assertIsNone(called.search(script[:script.index(line)]))
        self.assertIsNotNone(called.search(script[script.index(line):]))

    def test_a_restore_that_fails_is_a_gap_and_the_build_goes_on(self):
        self.play_success()
        failed = (f"DAODAN-RESTORE-FAILED {self.manager()} .\n[ERROR] Could not resolve com.example:gone:1.0\n"
                  "DAODAN-RESTORE-END\n")
        self.play("prepare", text=failed + log(("index", 0, "[INFO] BUILD SUCCESS")))
        result = self.index()
        self.assertTrue(result["indexes"])
        self.assertEqual(result["gaps"], preparation.restore_gaps(failed))

    def test_a_jdk_the_pre_map_states_above_the_images_is_installed_by_the_preparation(self):
        tool = self.serve_mise()
        self.play_success()
        self.index(toolchains=[{"tool": "java", "version": "21", "declared_in": "pom.xml#maven.compiler.release"}])
        script = (self.state / "scripts/prepare.sh").read_text(encoding="utf-8")
        self.assertIn("install java@21", script)
        self.assertIn("mise/installs/java", script)  # JAVA_HOME follows the JDK installed
        self.assertIn("api.adoptium.net", self.created()[0])
        self.assertEqual((self.arrived(1) / preparation.IN.lstrip("/") / "mise").read_bytes(), tool)

    def test_each_jdk_a_gradle_toolchain_asks_for_is_installed_and_the_build_runs_on_the_newest(self):
        """A composite build's toolchains (an included build on 17, its projects on 21): the image holds 17, the
        preparation installs the others, and the build runs on the newest stated above the image's."""
        self.serve_mise()
        self.play_success()
        field = "#java.toolchain.languageVersion"
        self.index(toolchains=[
            {"tool": "java", "version": "17", "declared_in": f"libs/money/build.gradle.kts{field}"},
            {"tool": "java", "version": "21", "declared_in": f"api/build.gradle.kts{field}"},
            {"tool": "java", "version": "11", "declared_in": f"legacy/build.gradle{field}"},
            {"tool": "java", "version": "1.8", "declared_in": "pom.xml#maven-compiler-plugin.source"}])
        script = (self.state / "scripts/prepare.sh").read_text(encoding="utf-8")
        self.assertIn("install java@21", script)
        self.assertIn("install java@11", script)
        self.assertNotIn("install java@17", script)  # the image's
        self.assertNotIn("install java@1.8", script)  # a pom's level is no toolchain of Gradle's
        self.assertIn("\nDAODAN_JDK=21\n", script)

    def test_a_jdk_the_image_holds_is_not_installed(self):
        self.play_success()
        self.index(toolchains=[{"tool": "java", "version": "1.8", "declared_in": "pom.xml#x"},
                               {"tool": "java", "version": "17", "declared_in": "pom.xml#y"}])
        script = (self.state / "scripts/prepare.sh").read_text(encoding="utf-8")
        self.assertNotIn("install java@", script)
        self.assertNotIn("api.adoptium.net", self.created()[0])

    def test_the_build_of_a_folder_that_states_no_jdk_runs_on_the_one_of_the_dev_container(self):
        """The demo beside it is on Java 8, which says nothing of the root."""
        self.serve_mise()
        self.play_success()
        self.index(toolchains=[
            {"tool": "java", "version": "21", "declared_in": ".devcontainer/devcontainer.json#image"},
            {"tool": "java", "version": "1.8", "declared_in": "demo/pom.xml#maven.compiler.release"}])
        self.assertIn("install java@21", (self.state / "scripts/prepare.sh").read_text(encoding="utf-8"))

    def test_a_jdk_the_preparation_could_not_install_is_a_gap_and_the_build_still_needs_it(self):
        self.serve_mise()
        self.play("prepare", text="DAODAN-MISSING java@21\n" + log(
            ("index", 1, "> No matching toolchains found for requested specification: {languageVersion=21}")), code=1)
        result = self.index(toolchains=[{"tool": "java", "version": "21", "declared_in": "build.gradle#x"}])
        self.assertEqual(result["state"], "unavailable")
        self.assertIn("JDK 21", result["reason"])
        self.assertEqual([gap["kind"] for gap in result["gaps"]], ["toolchain_unavailable"])

    ASKS_21 = ("> No matching toolchains found for requested specification: "
               "{languageVersion=21, vendor=any, implementation=vendor-specific}")

    def asking(self, said: str) -> None:
        self.play("prepare", text=log(("index", 1, said)), code=1)

    def then(self, *plays) -> list[int]:
        """Each run of the container after the first takes the next of `plays`; the list counts the runs."""
        real, runs = container.run_in_container, []

        def run(*given, **options):
            result = real(*given, **options)
            runs.append(1)
            if len(runs) <= len(plays):
                plays[len(runs) - 1]()
            return result
        patcher = mock.patch.object(container, "run_in_container", run)
        patcher.start()
        self.addCleanup(patcher.stop)
        return runs

    def test_a_build_that_asks_for_a_jdk_above_the_one_it_ran_on_runs_again_on_it_and_says_the_project_states_none(self):
        self.serve_mise()
        self.asking(self.ASKS_21)
        runs = self.then(self.play_success)
        result = self.index()
        self.assertTrue(result["indexes"])
        self.assertEqual(len(runs), 2)
        script = (self.state / "scripts/prepare.sh").read_text(encoding="utf-8")
        self.assertIn("install java@21", script)
        self.assertIn("\nDAODAN_JDK=21\n", script)
        gap = next(gap for gap in result["gaps"] if gap["kind"] == "jdk_from_build_error")
        for said in ("languageVersion=21", "no JDK at or above 21", "ran again on JDK 21"):
            self.assertIn(said, gap["detail"])

    def test_a_second_run_that_asks_for_a_still_newer_jdk_is_a_gap_naming_the_one_tried_and_has_no_third_run(self):
        self.serve_mise()
        self.asking(self.ASKS_21)
        runs = self.then(lambda: self.asking(self.ASKS_21.replace("=21", "=25")))
        result = self.index()
        self.assertEqual(len(runs), 2)
        self.assertEqual(result["state"], "unavailable")
        self.assertIn("JDK 25", result["reason"])
        self.assertIn("JDK 21", result["reason"])

    def test_a_second_run_that_fails_for_another_reason_says_which_jdk_it_ran_on(self):
        self.serve_mise()
        self.asking(self.ASKS_21)
        runs = self.then(lambda: self.asking("> Task :compileKotlin FAILED"))
        result = self.index()
        self.assertEqual(len(runs), 2)
        self.assertEqual(result["state"], "failed")
        self.assertIn("ran again on JDK 21", result["reason"])
        self.assertIn("jdk_from_build_error", [gap["kind"] for gap in result["gaps"]])

    def test_a_second_run_that_fails_keeps_the_index_the_first_gave_and_says_why(self):
        """The shop's build gives its index on JDK 17, while Gradle says that one of its plugins needs JVM 21. The
        build runs again on JDK 21 and fails: the first index stays, a gap says the second run's error, and what the
        second run edited is not said of the index."""
        self.serve_mise()
        self.play_success()
        self.play("prepare", text=log(("index", 0, "> Dependency requires at least JVM runtime version 21. "
                                                   "This build uses a Java 17 JVM.")))
        runs = self.then(lambda: self.asking('DAODAN_RAISED "app: Java toolchain 8 -> 17"\n'
                                             "> Task :compileKotlin FAILED"))
        result = self.index()
        self.assertEqual(len(runs), 2)
        self.assertNotIn("state", result)
        [[path, _prefix]] = result["indexes"]
        self.assertTrue(Path(path).is_file())
        self.assertEqual([gap["kind"] for gap in result["gaps"]], ["jdk_from_build_error", "build_failed"])
        for said in ("ran again on JDK 21", "preparation exited with code 1", "Task :compileKotlin FAILED"):
            self.assertIn(said, result["gaps"][1]["detail"])

    def test_a_jdk_that_cannot_be_installed_is_a_gap_naming_it_and_the_run_is_not_repeated_again(self):
        self.serve_mise()
        self.asking(self.ASKS_21)
        runs = self.then(lambda: self.play("prepare", text="DAODAN-MISSING java@21\n" + log(("index", 1, self.ASKS_21)),
                                           code=1))
        result = self.index()
        self.assertEqual(len(runs), 2)
        self.assertEqual(result["state"], "unavailable")
        self.assertIn("JDK 21", result["reason"])
        self.assertIn("image's JDK 17", result["reason"])
        self.assertEqual([gap["kind"] for gap in result["gaps"]], ["jdk_from_build_error", "toolchain_unavailable"])

    def test_a_second_run_whose_jdk_did_not_install_says_it_ran_on_the_images_when_the_error_is_gradle_s_own(self):
        """Gradle's words (`gradle.ASKS`) are not in `NEWER`: `judged` does not see them, and the failure of the second
        run must not claim a JDK that did not install."""
        said = ("> Could not resolve dev.zacsweers.metro:gradle-plugin:1.5.2.\n      > Dependency requires at least"
                " JVM runtime version 21. This build uses a Java 17 JVM.")
        self.serve_mise()
        self.asking(said)
        runs = self.then(lambda: self.play("prepare", text="DAODAN-MISSING java@21\n" + log(("index", 1, said)), code=1))
        result = self.index()
        self.assertEqual((len(runs), result["state"]), (2, "failed"))
        self.assertIn("JDK 21, which its first error asked for, did not install", result["reason"])
        self.assertIn("image's JDK 17", result["reason"])
        self.assertNotIn("ran again on JDK 21", result["reason"])

    def test_a_build_that_asks_for_no_newer_jdk_runs_once_as_before(self):
        self.asking("> Task :compileJava FAILED")
        runs = self.then()
        result = self.index()
        self.assertEqual((len(runs), result["state"]), (1, "failed"))
        self.assertNotIn("jdk_from_build_error", [gap["kind"] for gap in result.get("gaps", ())])

    def test_a_jdk_the_project_states_at_the_one_asked_is_used_from_the_first_run_and_there_is_no_second(self):
        self.serve_mise()
        self.asking(self.ASKS_21)
        runs = self.then()
        stated = [{"tool": "java", "version": "21", "declared_in": "build.gradle.kts#java.toolchain.languageVersion"}]
        result = self.index(toolchains=stated)
        script = (self.state / "scripts/prepare.sh").read_text(encoding="utf-8")
        self.assertIn("install java@21", script)
        self.assertIn("\nDAODAN_JDK=21\n", script)
        self.assertEqual((len(runs), result["state"]), (1, "failed"))
        self.assertNotIn("jdk_from_build_error", [gap["kind"] for gap in result.get("gaps", ())])

    # Gradle's own words (`JavaToolchainSpec.getDisplayName`): a build naming no vendor prints `vendor=any vendor`.
    SPEC = "{languageVersion=21, vendor=%s, implementation=vendor-specific, nativeImageCapable=false}"
    ASKS_ANY = "> Cannot find a Java installation on your machine (Linux 4.19.0-gvisor amd64) matching: " + SPEC % "any vendor"
    ASKS_JETBRAINS = ASKS_ANY.replace("any vendor", "JetBrains")
    DAEMON = "gradle/gradle-daemon-jvm.properties#toolchainVersion"
    JETBRAINS_21 = {"tool": "java", "version": "21", "vendor": "JETBRAINS",
                    "declared_in": "build.gradle.kts#java.toolchain.languageVersion"}

    def test_a_build_whose_error_names_a_vendor_runs_again_on_that_vendor_s_jdk_and_says_which(self):
        self.serve_mise()
        self.asking(self.ASKS_JETBRAINS)
        egress.respond("cache-redirector.jetbrains.com", str(self.project), "once")  # approved for this analysis: it opens only then
        runs = self.then(self.play_success)
        result = self.index()
        self.assertTrue(result["indexes"])
        self.assertEqual(len(runs), 2)
        script = (self.state / "scripts/prepare.sh").read_text(encoding="utf-8")
        self.assertIn("install java@jetbrains-21", script)
        self.assertIn("\nDAODAN_JDK=21\n", script)
        self.assertTrue(any("cache-redirector.jetbrains.com" in call for call in self.created()))
        gap = next(gap for gap in result["gaps"] if gap["kind"] == "jdk_from_build_error")
        for said in ("languageVersion=21", "JetBrains", "ran again on"):
            self.assertIn(said, gap["detail"])

    def test_an_error_that_names_no_vendor_asks_for_the_jdk_as_before(self):
        self.serve_mise()
        self.asking(self.ASKS_ANY)
        runs = self.then(self.play_success)
        result = self.index()
        script = (self.state / "scripts/prepare.sh").read_text(encoding="utf-8")
        self.assertEqual(len(runs), 2)
        self.assertIn(" install java@21 ", script)
        self.assertNotIn("jetbrains", script)
        self.assertNotIn("vendor", next(gap for gap in result["gaps"] if gap["kind"] == "jdk_from_build_error")["detail"])

    def test_a_vendor_the_error_names_at_the_major_the_build_ran_on_is_asked_for_once_and_not_again(self):
        """The build ran on JDK 21 of mise's default vendor; its error says the JetBrains one: one more run, no third."""
        self.serve_mise()
        self.asking(self.ASKS_JETBRAINS)
        runs = self.then(lambda: self.asking(self.ASKS_JETBRAINS))
        stated = [{"tool": "java", "version": "21", "declared_in": "build.gradle.kts#java.toolchain.languageVersion"}]
        self.index(toolchains=stated)
        script = (self.state / "scripts/prepare.sh").read_text(encoding="utf-8")
        self.assertEqual(len(runs), 2)
        self.assertIn("install java@jetbrains-21", script)

    def test_a_jdk_of_a_vendor_the_project_states_is_installed_from_the_first_run_and_there_is_no_second(self):
        self.serve_mise()
        self.asking(self.ASKS_JETBRAINS)
        runs = self.then()
        result = self.index(toolchains=[self.JETBRAINS_21])
        script = (self.state / "scripts/prepare.sh").read_text(encoding="utf-8")
        self.assertIn("install java@jetbrains-21", script)
        self.assertIn("\nDAODAN_JDK=21\n", script)
        self.assertEqual((len(runs), result["state"]), (1, "failed"))
        self.assertNotIn("jdk_from_build_error", [gap["kind"] for gap in result.get("gaps", ())])

    def test_of_two_jdks_at_one_major_the_one_that_names_a_vendor_runs_the_build(self):
        self.serve_mise()
        self.play_success()
        build = {"tool": "java", "version": "21", "declared_in": "build.gradle.kts#java.toolchain.languageVersion"}
        self.index(toolchains=[build, self.JETBRAINS_21])
        script = (self.state / "scripts/prepare.sh").read_text(encoding="utf-8")
        self.assertIn(" install java@jetbrains-21 ", script)
        self.assertNotIn(" install java@21 ", script)

    def test_a_jdk_at_the_images_major_is_installed_when_it_is_of_another_vendor_and_not_when_it_is_temurin(self):
        self.serve_mise()
        self.play_success()
        declared = self.JETBRAINS_21["declared_in"]
        self.index(toolchains=[{"tool": "java", "version": "17", "vendor": "ADOPTIUM", "declared_in": declared}])
        self.assertNotIn("install java@", (self.state / "scripts/prepare.sh").read_text(encoding="utf-8"))
        self.index(toolchains=[{"tool": "java", "version": "17", "vendor": "AMAZON", "declared_in": declared}])
        script = (self.state / "scripts/prepare.sh").read_text(encoding="utf-8")
        self.assertIn(" install java@corretto-17 ", script)
        self.assertIn("\nDAODAN_JDK=17\n", script)

    def test_a_vendor_mise_has_no_jdk_of_is_a_gap_the_build_runs_and_one_that_still_asks_for_it_says_the_image_holds_17(self):
        self.serve_mise()
        self.play_success()
        result = self.index(toolchains=[{**self.JETBRAINS_21, "vendor": "APPLE"}])
        self.assertTrue(result["indexes"])  # the build ran, on the image's JDK
        script = (self.state / "scripts/prepare.sh").read_text(encoding="utf-8")
        self.assertNotIn("install java@", script)
        [gap] = [gap for gap in result["gaps"] if gap["kind"] == "toolchain_unavailable"]
        self.assertEqual((gap["tool"], gap["version"], gap["vendor"]), ("java", "21", "APPLE"))
        self.asking(self.ASKS_ANY.replace("any vendor", "Apple"))
        runs = self.then()
        result = self.index(toolchains=[{**self.JETBRAINS_21, "vendor": "APPLE"}])
        self.assertEqual((len(runs), result["state"]), (1, "unavailable"))
        self.assertIn("image holds JDK 17", result["reason"])
        self.assertIn("toolchain_unavailable", [gap["kind"] for gap in result["gaps"]])

    def test_a_vendor_jdk_that_cannot_be_installed_is_a_gap_naming_it_and_the_run_is_not_repeated(self):
        self.serve_mise()
        self.asking(self.ASKS_JETBRAINS)
        runs = self.then(lambda: self.play("prepare", text="DAODAN-MISSING java@jetbrains-21\n" + log(
            ("index", 1, self.ASKS_JETBRAINS)), code=1))
        result = self.index()
        self.assertEqual((len(runs), result["state"]), (2, "unavailable"))
        self.assertIn("image's JDK 17", result["reason"])
        self.assertEqual([gap["kind"] for gap in result["gaps"]], ["jdk_from_build_error", "toolchain_unavailable"])
        self.assertEqual(result["gaps"][1]["version"], "jetbrains-21")

    def test_a_vendor_jdk_at_the_images_major_that_did_not_install_is_not_said_to_have_run(self):
        """Run on the image's Temurin 17, the build asks for 17 of another vendor: the rerun is on that JDK or, when it
        did not install (mise failed, or has none of the vendor), on the image's, and it must say which."""
        for vendor, name, missing in (("JetBrains", "JetBrains", "DAODAN-MISSING java@jetbrains-17\n"),
                                      ("Apple", "Apple", "")):  # mise has no JDK of Apple's: a gap of `toolchains`
            asks = self.ASKS_JETBRAINS.replace("languageVersion=21", "languageVersion=17").replace("JetBrains", vendor)
            self.serve_mise()
            self.asking(asks)
            runs = self.then(lambda: self.play("prepare", text=missing + log(("index", 1, asks)), code=1))
            result = self.index()
            self.assertEqual((len(runs), result["state"]), (2, "unavailable"), vendor)
            self.assertIn(f"{name} JDK 17", result["reason"])
            self.assertIn("did not install, so the build ran on the image's JDK 17", result["reason"])
            self.assertNotIn("ran again on JDK 17", result["reason"])
            self.assertIn("could not be installed by the preparation", result["install"])
            self.assertNotIn("declare JDK 17", result["install"])

    def test_the_stage_is_handed_the_jdk_the_pre_map_states(self):
        module = java if self.language == "java" else kotlin
        record = {"units": [], "workspace": [], "toolchains": [
            {"tool": "java", "version": "21", "declared_in": "a#x"},
            {"tool": "node", "version": "24", "declared_in": "b"}]}
        self.assertEqual(module.structure(record)["toolchains"],
                         [{"tool": "java", "version": "21", "declared_in": "a#x"}])

    ANDROID = [{"tool": "android-sdk", "version": "35", "declared_in": "app/build.gradle.kts#android.compileSdk"},
               {"tool": "android-build-tools", "version": "34.0.0",
                "declared_in": "app/build.gradle.kts#android.buildToolsVersion"}]

    def serve_cmdline_tools(self) -> bytes:
        tool = b"cmdline-tools"
        url, _digest, name = preparation.NEEDS["cmdline-tools"]["files"][0]
        self.served[url] = tool
        patcher = mock.patch.dict(preparation.NEEDS, {"cmdline-tools": {
            **preparation.NEEDS["cmdline-tools"], "files": [(url, digest(tool), name)]}})
        patcher.start()
        self.addCleanup(patcher.stop)
        return tool

    def test_the_stage_is_handed_the_android_packages_the_pre_map_states(self):
        module = java if self.language == "java" else kotlin
        record = {"units": [], "workspace": [], "toolchains": [*self.ANDROID, {"tool": "node", "version": "24"}]}
        self.assertEqual(module.structure(record)["toolchains"], self.ANDROID)

    def test_an_android_build_has_the_sdk_packages_it_states_installed_before_the_restore(self):
        """As a CI prepares one: Google's command-line tools, verified, carried in; the licences accepted; then
        sdkmanager installs exactly the stated packages from Google's repository, and ANDROID_HOME names the SDK
        in both phases (the dynamic step runs the tests in the second)."""
        tool = self.serve_cmdline_tools()
        self.play_success()
        self.index(toolchains=self.ANDROID)
        script = (self.state / "scripts/prepare.sh").read_text(encoding="utf-8")
        self.assertLess(script.index("--licenses"), script.index("'platforms;android-35'"))
        self.assertLess(script.index("'build-tools;34.0.0'"), script.index(preparation.restore(self.manager(), ["."])))
        self.assertIn("latest java", script)  # an API level supplies no JDK version
        self.assertIn("dl.google.com", self.created()[0])
        self.assertEqual((self.arrived(1) / preparation.IN.lstrip("/") / "cmdline-tools.zip").read_bytes(), tool)
        for phase in ("prepare", "execute"):
            self.assertIn(f"export ANDROID_HOME={preparation.ANDROID_HOME}",
                          (self.state / f"scripts/{phase}.sh").read_text(encoding="utf-8"))

    def test_an_sdk_package_sdkmanager_could_not_install_is_a_gap_naming_it_and_why(self):
        self.serve_cmdline_tools()
        self.play_success()
        failed = ("DAODAN-MISSING android-sdk@35 platforms;android-35: Warning: Failed to find package"
                  " 'platforms;android-35'\n")
        self.play("prepare", files={f"{jvm.KEPT.lstrip('/')}/index.scip": self.fixture / "index.scip"},
                  text=failed + log(("index", 0, "BUILD SUCCESSFUL")))
        result = self.index(toolchains=self.ANDROID)
        self.assertTrue(result["indexes"])
        self.assertEqual(result["gaps"], preparation.missing(failed))
        self.assertIn("platforms;android-35: Warning: Failed to find package", result["gaps"][0]["detail"])

    def test_the_hosts_the_project_declares_are_reached_by_the_preparation(self):
        egress.respond("jitpack.io", str(self.project), "once")  # approved for this analysis: it opens only then
        self.play_success()
        self.index(declared={"hosts": ("jitpack.io",), "where": {"jitpack.io": ["pom.xml"]}})
        self.assertIn("jitpack.io", self.created()[0])

    def test_a_build_that_states_no_android_package_carries_no_sdk(self):
        self.play_success()
        self.index(toolchains=[{"tool": "java", "version": "17", "declared_in": "pom.xml#x"}])
        script = (self.state / "scripts/prepare.sh").read_text(encoding="utf-8")
        self.assertNotIn("sdkmanager", script)
        self.assertFalse((self.arrived(1) / preparation.IN.lstrip("/") / "cmdline-tools.zip").exists())


class JavaContainerTests(PreparationTests, EachBuildTests, FakeEngineTest):
    def test_a_maven_build_does_not_install_or_run_on_the_jdk_of_a_gradle_daemon_file(self):
        """`gradle-daemon-jvm.properties` is Gradle's: a Maven build in the same folder stays on what its poms and the
        image give."""
        self.serve_mise()
        self.play_success()
        self.index(toolchains=[{**self.JETBRAINS_21, "declared_in": self.DAEMON}], tools={"": ["maven"]})
        script = (self.state / "scripts/prepare.sh").read_text(encoding="utf-8")
        self.assertNotIn("install java@jetbrains-21", script)
        self.assertIn("latest java", script)

    def test_the_build_runs_only_in_the_container(self):
        self.play_success()
        result = self.index()
        self.assertTrue(result["indexes"], result)
        for argv in Recorder.calls:  # git answers what the copy leaves out
            self.assertTrue(argv[:2] == [sys.executable, self.engine.argv[1]] or Path(argv[0]).stem.lower() == "git",
                            f"a host process other than the engine CLI and git: {argv}")
        self.assertTrue(any(argv[:2] == [sys.executable, self.engine.argv[1]] for argv in Recorder.calls))
        prepare = (self.state / "scripts/prepare.sh").read_text(encoding="utf-8")
        execute = (self.state / "scripts/execute.sh").read_text(encoding="utf-8")
        self.assertIn('step index "$SCIP_JAVA" index --output "$OUT/index.scip"', prepare)
        self.assertIn("--no-emit-inverse-relationships", execute)
        self.assertNotIn("scip-java\" index", execute)

    @unittest.skipUnless(os.name == "nt", "the shell fallback of Python's version query exists only on Windows")
    def test_the_index_starts_no_version_query_even_when_windows_does_not_answer(self):
        """With the cache empty and WMI failing, Python's `platform` would run `ver` through the shell; the index
        takes the platform from the process (`resolve_edges._platform`), so no such process starts."""
        self.play_success()
        with mock.patch.object(platform, "_uname_cache", None), \
                mock.patch.object(platform, "_wmi_query", side_effect=OSError("WMI did not answer")):
            self.index()
        self.assertNotIn(["ver"], Recorder.calls)

    def test_preparation_reaches_only_the_registries_and_execution_no_network(self):
        self.play_success()
        self.index()
        proxy, prepare, execute = self.created()
        # jcenter.bintray.com is no registry of `package-managers.json`: the proxy opens it once the user approved it
        self.assertEqual(proxy[proxy.index(PROXY) + 1:],
                         [host for host in dict.fromkeys((*jvm.registries(self.project),
                            *preparation.toolchains([], required=["java", self.manager()])["hosts"]))
                          if host != "jcenter.bintray.com"])
        for host in ("repo1.maven.org", "repo.maven.apache.org"):
            self.assertIn(host, proxy)
        portal = ("plugins.gradle.org", "plugins-artifacts.gradle.org")
        for host in portal:  # the Plugin Portal only for Gradle: it also takes plugin uploads
            (self.assertIn if self.language == "kotlin" else self.assertNotIn)(host, proxy)
        for host in ("registry.npmjs.org", "registry.yarnpkg.com", "rubygems.org", "pypi.org", "files.pythonhosted.org",
                     "index.crates.io", "static.crates.io", "api.nuget.org", "proxy.golang.org", "sum.golang.org"):
            self.assertNotIn(host, proxy)  # registries that accept publishing: a build here runs project code
        self.assertIn("github.com", proxy)  # approved for the Java installer
        self.assertEqual("services.gradle.org" in proxy, self.language == "kotlin")
        script = (self.state / "scripts/prepare.sh").read_text(encoding="utf-8")
        self.assertIsNone(re.search(r"https?://", script), "the preparation names a host")
        self.assertTrue(prepare[prepare.index("--network") + 1].startswith("daodan-net-"))
        self.assertIn(jvm.IMAGE, prepare)
        self.assert_led_by_the_resolver(prepare)
        self.assertEqual(execute[execute.index("--network") + 1], prepare[prepare.index("--network") + 1])  # T1.F.3
        self.assert_led_by_the_resolver(execute)
        self.assertIn(jvm.IMAGE, execute)
        self.assertEqual([call for call in self.calls() if call[0] in ("commit", "rmi")], [])

    def test_the_preparation_keeps_its_state_in_the_volume_execution_mounts(self):
        self.play_success()
        self.index()
        proxy, prepare, execute = self.created()
        mounts = [[call[index + 1] for index, token in enumerate(call) if token == "-v"] for call in (prepare, execute)]
        self.assertEqual(mounts[0], mounts[1])
        self.assertEqual([mount.split(":", 1)[1] for mount in mounts[0]], ["/work", container.STATE])
        for path in (jvm.LIB, jvm.TOOLS, jvm.KEPT):
            self.assertTrue(container.kept(path), path)
        self.assertEqual((self.arrived(2) / jvm.KEPT.lstrip("/") / "index.scip").read_bytes(),
                         (self.fixture / "index.scip").read_bytes())
        self.assertIn(f"HOME={container.HOME}", prepare)
        script = (self.state / "scripts/execute.sh").read_text(encoding="utf-8")
        self.assertIn(f'cp -a {jvm.KEPT}/. "$OUT"/', script)
        self.assertIn("-Duser.home=$HOME", script)

    def test_each_build_tool_has_its_own_registries(self):
        maven = jvm.registries(self.project)
        gradle_project = self.scratch / "gradle-project"
        gradle_project.mkdir()
        (gradle_project / "settings.gradle").write_text("rootProject.name = 'x'\n", encoding="utf-8")
        gradle = jvm.registries(gradle_project)
        self.assertEqual(set(maven), set(jvm.READ_ONLY))
        self.assertEqual(set(gradle), {*jvm.READ_ONLY, *jvm.PLUGIN_PORTAL})
        self.assertEqual(set(jvm.registries(self.scratch / "no-build")), set(jvm.READ_ONLY))

    def test_the_project_is_not_changed(self):
        before = tree_digest(self.project)
        self.play_success()
        self.index()
        self.assertEqual(tree_digest(self.project), before)

    def test_outputs_come_back_and_the_contract_is_returned(self):
        self.play_success()
        result = self.index()
        self.assertNotIn("state", result)
        build = self.work.resolve() / "build-0"
        self.assertEqual(result["indexes"], [[str(build / "index-forward.scip"), ""]])
        self.assertEqual((build / "index-forward.scip").read_bytes(), (self.fixture / "index.scip").read_bytes())
        self.assertEqual(result["builds"], [{"root": "", "state": "done"}])
        self.assertEqual(result["indexer"], {"name": "scip-java", "version": jvm.VERSION, "seconds": 7.5,
                                             "peak_mb": 1024})
        self.assertEqual([(run["phase"], run["step"], run["returncode"]) for run in result["runs"]],
                         [("prepare", "index", 0), ("execute", "aggregate", 0), ("execute", "javap-project", 0)])
        self.assertTrue(result["runs"][1]["same_occurrences"])
        members = json.loads((self.work / "javap.json").read_text(encoding="utf-8"))
        self.assertEqual(members["fx/Shapes"][0]["flags"], ["ACC_PUBLIC"])
        records = [json.loads(row) for row in (build / "container" / container.RECORD_NAME).read_text(
            encoding="utf-8").splitlines()]
        self.assertEqual([record["phase"] for record in records], ["prepare", "execute"])

    def test_a_forward_aggregate_cut_at_the_time_limit_is_not_read_and_the_index_stays(self):
        """The shop's index came back, and the limit came while its forward copy was written: the half file is not
        read. The index is the one the preparation finished, and the gap says the limit and what it costs."""
        half = self.scratch / "half.scip"
        half.write_bytes((self.fixture / "index.scip").read_bytes()[:200])
        self.play_success()
        self.play("execute", files={f"{jvm.OUT.lstrip('/')}/index-forward.scip": half},
                  text=cut_log(begun="aggregate"))
        with self.ending({**self.CUT, "cause": "execute: cut off at its time limit (600 s)"}):
            result = self.index()
        self.assertNotIn("state", result)
        [[path, _prefix]] = result["indexes"]
        self.assertEqual(Path(path).read_bytes(), (self.fixture / "index.scip").read_bytes())
        [gap] = result["gaps"]
        self.assertEqual(gap["kind"], "implementations_both_ways")
        self.assertIn("did not end (execute: cut off at its time limit (600 s))", gap["detail"])

    def test_a_class_listing_cut_at_the_time_limit_is_a_gap_and_the_forward_index_is_read(self):
        """The shop's forward index ended, and the limit came while javap listed its classes: the index is the
        forward one, the half listing is not read and a gap says so."""
        self.play_success()
        self.play("execute", text=cut_log(("aggregate", 0, "done"), begun="javap-project"))
        with self.ending(self.CUT):
            result = self.index()
        self.assertNotIn("state", result)
        self.assertEqual(Path(result["indexes"][0][0]).name, "index-forward.scip")
        [gap] = result["gaps"]
        self.assertIn(gap["kind"], engine_pass.INCOMPLETE_GAP_KINDS)
        self.assertIn("javap's listing of the classes did not end (cut off at its time limit)", gap["detail"])
        self.assertEqual(json.loads((self.work / "javap.json").read_text(encoding="utf-8")), {})

    def test_a_cut_after_the_edited_pom_gave_the_index_is_no_call_for_another_jdk(self):
        """The shop's build as declared stopped on a library compiled for Java 21, and the build with the edited pom
        gave the index. The time limit that comes later is no failure of the build: it does not run again on JDK 21,
        and the index stays."""
        self.serve_mise()
        self.play_success()
        self.play("prepare", text=log(
            ("index", 1, "[ERROR] class file has wrong version 65.0, should be 61.0"),
            ("plain-javac", 0, 'DAODAN_PATCHED ["<compilerId>eclipse</compilerId>"]'),
            ("index", 0, "[INFO] BUILD SUCCESS")))
        self.play("execute", text=cut_log(begun="aggregate"))
        runs = self.then()
        with self.ending(self.CUT):
            result = self.index(tools={"": ["maven"]})
        self.assertEqual(len(runs), 1)
        self.assertNotIn("state", result)
        self.assertTrue(result["indexes"])
        self.assertEqual([gap["kind"] for gap in result["gaps"]], ["implementations_both_ways", "build_edited"])

    def test_a_container_gap_is_unavailable_and_nothing_runs(self):
        for cause, remedy in (("no container engine answers: neither docker nor podman", "start Docker or Podman"),
                              ("300 MB free on the disk of D:\\daodan; Daodan's engine needs 1 GB",
                               "free space on D:\\"),
                              ("another Kiri engine runs in WSL (kiri); Daodan's would reset its network rules",
                               "open that Kiri so that `docker` answers, or stop it with wsl --terminate kiri")):
            with self.subTest(cause=cause):
                Recorder.calls = []
                with mock.patch.object(container, "find_engine", side_effect=container.Gap(cause, remedy)):
                    result = self.index(engine=None)
                self.assertEqual(result["state"], "unavailable")
                self.assertEqual(result["reason"], cause)
                self.assertEqual(result["install"], remedy)
                ran = [argv for argv in Recorder.calls if Path(argv[0]).stem.lower() != "git"]  # git: what the copy holds
                self.assertEqual((result["indexes"], ran, self.asked), ([], [], []))

    def test_memory_below_the_container_limit_is_unavailable(self):
        with mock.patch.object(container, "free_memory", return_value=2**30), mock.patch("subprocess.Popen", Recorder):
            result = java.index(self.project, self.work, roots={""}, engine=self.engine)
        self.assertEqual(result["state"], "unavailable")
        self.assertIn("1.0 GB of memory free", result["reason"])
        self.assertEqual([argv for argv in Recorder.calls if Path(argv[0]).stem.lower() != "git"], [])

    def test_a_build_failure_is_failed_with_the_output_tail(self):
        tail = "[ERROR] COMPILATION ERROR : fx/Use.java:[3,1] cannot find symbol\n12:00 ERROR scip-java: no index"
        self.play("prepare", text=log(("index", 1, tail)), code=1)
        result = self.index()
        self.assertEqual(result["state"], "failed")
        self.assertIn("preparation exited with code 1", result["reason"])
        self.assertIn("cannot find symbol", result["reason"])
        self.assertEqual(result["errors"], 2)  # lines holding " ERROR ", as `code_graph.measured` counts them
        self.assertEqual(result["indexes"], [])
        self.assertEqual(len(self.created()), 2)  # the proxy and the preparation: no execution

    def test_the_contract_feeds_the_graph_and_its_expected_ends_hold(self):
        self.play_success()
        check_fixture(self, self.language, self.index())

    def test_scip_java_and_mise_arrive_once_and_unwrapped_maven_uses_the_stable_release(self):
        self.play_success()
        self.index()
        fs = self.arrived()
        self.assertEqual((fs / jvm.LIB.lstrip("/") / "tool-1.0.jar").read_bytes(), JAR)
        self.assertEqual((fs / preparation.IN.lstrip("/") / "mise").read_bytes(), b"mise")
        self.assertIn("latest maven", (self.state / "scripts/prepare.sh").read_text(encoding="utf-8"))
        self.assertEqual(sorted(self.asked), sorted([preparation.MISE[0], JDK_URL,
                         f"{resolve_edges.MAVEN_CENTRAL}/fx/test/tool/1.0/tool-1.0.jar"]))
        self.index()
        self.assertEqual(len(self.asked), 3)

    def test_the_image_is_the_common_base_and_the_jdk_comes_as_an_input(self):
        self.assertRegex(jvm.IMAGE, r"^buildpack-deps:noble@sha256:[0-9a-f]{64}$")
        self.assertEqual(jvm.IMAGE, preparation.IMAGE)
        self.play_success()
        self.index()
        self.assertTrue(container.kept(preparation.JDK_IN), preparation.JDK_IN)
        self.assertEqual((self.arrived() / preparation.JDK_IN.lstrip("/")).read_bytes(), JDK_TAR)
        self.assertEqual(self.asked.count(JDK_URL), 1)
        for phase in ("prepare", "execute"):
            script = (self.state / f"scripts/{phase}.sh").read_text(encoding="utf-8")
            self.assertIn(preparation.UNPACK_JDK, script)
            self.assertNotIn("/opt/java", script)  # the preparation, not root, writes the state volume alone

    def test_a_jdk_archive_with_another_checksum_is_refused_before_any_container(self):
        self.served[JDK_URL] = b"a changed jdk"
        result = self.index()
        self.assertEqual(result["state"], "unavailable")
        self.assertIn("checksum mismatch", result["reason"])
        self.assertEqual(self.created(), [])

    def test_the_wrapper_distribution_is_brought_and_the_wrapper_only_calls_it(self):
        url = f"{jvm.MAVEN_SITE}3.9.test/apache-maven-3.9.test-bin.zip"
        self.served[url] = b"the wrapper's maven"
        self.wrapper(".mvn/wrapper/maven-wrapper.properties", url, digest(b"the wrapper's maven"))
        (self.project / "mvnw").write_text("#!/bin/sh\ncurl https://example.com/maven.zip\n", encoding="utf-8")
        self.play_success()
        self.index()
        self.assertEqual((self.arrived() / jvm.TOOLS.lstrip("/") / "apache-maven-3.9.test-bin.zip").read_bytes(),
                         b"the wrapper's maven")
        self.assertNotIn(MAVEN_URL, self.asked)
        script = (self.state / "scripts/prepare.sh").read_text(encoding="utf-8")
        self.assertIn("wrapper=mvnw", script)
        self.assertIn("printf '#!/bin/sh\\nexec %s \"$@\"\\n' \"$tool\" > \"$wrapper\"", script)

    def test_a_checksum_mismatch_is_refused_before_any_container(self):
        url = f"{jvm.MAVEN_SITE}3.9.test/apache-maven-3.9.test-bin.zip"
        self.served[url] = b"a changed distribution"
        self.wrapper(".mvn/wrapper/maven-wrapper.properties", url, "0" * 64)
        result = self.index()
        self.assertEqual(result["state"], "unavailable")
        self.assertIn("checksum mismatch", result["reason"])
        self.assertEqual(self.created(), [])
        self.assertEqual(list((self.scratch / "cache").rglob("apache-maven-3.9.test-bin.zip*")), [])

    def test_a_wrapper_naming_another_site_is_unavailable_and_nothing_is_fetched_from_it(self):
        self.wrapper(".mvn/wrapper/maven-wrapper.properties", "https://mirror.example.com/apache-maven-3.9.6-bin.zip")
        result = self.index()
        self.assertEqual(result["state"], "unavailable")
        self.assertIn("mirror.example.com", result["reason"])
        self.assertIn(".mvn/wrapper/maven-wrapper.properties", result["install"])
        self.assertFalse(any("example.com" in url for url in self.asked))
        self.assertEqual(self.created(), [])

    def test_a_maven_build_on_a_jdk_scip_java_does_not_run_on_is_indexed_on_the_image_s_and_says_so(self):
        """javapoet's pom states Java 8; scip-java's compiler plugin runs on javac 17 or newer only: the build is
        indexed on the image's JDK, none is installed for it, and the result says why. A pom that states its
        `release` states no JDK: the image's compiles it for that release."""
        self.play_success()
        stated = [{"tool": "java", "version": "1.8", "declared_in": "pom.xml#properties.java.version"}]
        result = self.index(tools={"": ["maven"]}, toolchains=stated)
        self.assertNotIn("install java@", (self.state / "scripts/prepare.sh").read_text(encoding="utf-8"))
        self.assertTrue(result["indexes"])
        gap = next(gap for gap in result.get("gaps", ()) if gap["kind"] == "jdk_unsupported")
        self.assertEqual(gap["path"], ".")
        for said in ("Java 8", "pom.xml#properties.java.version", "JDK 17", "scip-java"):
            self.assertIn(said, gap["detail"])
        release = [{"tool": "java", "version": "8", "declared_in": "pom.xml#maven-compiler-plugin.release"}]
        self.assertNotIn("gaps", self.index(tools={"": ["maven"]}, toolchains=release))

    def test_a_gradle_toolchain_scip_java_does_not_run_on_is_compiled_on_and_the_gap_says_why_no_index(self):
        """Gradle runs on the image's JDK and compiles on the toolchain its scripts ask for, which the preparation
        installs and hands it: on 11, where scip-java's plugin, of Java 17's class files, does not load, the
        failure says why. A toolchain of 17 or newer has no such gap."""
        self.serve_mise()
        field = "#java.toolchain.languageVersion"
        stated = [{"tool": "java", "version": "11", "declared_in": f"lib/build.gradle.kts{field}"}]
        self.play("prepare", text=log(("index", 1, "> Task :lib:compileJava FAILED")), code=1)
        result = self.index(tools={"": ["gradle"]}, toolchains=stated)
        script = (self.state / "scripts/prepare.sh").read_text(encoding="utf-8")
        self.assertIn("install java@11", script)
        self.assertIn("\nDAODAN_JDK=17\n", script)  # Gradle itself runs on the image's
        self.assertEqual(result["state"], "failed")
        gap = next(gap for gap in result.get("gaps", ()) if gap["kind"] == "jdk_unsupported")
        self.assertEqual(gap["path"], ".")
        for said in ("Java 11", f"lib/build.gradle.kts{field}", "scip-java", "17", "Gradle"):
            self.assertIn(said, gap["detail"])
        self.play_success()
        newer = [{"tool": "java", "version": "21", "declared_in": f"lib/build.gradle.kts{field}"}]
        self.assertNotIn("gaps", self.index(tools={"": ["gradle"]}, toolchains=newer))

    def test_an_index_of_the_edited_pom_is_a_declared_second_attempt(self):
        """The build as declared gives no index (javapoet's Error Prone 2.3.1 on JDK 17); the second build, with
        the root pom's compiler plugin edited, gives one: the result names what was removed and why the build as
        declared gave none."""
        removed = ["<compilerId>javac-with-errorprone</compilerId>",
                   "<forceJavacCompilerUse>true</forceJavacCompilerUse>"]
        failure = ("[INFO] BUILD FAILURE\n[ERROR] /work/src/main/java/fx/Shapes.java:[18,15] cannot access "
                   "java.io.IOException\n[ERROR]   bad class file: /modules/java.base/java/io/IOException.class\n"
                   "[ERROR]     class file has wrong version 61.0, should be 53.0")
        self.play_success()
        self.play("prepare", files={f"{jvm.KEPT.lstrip('/')}/index.scip": self.fixture / "index.scip"},
                  text=log(("index", 1, failure), ("plain-javac", 0, "DAODAN_PATCHED " + json.dumps(removed)),
                           ("index", 0, "[INFO] BUILD SUCCESS")))
        result = self.index(tools={"": ["maven"]})
        self.assertTrue(result["indexes"])
        gap = next(gap for gap in result.get("gaps", ()) if gap["kind"] == "build_edited")
        self.assertEqual(gap["path"], ".")
        for said in (*removed, "class file has wrong version 61.0, should be 53.0"):
            self.assertIn(said, gap["detail"])

    def test_a_pom_level_the_image_s_javac_does_not_compile_is_raised_in_the_second_attempt(self):
        """javac 17 compiles no level under 7: a pom that states Java 5 or 6 gives no index as declared; the
        second build, of the poms with those levels raised to 8, gives one, and the result names each level
        raised and the level the build states, not the JDK the observer runs it on."""
        raised = ["pom.xml: <source>1.6</source> -> 8",
                  "core/pom.xml: <maven.compiler.target>1.5</maven.compiler.target> -> 8"]
        failure = "[ERROR] Source option 6 is no longer supported. Use 7 or later."
        self.play_success()
        self.play("prepare", files={f"{jvm.KEPT.lstrip('/')}/index.scip": self.fixture / "index.scip"},
                  text=log(("index", 1, failure),
                           ("plain-javac", 0, "\n".join("DAODAN_RAISED " + json.dumps(item) for item in raised)),
                           ("index", 0, "[INFO] BUILD SUCCESS")))
        stated = [{"tool": "java", "version": "1.6", "declared_in": "pom.xml#maven-compiler-plugin.source"}]
        result = self.index(tools={"": ["maven"]}, toolchains=stated)
        self.assertTrue(result["indexes"])
        gaps = {gap["kind"]: gap["detail"] for gap in result["gaps"]}
        for said in (*raised, "Source option 6 is no longer supported"):
            self.assertIn(said, gaps["build_edited"])
        self.assertNotIn("compiler plugin's", gaps["build_edited"])  # nothing was removed from it
        self.assertIn("the build states Java 6 ", gaps["jdk_unsupported"])
        script = (self.state / "scripts/prepare.sh").read_text(encoding="utf-8")
        self.assertNotIn("export DAODAN_RAISE=", script)  # Maven's second attempt edits the poms it reads

    def test_a_gradle_toolchain_scip_java_does_not_load_on_is_replaced_in_the_second_attempt(self):
        """scip-java's compiler plugin loads on no javac under 17: a Gradle build whose scripts state an older
        Java gets a second build with an init script, which replaces the toolchain by the JDK the build runs
        on and says so in Gradle's own output; a build that states none gets no second build."""
        said = 'DAODAN_RAISED "project :app: Java toolchain 8 -> 17"'
        self.serve_mise()  # the preparation installs JDK 8 for Gradle to find, as the build asks
        self.play_success()
        self.play("prepare", files={f"{jvm.KEPT.lstrip('/')}/index.scip": self.fixture / "index.scip"},
                  text=log(("index", 1, "> Compilation failed; see the compiler output below."),
                           ("index", 0, f"> Configure project :app\n{said}\n{said}\nBUILD SUCCESSFUL")))
        field = "build.gradle#java."
        stated = [{"tool": "java", "version": "8", "declared_in": f"app/{field}toolchain.languageVersion"},
                  {"tool": "java", "version": "1.6", "declared_in": f"lib/{field}sourceCompatibility"}]
        result = self.index(tools={"": ["gradle"]}, toolchains=stated)
        script = (self.state / "scripts/prepare.sh").read_text(encoding="utf-8")
        self.assertIn("export DAODAN_RAISE=all\n", script)
        self.assertIn("install java@8", script)
        self.assertNotIn("install java@6", script)  # a level names no JDK to find, and none that old is built
        self.assertTrue(result["indexes"])
        gap = next(gap for gap in result["gaps"] if gap["kind"] == "build_edited")
        self.assertEqual(gap["detail"].count("project :app: Java toolchain 8 -> 17"), 1)
        self.assertIn("Compilation failed", gap["detail"])
        self.play_success()
        newer = [{"tool": "java", "version": "21", "declared_in": "build.gradle#java.toolchain.languageVersion"}]
        self.index(tools={"": ["gradle"]}, toolchains=newer)
        self.assertNotIn("export DAODAN_RAISE=", (self.state / "scripts/prepare.sh").read_text(encoding="utf-8"))


class KotlinContainerTests(PreparationTests, EachBuildTests, FakeEngineTest):
    language = "kotlin"

    def test_the_analysis_api_session_runs_after_the_index_in_the_same_container(self):
        """KotlinAsk.kt and the pinned jars come as inputs; the execution, without network, compiles it there and
        runs one batch over the compile tasks, after their copy; its answers come back in the contract."""
        out = jvm.OUT.lstrip("/")
        self.play_success()  # the index and the compile tasks; the session's answers and steps beside them
        self.play("execute", files={f"{out}/kotlin-answers.jsonl": "{}\n"},
                  text=log(("configs", 0, ""), ("ask-compile", 0, ""), ("ask", 0, "kotlin-ask: 2 files"), peak=2**28))
        result = self.index()
        ask = self.arrived() / kotlin.ASK.lstrip("/")
        self.assertEqual((ask / "KotlinAsk.kt").read_bytes(), kotlin.SOURCE.read_bytes())
        self.assertEqual((ask / "runtime/tool-1.0.jar").read_bytes(), JAR)
        self.assertEqual((ask / "compiler/tool-1.0.jar").read_bytes(), JAR)
        execute = (self.state / "scripts/execute.sh").read_text(encoding="utf-8")
        self.assertLess(execute.index("step configs"), execute.index("K2JVMCompiler"))
        self.assertLess(execute.index("K2JVMCompiler"), execute.index("daodan.KotlinAskKt"))
        self.assertIn('--across "$OUT/kotlin-answers.jsonl"', execute)
        (answers, build), = result["answers"]
        self.assertEqual((Path(answers).read_text(encoding="utf-8"), build), ("{}\n", ""))
        self.assertEqual([run["step"] for run in result["runs"]][-2:], ["ask-compile", "ask"])

    def test_a_failed_session_is_a_gap_and_the_index_stays(self):
        self.play_success()
        self.play("execute", text=log(("configs", 0, ""), ("ask-compile", 0, ""), ("ask", 1, "OutOfMemoryError")))
        result = self.index()
        self.assertTrue(result["indexes"])
        self.assertEqual(result["answers"], [])
        [gap] = [gap for gap in result["gaps"] if gap["kind"] == "analysis_failed"]
        self.assertIn("OutOfMemoryError", gap["detail"])

    def test_a_session_cut_at_the_time_limit_keeps_the_index_and_nothing_half_written_is_read(self):
        """The shop's Kotlin index came back, and the limit came while the Analysis API was answering, before it began
        or while the compile tasks were copied. The index is read, half a line of answers and half of the tasks are
        not, and a gap says the limit."""
        out = jvm.OUT.lstrip("/")
        self.play_success()
        self.play("execute", files={f"{out}/kotlin-answers.jsonl": '{"kind": "ref", "fi'})
        for text, tasks in ((cut_log(("configs", 0, ""), ("ask-compile", 0, ""), begun="ask"), 1),
                            (cut_log(("configs", 0, ""), ("ask-compile", 0, "")), 1),
                            (cut_log(begun="configs"), 0)):
            with self.subTest(text=text):
                self.play("execute", text=text)
                with self.ending({**self.CUT, "cause": "execute: cut off at its time limit (600 s)"}):
                    result = self.index()
                self.assertNotIn("state", result)
                self.assertTrue(result["indexes"])
                self.assertEqual((len(result["configs"]), result["answers"]), (tasks, []))
                [gap] = result["gaps"]
                self.assertEqual(gap["kind"], "analysis_failed")
                self.assertIn("execute: cut off at its time limit (600 s)", gap["detail"])

    def test_gradle_runs_on_the_jdk_its_daemon_file_names_and_the_script_toolchains_are_installed_beside_it(self):
        """The daemon runs on the JDK `gradle-daemon-jvm.properties` names and compiles with the toolchains the scripts
        name, whatever their majors: the newest is no reason to run Gradle on it."""
        self.serve_mise()
        self.play_success()
        daemon_file = {**self.JETBRAINS_21, "declared_in": self.DAEMON}
        for daemon, toolchain in (("17", "21"), ("21", "25")):
            self.index(toolchains=[{**daemon_file, "version": daemon},
                                   {"tool": "java", "version": toolchain, "declared_in": self.JETBRAINS_21["declared_in"]}])
            script = (self.state / "scripts/prepare.sh").read_text(encoding="utf-8")
            self.assertIn(f" install java@jetbrains-{daemon} ", script, daemon)
            self.assertIn(f"\nDAODAN_JDK={daemon}\n", script, daemon)  # Gradle runs on it
            self.assertIn(f" install java@{toolchain} ", script, daemon)  # the toolchain, beside it
        self.index(toolchains=[{**daemon_file, "version": "17", "vendor": "ADOPTIUM"},
                               {"tool": "java", "version": "21", "declared_in": self.JETBRAINS_21["declared_in"]}])
        script = (self.state / "scripts/prepare.sh").read_text(encoding="utf-8")
        self.assertIn("\nDAODAN_JDK=17\n", script)  # the image's, which the daemon file names
        self.assertIn(" install java@21 ", script)

    def test_a_gradle_build_whose_java_task_does_not_load_the_plugin_is_built_once_more(self):
        """A Kotlin build with Java beside it on a toolchain under 17: the Java compile task fails as declared and
        no index is written; the second build, with the toolchain replaced, writes it, and the result says the
        edit, not a failed build."""
        said = 'DAODAN_RAISED "the root project: Java toolchain 8 -> 17"'
        self.serve_mise()
        self.play_success()
        self.play("prepare", files={f"{jvm.KEPT.lstrip('/')}/index.scip": self.fixture / "index.scip"},
                  text=log(("index", 1, "> Compilation failed; see the compiler output below."), ("index", 0, said)))
        stated = [{"tool": "java", "version": "8", "declared_in": "build.gradle.kts#kotlin.jvmToolchain"}]
        result = self.index(toolchains=stated)
        self.assertTrue(result["indexes"])
        self.assertEqual([gap["kind"] for gap in result["gaps"]], ["build_edited"])
        self.assertIn("the root project: Java toolchain 8 -> 17", result["gaps"][0]["detail"])
        self.assertIn("export DAODAN_RAISE=all\n", (self.state / "scripts/prepare.sh").read_text(encoding="utf-8"))

    def test_kotlin_only_in_the_build_s_own_scripts_starts_no_build(self):
        """Gradle scripts and buildSrc are the build's definition, which the pre-map reads through Gradle: no
        Kotlin compile task compiles them, so with no other Kotlin file nothing is built, and the state says why."""
        self.assertEqual(kotlin.READS, (".kt", ".kts"))
        result = self.index(files=["build.gradle.kts", "settings.gradle.kts", "libs/money/build.gradle.kts",
                                   "buildSrc/src/main/kotlin/inventory.java-conventions.gradle.kts",
                                   "tools/buildSrc/src/main/kotlin/Versions.kt"])
        self.assertEqual(result["state"], "unavailable")
        self.assertIn("build's own Kotlin", result["reason"])
        self.assertEqual(self.created(), [])
        self.play_success()
        self.assertTrue(self.index(files=["build.gradle.kts", "src/main/kotlin/fx/A.kt"])["indexes"])

    def test_gradle_reaches_only_the_jvm_registries(self):
        JavaContainerTests.test_preparation_reaches_only_the_registries_and_execution_no_network(self)

    def test_outputs_come_back_and_the_contract_is_returned(self):
        self.play_success()
        before = tree_digest(self.project)
        result = self.index()
        self.assertEqual(tree_digest(self.project), before)
        forward = self.work.resolve() / "build-0" / "index-forward.scip"
        self.assertEqual(result["indexes"], [[str(forward), ""]])
        self.assertEqual(result["written"], [[str(self.work.resolve() / "build-0" / "scip-java-0.scip"), ""]])
        (configs, prefix), = result["configs"]
        self.assertEqual(prefix, "")
        self.assertEqual(sorted(path.name for path in Path(configs).iterdir()),
                         sorted(path.name for path in (self.fixture / "kotlin-configs").iterdir()))
        index_run = result["runs"][0]
        self.assertEqual((index_run["step"], index_run["reverse_relationships_dropped"], index_run["index"]),
                         ("index", 0, str(forward)))
        self.assertEqual(self.created()[0].count("dl.google.com"), 1)
        execute = (self.state / "scripts/execute.sh").read_text(encoding="utf-8")
        self.assertIn("kotlin-configs", execute)

    def test_the_gradle_wrapper_distribution_comes_with_the_checksum_gradle_publishes(self):
        url = f"{jvm.GRADLE_SITE}gradle-7.test-bin.zip"
        self.served.update({url: b"the wrapper's gradle", url + ".sha256": digest(b"the wrapper's gradle").encode()})
        self.wrapper("gradle/wrapper/gradle-wrapper.properties", url.replace(":", "\\:"))
        self.play_success()
        result = self.index()
        self.assertTrue(result["indexes"], result)
        self.assertEqual((self.arrived() / jvm.TOOLS.lstrip("/") / "gradle-7.test-bin.zip").read_bytes(),
                         b"the wrapper's gradle")
        self.assertNotIn(GRADLE_URL, self.asked)

    def test_a_build_without_an_index_is_failed(self):
        self.play("prepare", text=log(("index", 1, "FAILURE: Build failed with an exception.")), code=1)
        result = self.index()
        self.assertEqual(result["state"], "failed")
        self.assertIn("Build failed with an exception", result["reason"])


    def test_the_contract_feeds_the_graph_and_its_expected_ends_hold(self):
        self.play_success()
        check_fixture(self, self.language, self.index())


def check_fixture(test: unittest.TestCase, name: str, result: dict) -> None:
    """The fixture rebuilt from the contract's index (and compile tasks): every case of its `expected.json`."""
    scratch = Path(tempfile.mkdtemp(prefix="daodan-jvm-graph-"))
    test.addCleanup(shutil.rmtree, scratch, ignore_errors=True)
    source = scratch / name
    shutil.copytree(FIXTURES / name, source)
    (path, prefix), = result["indexes"]
    test.assertEqual(prefix, "")
    shutil.copyfile(path, source / "index.scip")
    if name == "kotlin":
        shutil.rmtree(source / "kotlin-configs")
        (configs, _prefix), = result["configs"]
        shutil.copytree(configs, source / "kotlin-configs")
    manifest = scratch / "manifest.sqlite"
    done = subprocess.run([sys.executable, "-B", "-m", "daodan.core.snapshot", "write", str(source), "--out", str(manifest),
                           "--no-engine", "--no-index", "--no-modules"], cwd=SCRIPTS.parents[1], capture_output=True, text=True,
                          timeout=300)
    test.assertEqual(done.returncode, 0, done.stderr)
    built = {name: graph_tests._built(name, source, manifest)}
    for case in sorted(graph_tests.CASES[name]):
        if (name, case) in graph_tests.KNOWN:
            continue
        with test.subTest(case=case):
            graph_tests.test_fixture_case(built, name, case)


SMOKE = os.environ.get("DAODAN_JVM_SMOKE") == "1"
HOST_MEMORY = 2 * 2**30  # free memory the host keeps beside a container at its limit
HOST_DISK = 3 * 2**30  # free on the system disk after the run
ADDED_AT_MOST = 2 * 2**30  # the image (0.4 GB), the proxy image, the tools, the layer the engine keeps
MEMORY = {"java": 2 * 2**30, "kotlin": 4 * 2**30}  # the container's limit for each fixture


def free_commit() -> int | None:
    """Bytes the system can still commit (Windows), or None."""
    if os.name != "nt":
        return None
    import ctypes

    class Status(ctypes.Structure):
        _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong), ("total", ctypes.c_ulonglong),
                    ("available", ctypes.c_ulonglong), ("page_total", ctypes.c_ulonglong),
                    ("page_free", ctypes.c_ulonglong), ("virtual_total", ctypes.c_ulonglong),
                    ("virtual_free", ctypes.c_ulonglong), ("extended", ctypes.c_ulonglong)]

    status = Status()
    status.length = ctypes.sizeof(Status)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status))
    return status.page_free


def engine_state(engine) -> dict:
    """What the engine holds, for the report: its images, its containers and its disk use."""
    def listed(*args: str) -> list[str]:
        return [line for line in container.cli(engine, *args).stdout.decode("utf-8", "replace").split("\n") if line]
    return {"images": listed("image", "ls", "--format", "{{.Repository}}@{{.ID}} {{.Size}}"),
            "containers": listed("ps", "-a", "--format", "{{.Names}}"),
            "df": listed("system", "df", "--format", "{{.Type}} {{.Size}} {{.Reclaimable}}")}


@unittest.skipUnless(SMOKE, "set DAODAN_JVM_SMOKE=1 to index the fixtures in a real container")
class RealContainerSmokeTest(unittest.TestCase):
    def test_java_fixture_in_one_container(self):
        self.index_fixture("java")

    def test_java_fixture_with_a_maven_wrapper_made_on_windows(self):
        """The wrapper as a Windows checkout leaves it: CRLF and no executable bit on disk, `.mvn/` tracked by Git.
        Run as written it would fail; the build passes only if the container calls the Maven Daodan brought."""
        self.index_fixture("java", wrapper=True)

    def test_java_under_a_root_pom_that_aggregates_without_being_the_parent(self):
        """Bank of Anthos (T0.B.2): the root pom lists the modules and is no module's parent, so Maven builds it
        last and its `clean` deletes target/scip-targetroot after the modules wrote it. The index is written all
        the same, with the module's documents: the targetroot is outside target/ (`jvm.SCIP_INDEX`)."""
        engine = self.engine()
        scratch = Path(tempfile.mkdtemp(prefix="daodan-jvm-smoke-"))
        self.addCleanup(shutil.rmtree, scratch, ignore_errors=True)
        project = scratch / "project" / "aggregator"
        shutil.copytree(FIXTURES / "java", project / "app", ignore=lambda folder, names: [
            name for name in names if name in OWN])
        (project / "pom.xml").write_text(
            '<project xmlns="http://maven.apache.org/POM/4.0.0">\n  <modelVersion>4.0.0</modelVersion>\n'
            "  <groupId>fx</groupId>\n  <artifactId>aggregator</artifactId>\n  <version>1.0</version>\n"
            "  <packaging>pom</packaging>\n  <modules>\n    <module>app</module>\n  </modules>\n</project>\n",
            encoding="utf-8")
        given = java.structure(pre_map(project, scratch / "snapshot"))
        self.assertEqual(given["roots"], {""})
        result = java.index(project, scratch / "work", engine=engine, memory=MEMORY["java"], **given)
        print(json.dumps({"state": result.get("state"), "reason": result.get("reason"),
                          "runs": [{key: run.get(key) for key in ("phase", "step", "returncode")}
                                   for run in result["runs"]]}, indent=1))
        self.assertTrue(result["indexes"], result.get("reason"))
        index = code_graph.Index(project)
        for path, prefix in result["indexes"]:
            index.load(Path(path), prefix)
        self.assertIn("app/src/main/java/fx/Use.java", index.documents)

    def test_kotlin_fixture_in_one_container(self):
        """No wrapper: the Gradle Daodan pins, downloaded and checked on the host, builds the fixture."""
        self.index_fixture("kotlin")

    def test_a_wrapper_naming_another_site_starts_no_container(self):
        engine = self.engine()
        held = engine_state(engine)
        scratch = Path(tempfile.mkdtemp(prefix="daodan-jvm-smoke-"))
        self.addCleanup(shutil.rmtree, scratch, ignore_errors=True)
        project = self.fixture(scratch, "kotlin")
        (project / "gradle/wrapper").mkdir(parents=True)
        (project / "gradle/wrapper/gradle-wrapper.properties").write_text(
            "distributionUrl=https\\://downloads.example.com/gradle-9.9.1-bin.zip\n", encoding="utf-8")
        asked = []
        real_open = resolve_edges.open_url

        def spy(url, timeout):
            asked.append(url)
            return real_open(url, timeout)

        with mock.patch.object(resolve_edges, "open_url", spy), mock.patch.object(engine_tools, "open_url", spy):
            result = kotlin.index(project, scratch / "work", roots={""}, engine=engine, memory=MEMORY["kotlin"])
        print(json.dumps({"state": result.get("state"), "reason": result.get("reason"), "asked": asked}, indent=1))
        self.assertEqual(result["state"], "unavailable")
        self.assertIn("downloads.example.com", result["reason"])
        self.assertFalse(any("example.com" in url for url in asked))
        self.assertEqual(engine_state(engine)["containers"], held["containers"])

    def engine(self):
        try:
            return container.find_engine()
        except container.Gap as gap:
            self.skipTest(f"no engine: {gap.cause}")

    @staticmethod
    def fixture(scratch: Path, language: str) -> Path:
        project = scratch / "project" / language
        shutil.copytree(FIXTURES / language, project, ignore=lambda folder, names: [
            name for name in names if name in OWN or name == "kotlin-configs"])
        return project

    def index_fixture(self, language: str, *, wrapper: bool = False):
        from test_codebase_map_container import user_settings
        memory = MEMORY[language]
        free, commit = container.free_memory(), free_commit()
        if free is not None and free < memory + HOST_MEMORY or commit is not None and commit < memory + HOST_MEMORY:
            self.skipTest(f"{(free or 0) / 2**30:.1f} GB physical and {(commit or 0) / 2**30:.1f} GB commit free, "
                          f"under the container's {memory / 2**30:.0f} GB plus {HOST_MEMORY / 2**30:.0f} GB")
        system = Path(os.environ.get("SystemDrive", "C:") + "\\") if os.name == "nt" else Path("/")
        disk = shutil.disk_usage(system).free
        if disk - ADDED_AT_MOST < HOST_DISK:
            self.skipTest(f"{disk / 2**30:.1f} GB free on {system}: the run could leave under 3 GB")
        before = user_settings()
        engine = self.engine()
        held = engine_state(engine)
        scratch = Path(tempfile.mkdtemp(prefix="daodan-jvm-smoke-"))
        self.addCleanup(shutil.rmtree, scratch, ignore_errors=True)
        project = self.fixture(scratch, language)
        if wrapper:
            url = f"{jvm.MAVEN_SITE}{jvm.MAVEN[0]}/apache-maven-{jvm.MAVEN[0]}-bin.zip"
            (project / ".mvn/wrapper").mkdir(parents=True)
            (project / ".mvn/wrapper/maven-wrapper.properties").write_bytes(
                f"distributionUrl={url}\r\ndistributionSha256Sum={jvm.MAVEN[1]}\r\n".encode())
            (project / "mvnw").write_bytes(b"#!/bin/sh\r\necho 'the project wrapper ran' >&2\r\nexit 3\r\n")
            git = shutil.which("git")
            if not git:
                self.skipTest("git is needed for a tracked `.mvn/`")
            for args in (["init", "-q"], ["add", "."]):
                subprocess.run([git, "-C", str(project), *args], check=True, capture_output=True)
        module = java if language == "java" else kotlin
        given = module.structure(pre_map(project, scratch / "snapshot"))  # what the stage hands the indexer
        self.assertEqual(given["roots"], {""})  # with the toolchains the pre-map states, for the preparation
        before_project = tree_digest(project)
        started = time.monotonic()
        result = module.index(project, scratch / "work", engine=engine, memory=memory, **given)
        after, engine_after = user_settings(), engine_state(engine)
        build = scratch / "work" / "build-0"
        records = [json.loads(row) for row in (build / "container" / container.RECORD_NAME).read_text(
            encoding="utf-8").splitlines()]
        tools = {name: str(path) for name, path in jvm.tools(project).items() if name.startswith(jvm.TOOLS)}
        print(json.dumps({"engine": engine.name, "language": language, "wrapper": wrapper,
                          "seconds": round(time.monotonic() - started, 1), "indexer": result["indexer"],
                          "state": result.get("state"), "reason": result.get("reason"),
                          "runs": [{key: run.get(key) for key in ("phase", "step", "returncode", "seconds", "peak_mb")}
                                   for run in result["runs"]],
                          "copies": [record.get("copy") for record in records],
                          "tools": {name: [path, jvm.sha256(Path(path))] for name, path in tools.items()},
                          "engine before": held, "engine after": engine_after,
                          "system disk free GB": [round(disk / 2**30, 2),
                                                  round(shutil.disk_usage(system).free / 2**30, 2)],
                          "settings unchanged": after == before}, indent=1))
        prepared = ""
        for phase in ("prepare", "execute"):
            log = build / "container" / f"{phase}.log"
            if log.is_file():
                text = log.read_text(encoding="utf-8", errors="replace")
                prepared = text if phase == "prepare" else prepared
                print(f"--- {phase}.log tail\n" + "\n".join(text.splitlines()[-40:]))
        self.assertTrue(result["indexes"], result.get("reason"))
        self.assertEqual(tree_digest(project), before_project)
        self.assertEqual(after, before)
        self.assertEqual(engine_after, held)  # no image, layer, volume or container left by the run
        self.assertEqual([(record["phase"], record["network"].startswith("daodan-net-")) for record in records],
                         [("prepare", True), ("execute", True)])  # both behind the proxy (T1.F.3)
        self.assertNotRegex(prepared, r"Downloading https://services\.gradle\.org|apache-maven/[\d.]+/apache-maven")
        if wrapper:
            self.assertNotIn("the project wrapper ran", prepared)
            files = [path for path in project.rglob("*") if path.is_file() and ".git" not in path.parts]
            self.assertEqual(records[0]["copy"]["files"], len(files))  # `.mvn/` included: Git tracks it
        check_fixture(self, language, result)


def test_the_builds_of_a_checkout_share_the_analyzers_time(tmp_path):
    """Three Gradle builds and one that never ends: each has an equal part of what is left, and the time a quick one
    leaves goes to those after it."""
    clock = container.StageTime(900)
    token = container.STAGE_TIME.set(clock)
    allowed = []

    def one(folder, _work, _tool):
        allowed.append(clock.allow(3600))
        clock.add("gradle", {"a": 100, "b": 400}.get(folder.name, 0), "done")
        return {"indexes": [["index.scip", ""]]}
    try:
        jvm.builds(tmp_path, tmp_path / "work", ["c", "a", "b"], one)
    finally:
        container.STAGE_TIME.reset(token)
    assert allowed == [300, 400, 400]


if __name__ == "__main__":
    unittest.main()


def test_a_maven_build_gets_its_kotlin_from_the_analysis_indexer():
    """scip-java indexes Kotlin only under Gradle (its getting-started table: Maven, Kotlin no). Under Maven the
    preparation runs the Kotlin Analysis API indexer scip-java ships on each module's Kotlin files, with the
    module's classpath, into the build's targetroot, writes the compile task `tasks` reads, and aggregates."""
    maven, gradle = kotlin.PREPARE.split("\nelse\n")
    condition = maven.split("; then\n", 1)[0]
    assert "pom.xml" in condition and "build.gradle" in condition and "DAODAN_TOOL" in condition
    assert 'maven_kotlin "$OUT/kotlin-configs"' in maven and 'aggregate --output "$OUT/index.scip"' in maven
    for needed in ("dependency:build-classpath", "org.scip_code.scip_java.kotlin_analysis.MainKt",
                   '--targetroot "$targetroot"', '"$configs/maven-$name.txt"'):
        assert needed in jvm.MAVEN_KOTLIN, needed
    assert "maven_kotlin" not in gradle and "scip_index" in gradle


BASH = shutil.which("bash") if os.name != "nt" else None


def _phase(tmp_path: Path, body: str, tool: str, index_code: int, files=("pom.xml", "build.gradle.kts"),
           aggregate_code: int = 0):
    """`body` run by bash in a folder holding `files`, with the head's names stubbed: what it hands scip-java,
    `java` and `maven_kotlin` is recorded; scip-java's `index` exits `index_code`, writing an index when it succeeds,
    and its `aggregate` exits `aggregate_code` after it wrote its own. The phase's temporary folder is the test's own
    (`$TMPDIR`)."""
    work, out, calls, temporary = tmp_path / "work", tmp_path / "out", tmp_path / "calls", tmp_path / "tmp"
    work.mkdir(parents=True)
    out.mkdir()
    temporary.mkdir()
    for name in files:
        (work / name).write_text("", encoding="utf-8")
    scip = tmp_path / "scip-java"
    scip.write_text(f'#!/bin/sh\necho "scip-java $*" >> {calls}\n'
                    + f'[ "$1" = aggregate ] && {{ echo aggregate > "$3"; exit {aggregate_code}; }}\n'
                    + ('echo index > "$3"\n' if not index_code else "") + f"exit {index_code}\n",
                    encoding="utf-8")
    scip.chmod(0o755)
    head = (f"DAODAN_TOOL={tool}\nOUT={out}\nWORK={work}\nTMPDIR={temporary}\nSCIP_JAVA={scip}\n"
            f"MAVEN_TARGETROOT={work}/.daodan-scip-targetroot\n"
            f"step() {{ shift; \"$@\"; }}\n{jvm.SCIP_INDEX}"
            f"java() {{ echo java >> {calls}; return 1; }}\nmaven_kotlin() {{ echo maven_kotlin >> {calls}; }}\n")
    code = subprocess.run([BASH, "-c", head + body], cwd=work).returncode
    said = calls.read_text(encoding="utf-8") if calls.is_file() else ""
    return code, said.replace(str(out), "$OUT").replace(str(temporary), "$TMPDIR").replace(str(work), "$WORK") \
        .splitlines()


# What a Maven build hands scip-java: a targetroot outside target/, which the root pom's `clean` deletes when it
# aggregates the modules without being their parent (`jvm.SCIP_INDEX`).
MAVEN_INDEX = "scip-java index --output $OUT/index.scip --build-tool=maven --targetroot $WORK/.daodan-scip-targetroot"
# What a Gradle build hands scip-java: its own tasks, with Daodan's init script.
GRADLE_INDEX = ("scip-java index --output $OUT/index.scip --build-tool=gradle -- clean scipPrintDependencies "
                "scipCompileAll{} --init-script $TMPDIR/daodan-scip.gradle")


@unittest.skipUnless(BASH, "the phase scripts are bash, run in the Linux container")
def test_each_build_tool_of_a_folder_runs_only_its_own_steps(tmp_path):
    """In a folder Gradle and Maven both build, scip-java runs the build it is told; only Maven's patches the
    root pom's compiler plugin when it gives no index, and only Maven's indexes the modules' Kotlin itself."""
    assert _phase(tmp_path / "1", java.PREPARE, "gradle", 1) == (1, [GRADLE_INDEX.format("")])
    assert _phase(tmp_path / "2", java.PREPARE, "maven", 1) == (
        1, [MAVEN_INDEX, "java"])
    assert _phase(tmp_path / "3", java.PREPARE, "gradle", 0)[1] == [GRADLE_INDEX.format("")]
    assert "maven_kotlin" in _phase(tmp_path / "4", java.PREPARE, "maven", 0)[1]
    assert _phase(tmp_path / "5", kotlin.PREPARE, "gradle", 0)[1] == [GRADLE_INDEX.format("")]
    assert "maven_kotlin" in _phase(tmp_path / "6", kotlin.PREPARE, "maven", 0)[1]
    assert "maven_kotlin" in _phase(tmp_path / "7", kotlin.PREPARE, "", 0, files=("pom.xml",))[1]  # as before


@unittest.skipUnless(BASH, "the phase scripts are bash, run in the Linux container")
def test_an_android_gradle_build_also_compiles_its_debug_variants(tmp_path):
    """scip-java's Gradle plugin puts no Android task in scipCompileAll (it attaches its javac plugin to every
    JavaCompile task of an Android project and dumps every KotlinCompile's configuration): with the Android SDK
    of the preparation, the build also runs each project's debug variant compiles, main and unit tests."""
    for module in (java, kotlin):
        android, plain = tmp_path / module.__name__ / "android", tmp_path / module.__name__ / "plain"
        assert _phase(android, "ANDROID_HOME=/sdk\n" + module.PREPARE, "gradle", 0, files=("build.gradle.kts",))[1] \
            == [GRADLE_INDEX.format(" daodanAndroidCompile")]
        assert _phase(plain, module.PREPARE, "gradle", 0, files=("build.gradle.kts",))[1] == [GRADLE_INDEX.format("")]
        script = (android / "tmp/daodan-scip.gradle").read_text(encoding="utf-8")
        assert script == jvm.SCIP_GRADLE + jvm.ANDROID_GRADLE
        assert (plain / "tmp/daodan-scip.gradle").read_text(encoding="utf-8") == jvm.SCIP_GRADLE
    assert "daodanAndroidCompile" in jvm.ANDROID_GRADLE and r"compile\w*Debug(UnitTest)?Sources" in jvm.ANDROID_GRADLE


@unittest.skipUnless(BASH, "the phase scripts are bash, run in the Linux container")
def test_a_maven_build_hands_scip_java_no_gradle_init_script(tmp_path):
    assert _phase(tmp_path, java.PREPARE, "maven", 0, files=("pom.xml",))[1][0] == MAVEN_INDEX
    assert not (tmp_path / "tmp/daodan-scip.gradle").exists()


class ScipInitTest(unittest.TestCase):
    """Daodan's init script on a real Gradle (`jvm.GRADLE`, the one Daodan brings), over a build whose projects ask
    for compile tasks as scip-java 0.14.2's Gradle plugin does: by name, in `scipCompileAll`, created after the
    project is evaluated (ScipGradlePlugin.java, `triggers`). kotlinconf's app/adminApp is Kotlin Multiplatform with
    only a JavaScript target, so it has no compileKotlinJvm, the name the plugin gives every such project."""

    @classmethod
    def setUpClass(cls):
        if os.name != "posix" or not shutil.which("java"):
            raise unittest.SkipTest("no JDK on the PATH, or not a POSIX system: Gradle runs on a JDK, from its script")
        from daodan.core.resolve_edges import shared_engine_dir
        name = f"gradle-{jvm.GRADLE[0]}-bin.zip"
        try:
            archive = jvm.fetched(f"{jvm.GRADLE_SITE}{name}", shared_engine_dir("gradle") / name, jvm.GRADLE[1])
        except container.Gap as gap:
            raise unittest.SkipTest(f"{name} could not be downloaded and verified: {gap}")
        cls.scratch = Path(tempfile.mkdtemp(prefix="daodan-scip-init-"))
        cls.addClassCleanup(shutil.rmtree, cls.scratch, ignore_errors=True)
        import zipfile
        with zipfile.ZipFile(archive) as unpacked:
            unpacked.extractall(cls.scratch / "dist")
        cls.gradle = cls.scratch / "dist" / f"gradle-{jvm.GRADLE[0]}" / "bin" / "gradle"
        cls.gradle.chmod(0o755)
        build = cls.scratch / "build"
        for rel, text in {
                "settings.gradle": "rootProject.name = 'k'\ninclude 'web', 'shared'\n",
                "build.gradle": ("subprojects {\n    afterEvaluate { project ->\n"
                                 "        project.tasks.create('scipCompileAll')"
                                 ".dependsOn(['compileKotlinJvm', 'compileTestKotlinJvm'])\n    }\n}\n"),
                "shared/build.gradle": ("tasks.register('compileKotlinJvm') { doLast { println 'compiled shared' } }\n"
                                        "tasks.register('compileTestKotlinJvm') { doLast { println 'compiled its tests' } }\n"),
                "web/build.gradle": ""}.items():
            (build / rel).parent.mkdir(parents=True, exist_ok=True)
            (build / rel).write_text(text, encoding="utf-8")
        (cls.scratch / "daodan-scip.gradle").write_text(jvm.SCIP_GRADLE, encoding="utf-8")
        cls.build = build

    def run_gradle(self, *extra: str) -> subprocess.CompletedProcess:
        environment = {**os.environ, "GRADLE_USER_HOME": str(self.scratch / "home")}
        return subprocess.run([str(self.gradle), "--no-daemon", "--offline", "--console=plain", *extra,
                               "scipCompileAll"], cwd=self.build, env=environment, capture_output=True, text=True,
                              timeout=600)

    def test_a_project_without_the_compile_task_stops_the_build_as_scip_java_s_plugin_leaves_it(self):
        ran = self.run_gradle()
        self.assertNotEqual(ran.returncode, 0)
        self.assertIn("Task with name 'compileKotlinJvm' not found in project ':web'", ran.stdout + ran.stderr)

    def test_each_project_s_scip_compile_all_asks_only_for_the_compile_tasks_the_project_has(self):
        ran = self.run_gradle("--init-script", str(self.scratch / "daodan-scip.gradle"))
        self.assertEqual(ran.returncode, 0, ran.stdout[-2000:] + ran.stderr[-2000:])
        self.assertIn("compiled shared", ran.stdout)
        self.assertIn("compiled its tests", ran.stdout)


def test_the_jdk_is_in_place_before_the_preparation_s_toolchains_and_the_head_in_both_phases():
    """The preparation's setup unpacks the Android SDK with the JDK's `jar`, the head checks the JDK's `java`."""
    prepare, execute = jvm.script("prepare", "BODY", setup="SETUP\n"), jvm.script("execute", "BODY")
    assert prepare.index(preparation.UNPACK_JDK) < prepare.index("SETUP") < prepare.index(jvm.HEAD)
    assert execute.index(preparation.UNPACK_JDK) < execute.index(jvm.HEAD)


def test_the_locale_is_the_one_the_base_s_libc_carries():
    """Debian's slim image holds no locale but C.UTF-8, built into glibc: with an absent one Java 17 reads file
    names and sources as ASCII."""
    assert "export LANG=C.UTF-8 LC_ALL=C.UTF-8\n" in jvm.HEAD
    assert "en_US" not in jvm.HEAD


@unittest.skipUnless(BASH, "the phase scripts are bash, run in the Linux container")
def test_the_jdk_archive_is_unpacked_once_into_the_state_volume_where_the_scripts_look(tmp_path):
    state, opt = tmp_path / "state", tmp_path / "opt"
    archive = tmp_path / "jdk.tar.gz"
    with tarfile.open(archive, "w:gz") as bundle:
        data = b"#!/bin/sh\necho 'openjdk version \"17.0.21\"' >&2\n"
        entry = tarfile.TarInfo("jdk-17.0.21+9/bin/java")
        entry.size, entry.mode = len(data), 0o755
        bundle.addfile(entry, io.BytesIO(data))
    (state / "in").mkdir(parents=True)
    shutil.copyfile(archive, state / "in" / Path(preparation.JDK_IN).name)
    snippet = preparation.UNPACK_JDK.replace(preparation.STATE, str(state))
    for _ in range(2):  # the execution finds it unpacked
        ran = subprocess.run([BASH, "-c", snippet], capture_output=True, text=True)
        assert ran.returncode == 0, ran.stderr
    java = state / "jdk" / "bin" / "java"
    assert java.is_file() and os.access(java, os.X_OK)
    assert not opt.exists()  # nothing out of the state volume
    assert not (state / "in" / Path(preparation.JDK_IN).name).exists()


@unittest.skipUnless(BASH, "the phase scripts are bash, run in the Linux container")
def test_the_head_works_in_the_build_s_folder_of_the_checkout(tmp_path):
    work = tmp_path / "checkout"
    (work / "src/fraud").mkdir(parents=True)
    head = jvm.HEAD[jvm.HEAD.index("WORK="):jvm.HEAD.index("step() {")]
    ran = subprocess.run([BASH, "-c", f"PHASE_OUT={tmp_path / 'out'}\nHOME={tmp_path}\nDAODAN_WORK={work}\n"
                          f"DAODAN_ROOT=src/fraud\n{head.replace('/app/scip-java/bin', str(tmp_path / 'bin'))}"
                          'echo "$WORK $PWD"\n'], capture_output=True, text=True)
    assert ran.stdout.split() == [str(work / "src/fraud")] * 2, ran.stderr


@unittest.skipUnless(BASH, "the phase scripts are bash, run in the Linux container")
def test_the_head_takes_the_jdk_it_picked_as_that_jdk_names_itself(tmp_path):
    """JDK 8 says `1.8.0_N` where a later one says `N`: the head's check takes both for the JDK it picked."""
    check = jvm.HEAD[jvm.HEAD.index('if ! "$JAVA_HOME/bin/java"'):]
    check = check[:check.index("\nfi\n") + 4]
    java = tmp_path / "bin" / "java"
    java.parent.mkdir()
    for said, jdk, code in (('openjdk version "1.8.0_472"', 8, 0), ('openjdk version "17.0.21" 2026-10-21', 17, 0),
                            ('openjdk version "1.8.0_472"', 17, 70), ('openjdk version "11.0.2"', 1, 70)):
        java.write_text(f"#!/bin/sh\necho '{said}' >&2\n", encoding="utf-8")
        java.chmod(0o755)
        ran = subprocess.run([BASH, "-c", f'JAVA_HOME={tmp_path}\nJDK={jdk}\nstep() {{ shift; "$@"; }}\n{check}'],
                             capture_output=True)
        assert ran.returncode == code, (said, jdk, ran.stdout)


@unittest.skipUnless(BASH, "the phase scripts are bash, run in the Linux container")
def test_the_head_runs_on_the_jdk_it_was_given_and_hands_gradle_every_jdk_there(tmp_path):
    """Of the JDKs the preparation installed, the build runs on the one it was given (`DAODAN_JDK`); Gradle finds
    a toolchain among all of them and the image's (`org.gradle.java.installations.paths`) and downloads none."""
    tools, home = tmp_path / "tools", tmp_path / "home"
    for name, said in (("11.0.29+7", "11.0.29"), ("21.0.9+10", "21.0.9"), ("8.0.512+9", "1.8.0_512")):
        java = tools / "mise/installs/java" / name / "bin/java"
        java.parent.mkdir(parents=True)
        java.write_text(f"#!/bin/sh\necho 'openjdk version \"{said}\"' >&2\n", encoding="utf-8")
        java.chmod(0o755)
    head = jvm.HEAD[jvm.HEAD.index("JDK=17\n"):jvm.HEAD.index("# The options scip-java")]
    gradle = jvm.HEAD[jvm.HEAD.index('export GRADLE_USER_HOME'):]
    script = (f"DAODAN_JDK=21\nHOME={home}\nstep() {{ shift; \"$@\"; }}\n{head}{gradle}"
              'echo "$JAVA_HOME $JDK"\n').replace("/daodan/state/tools", str(tools))
    ran = subprocess.run([BASH, "-c", script], capture_output=True, text=True, env={"PATH": os.environ["PATH"],
                                                                                     "JAVA_HOME": str(tools / "x")})
    installs = tools / "mise/installs/java"
    assert ran.stdout.split()[-2:] == [str(installs / "21.0.9+10"), "21"], ran.stdout + ran.stderr
    written = jvm.properties(home / ".gradle/gradle.properties")[0]
    assert written["org.gradle.java.installations.paths"].split(",") == [
        "/daodan/state/jdk", *(str(installs / name) for name in ("11.0.29+7", "21.0.9+10", "8.0.512+9"))]
    assert written["org.gradle.java.installations.auto-download"] == "false"
    # a Kotlin plugin older than the JDK compiles for an older JVM than Java does, and the build goes on
    assert written["kotlin.jvm.target.validation.mode"] == "warning"


@unittest.skipUnless(BASH, "the phase scripts are bash, run in the Linux container")
def test_a_root_only_settings_gradle_kts_declares_gets_the_wrapper_scip_java_looks_for(tmp_path):
    """scip-java finds a Gradle build by settings.gradle, gradlew, build.gradle or build.gradle.kts, never by
    settings.gradle.kts alone (a composite build's root): there the preparation writes the wrapper, which only
    calls the Gradle Daodan brought."""
    tools, work = tmp_path / "tools", tmp_path / "work"
    gradle = tools / "gradle-0.test" / "gradle-0.test" / "bin" / "gradle"
    gradle.parent.mkdir(parents=True)
    gradle.write_text("#!/bin/sh\n", encoding="utf-8")
    work.mkdir()
    (work / "settings.gradle.kts").write_text('rootProject.name = "x"\n', encoding="utf-8")
    loop = jvm.PREPARE[jvm.PREPARE.index("for tool in"):jvm.PREPARE.index("export PATH")]
    subprocess.run([BASH, "-c", loop.replace("/daodan/state/tools", str(tools))], cwd=work, check=True)
    assert f'exec {gradle} "$@"' in (work / "gradlew").read_text(encoding="utf-8")
    assert os.access(work / "gradlew", os.X_OK)


def test_a_kotlin_file_no_compile_task_lists_says_so_for_any_build():
    reasons = kotlin.missing(None, ["src/main/kotlin/a/A.kt", "build.gradle.kts", "buildSrc/src/main/kotlin/B.kt"])
    assert reasons["src/main/kotlin/a/A.kt"] == "no Kotlin compile task of the build lists it"
    assert "Gradle script" in reasons["build.gradle.kts"] and "buildSrc" in reasons["buildSrc/src/main/kotlin/B.kt"]


def test_under_maven_the_kotlin_files_are_those_in_the_source_folders_the_pre_map_states():
    """What Maven compiles comes from Maven's own model, through the pre-map: the analyzer looks for no folder."""
    record = {"units": [
        {"kind": "maven-module", "root": ".", "name": "g:shop", "source_roots": []},
        {"kind": "maven-module", "root": "core", "name": "g:core", "source_roots": ["core/src/main/kotlin", "core/src/main/java"]},
        {"kind": "gradle-project", "root": "tools/gen", "name": "gen", "source_roots": ["tools/gen/src"]}], "workspace": []}
    given = kotlin.structure(record)
    assert given["modules"] == [["", []], ["core", ["core/src/main/kotlin", "core/src/main/java"]]]
    script = jvm.modules_line(given["modules"], "") + jvm.MAVEN_KOTLIN
    assert "DAODAN_MODULES='.\t\ncore\tcore/src/main/kotlin:core/src/main/java'\n" in script
    assert "find \"$WORK\" -name pom.xml" not in script and '"$WORK/$root"' in script
    nested = jvm.modules_line([["svc/api", ["svc/api/src/main/kotlin"]], ["other", ["other/src"]]], "svc")
    assert "DAODAN_MODULES='api\tapi/src/main/kotlin'\n" in nested  # relative to the build's folder, its own modules


def test_java_execution_reads_the_targetroot_and_the_classes_of_the_build_that_ran():
    """Maven writes its targetroot where Daodan tells scip-java, Gradle under `build/`: the forward aggregation
    reads whichever the build made, and `javap` the classes of every module."""
    assert "MAVEN_TARGETROOT=" in jvm.HEAD and '--targetroot "$MAVEN_TARGETROOT"' in jvm.SCIP_INDEX
    assert "$MAVEN_TARGETROOT" in java.EXECUTE and "build/scip-targetroot" in java.EXECUTE
    assert '"$MAVEN_TARGETROOT"' in java.PREPARE and '"$MAVEN_TARGETROOT"' in kotlin.PREPARE
    assert 'targetroot="$MAVEN_TARGETROOT"' in jvm.MAVEN_KOTLIN
    assert "*/target/*classes/*" in java.EXECUTE and "*/build/classes/*" in java.EXECUTE


def test_without_an_equal_forward_index_the_contract_declares_the_inverse_implementations(tmp_path):
    """The default index writes each implementation both ways: read without its forward copy, a call on a
    method also reaches its parent and siblings. That is a gap of the contract, never silent."""
    out, work = tmp_path / "out", tmp_path / "work"
    out.mkdir()
    work.mkdir()
    (out / "index.scip").write_bytes(b"x")
    part = java.finish(tmp_path, work, {"state": "done"}, [{"step": "aggregate", "returncode": 1, "seconds": 1.0}], out)
    assert part["indexes"] == [[str(work / "index.scip"), ""]]
    [gap] = part["gaps"]
    assert gap["kind"] == "implementations_both_ways" and "aggregate" in gap["detail"]


def test_a_maven_build_whose_kotlin_did_not_join_the_index_keeps_its_java_and_says_so(tmp_path):
    """scip-java indexes the shop's Java, and the step that adds the Kotlin of its modules fails: the Java index is read
    and the gap keeps the language partial, as a call to a Kotlin member ends nowhere."""
    out, work = tmp_path / "out", tmp_path / "work"
    out.mkdir()
    work.mkdir()
    (out / "index.scip").write_bytes(b"x")
    for failed in ("kotlin", "aggregate-kotlin"):
        runs = [{"step": "index", "returncode": 0, "seconds": 9.0},
                {"step": failed, "returncode": 1, "seconds": 1.0, "stderr_tail": "No space left on device"}]
        part = java.finish(tmp_path, work, {"state": "done"}, runs, out)
        assert part["indexes"] == [[str(work / "index.scip"), ""]]
        [gap] = [gap for gap in part["gaps"] if gap["kind"] == "build_failed"]
        assert gap["detail"] == f"{failed} exited with code 1: No space left on device"
        (out / "index.scip").write_bytes(b"x")  # `finish` moves it


@unittest.skipUnless(BASH, "the phase scripts are bash, run in the Linux container")
def test_the_java_index_gives_way_to_the_one_with_the_kotlin_only_once_that_is_whole(tmp_path):
    for code, kept in ((0, "aggregate"), (1, "index")):
        folder = tmp_path / str(code)
        assert _phase(folder, java.PREPARE, "maven", 0, files=("pom.xml",), aggregate_code=code)[0] == 0
        assert [(file.name, file.read_text(encoding="utf-8").strip()) for file in (folder / "out").iterdir()] == [
            ("index.scip", kept)]


def test_under_maven_the_java_index_also_holds_the_kotlin_of_its_modules():
    """A Java call to a Kotlin member ends where the same index defines it: Java's build indexes the modules'
    Kotlin as Kotlin's does (`jvm.MAVEN_KOTLIN`), from the same source folders of the pre-map."""
    record = {"units": [{"kind": "maven-module", "root": ".", "name": "g:a", "source_roots": ["src/main/kotlin"]}],
              "workspace": []}
    assert java.structure(record)["modules"] == kotlin.structure(record)["modules"] == [["", ["src/main/kotlin"]]]
    assert "maven_kotlin() {" in jvm.PREPARE and "kotlin_analysis.MainKt" in jvm.MAVEN_KOTLIN
    assert "maven_kotlin " in java.PREPARE and "maven_kotlin " in kotlin.PREPARE
    assert jvm.modules_line([["svc/api", ["svc/api/src/main/kotlin"]], ["other", ["other/src"]]], "svc") == (
        "DAODAN_MODULES='api\tapi/src/main/kotlin'\n")


def test_a_java_file_the_compiler_plugin_excludes_says_so():
    """jhipster-sample's DatabaseTestcontainer.java (D-111): the profile `dev`, active by default, has
    maven-compiler-plugin's testExcludes name it, so the build never compiles it and the index holds no document;
    its reason says that, with the pattern and the pom. Another file without a document says no javac task
    compiles it."""
    record = {"units": [{"kind": "maven-module", "root": ".", "name": "g:a", "manifest": "pom.xml",
                         "source_roots": ["src/main/java", "src/test/java"],
                         "compile_excludes": {"src/test/java": ["io/github/jhipster/sample/config/Database*.java"],
                                              "src/main/java": ["**/legacy/**"]}}], "workspace": []}
    given = java.structure(record)
    configs = java.tasks({"excluded": given["excluded"]})
    absent = ["src/test/java/io/github/jhipster/sample/config/DatabaseTestcontainer.java",
              "src/main/java/app/legacy/Old.java", "src/main/java/app/Lost.java"]
    assert java.missing(code_graph.Index(Path(".")), absent, configs) == {
        absent[0]: "the build leaves it out: maven-compiler-plugin excludes `io/github/jhipster/sample/config/"
                   "Database*.java` from src/test/java (pom.xml, as Maven's effective model gives it)",
        absent[1]: "the build leaves it out: maven-compiler-plugin excludes `**/legacy/**` from src/main/java "
                   "(pom.xml, as Maven's effective model gives it)",
        absent[2]: "no javac task of the build compiles it: scip-java writes a document for every file javac "
                   "compiles"}
    assert java.tasks(None) == {}


def test_a_java_file_no_javac_task_compiles_says_why():
    """D-112. jvm-maven-multi-bom-profile: cli/pom.xml joins the reactor only through profile `cli`
    (`-Dwith-cli`), so Maven's effective model holds no project of it and the default build compiles none of its
    files; the pre-map has the module from its file alone. jvm-protobuf-generated: GreetingProto.java, checked in
    under src/generated/java, is in no source set of the Gradle build. scip-java writes a document for every file
    javac compiles, so a file without one is one no javac task of the build compiled; a build that wrote no index
    says that instead."""
    record = {"units": [
        {"kind": "maven-module", "root": ".", "name": "g:parent", "manifest": "pom.xml", "sources": ["maven@3.10.0"]},
        {"kind": "maven-module", "root": "service", "name": "g:service", "manifest": "service/pom.xml",
         "source_roots": ["service/src/main/java"], "sources": ["jvm-files@daodan", "maven@3.10.0"]},
        {"kind": "maven-module", "root": "cli", "name": "g:cli", "manifest": "cli/pom.xml",
         "sources": ["jvm-files@daodan"]}], "workspace": []}
    given = java.structure(record)
    configs = java.tasks({"outside": given["outside"], "failed": {"tools": "scip-java wrote no index (exit code 1)"}})
    absent = ["cli/src/main/java/com/example/shop/cli/ShopCommand.java",
              "src/generated/java/com/example/greeting/v1/GreetingProto.java", "tools/src/main/java/T.java"]
    assert java.missing(code_graph.Index(Path(".")), absent, configs) == {
        absent[0]: "its module cli (cli/pom.xml) is in no reactor of Maven's default build: Maven's effective model "
                   "holds no project of it, so no javac task compiles it",
        absent[1]: "no javac task of the build compiles it: scip-java writes a document for every file javac "
                   "compiles",
        absent[2]: "the build of tools wrote no index: scip-java wrote no index (exit code 1)"}


def test_a_jvm_build_daodan_does_not_run_is_named_in_the_reason():
    record = {"units": [{"kind": "sbt-project", "root": ".", "name": "app"},
                        {"kind": "bazel-target", "root": "tools", "name": "//tools:gen"}], "workspace": []}
    given = java.structure(record)
    assert given["other_builds"] == ["bazel-target", "sbt-project"]
    result = java.index(Path("."), Path(tempfile.mkdtemp(prefix="daodan-jvm-none-")), **given)
    assert result["state"] == "unavailable"
    assert "sbt" in result["reason"] and "bazel" in result["reason"] and "Gradle and Maven" in result["reason"]


def test_a_kotlin_index_from_a_build_that_ended_in_error_says_so(tmp_path):
    out, work = tmp_path / "out", tmp_path / "work"
    out.mkdir()
    work.mkdir()
    (out / "index.scip").write_bytes(b"")
    runs = [{"step": "index", "returncode": 1, "seconds": 1.0, "stderr_tail": "FAILURE: Build failed with an exception."}]
    part = kotlin.finish(work, {"state": "done"}, runs, out)
    [gap] = part["gaps"]
    assert gap["kind"] == "build_failed" and "Build failed" in gap["detail"]
    # Half of a file is no index: this build's cause, and the other builds' indexes stand.
    (out / "index.scip").write_bytes(b"\x12\xff")
    part = kotlin.finish(work, {"state": "done"}, runs, out)
    assert (part["state"], part["indexes"]) == ("failed", [])
    assert "cannot read SCIP index scip-java-0.scip" in part["reason"] and "Build failed" in part["reason"]


# The Kotlin Analysis API's answers in `refine`: an index and answers written by hand, two compile tasks.
API, APP = "lib/src/main/kotlin/fx/Api.kt", "app/src/main/kotlin/fx/App.kt"
PARSE, PARSE_1 = "maven . . fx/Api#parse().", "maven . . fx/Api#parse(+1)."


def _occurrence(line: int, start: int, key: str, definition: bool = False):
    return code_graph.Occurrence(line, start, line, start + 5, key, definition, None)


class _Index:
    """What `kotlin.refine` reads of an index: definitions, documents, and no tree (no implicit call to find)."""
    defs = {PARSE: [(API, _occurrence(3, 8, PARSE, True))], PARSE_1: [(API, _occurrence(5, 8, PARSE_1, True))]}
    documents = {API: [_occurrence(3, 8, PARSE, True), _occurrence(5, 8, PARSE_1, True)],
                 APP: [_occurrence(7, 4, PARSE), _occurrence(9, 8, PARSE)]}

    @staticmethod
    def tree(rel, language):
        return None


def test_an_answer_among_the_candidates_settles_the_edge_and_no_answer_leaves_it_uncertain(tmp_path):
    """The index names `parse()` at two sites of another compile task: the session answered the first with
    `parse(+1)`, the second not at all."""
    asked = tmp_path / "kotlin-answers.jsonl"
    asked.write_text(json.dumps({"kind": "ref", "file": APP, "line": 7, "column": 4,
                                 "targets": [{"file": API, "line": 5}]}) + "\n", encoding="utf-8")
    edges = [{"site": f"{APP}:{line}", "symbol": PARSE, "to": PARSE, "chain": []} for line in (7, 9)]
    graph = {"edges": edges, "holes": []}
    kotlin.refine(_Index(), graph, {API: "lib/compileKotlin", APP: "app/compileKotlin"},
                  kotlin.answers([[asked, ""]]))
    settled, left = graph["edges"]
    assert settled["uncertain"]["reason"] == "overload-across-tasks" and settled["settled"] == PARSE_1
    assert left["uncertain"] == {"reason": "overload-across-tasks", "candidates": [PARSE, PARSE_1]}
    assert "settled" not in left


def test_without_the_compile_tasks_a_call_to_an_overload_of_another_file_is_uncertain():
    """The shop's app calls `parse()`, which its library declares twice. The list of the files compiled together did
    not come back: nothing says that the two files are of one task, so the call may name the wrong `parse` and is
    uncertain. A call in the library's own file is certain."""
    graph = {"edges": [{"site": site, "symbol": PARSE, "to": PARSE, "chain": []} for site in (f"{APP}:7", f"{API}:9")],
             "holes": []}
    kotlin.refine(_Index(), graph, kotlin.tasks([]), kotlin.answers([]))
    across, within = graph["edges"]
    assert across["uncertain"] == {"reason": "overload-across-tasks", "candidates": [PARSE, PARSE_1]}
    assert "settled" not in across and "uncertain" not in within


def test_a_settled_edge_ends_at_its_candidate_with_the_references_of_its_site():
    """`code_graph.build` after `refine`: the edge and the snapshot reference at its site end at the settled
    candidate, certain; the index's key stays as `settled_from`."""
    import types
    old = code_graph.End("project-callable", PARSE, "parse-a", "")
    new = code_graph.End("project-callable", PARSE_1, "parse-b", "")
    traversal = types.SimpleNamespace(ends=lambda key: [new] if key == PARSE_1 else [old])
    edge = {"site": f"{APP}:7", "symbol": PARSE, "to": PARSE, "chain": [], "end": "project-callable",
            "target": "parse-a", "uncertain": {"reason": "overload-across-tasks", "candidates": [PARSE, PARSE_1]},
            "settled": PARSE_1}
    graph = {"edges": [edge], "nodes": [{"id": PARSE}, {"id": PARSE_1}]}
    references = {1: {"site": f"{APP}:7", "ends": [old]}, 2: {"site": f"{APP}:9", "ends": [old]}}
    code_graph._settled(_Index(), graph, references, types.SimpleNamespace(checkout={}), traversal)
    assert edge == {"site": f"{APP}:7", "symbol": PARSE, "to": PARSE_1, "chain": [], "end": "project-callable",
                    "target": "parse-b", "settled_from": PARSE}
    assert references[1]["ends"] == [new] and references[2]["ends"] == [old]
