"""The container operation: the five guarantees, each against a fake Docker-compatible command line.

The fake never runs the command it is given: it records every call, keeps what `cp -`
sends and plays a few scripted commands (`emit`, `copy`, `sleep`, `exit`). A named volume is a
folder: a container gets its content at create and gives it back at rm. Two smoke tests at
the end use a real engine and run only with DAODAN_CONTAINER_SMOKE=1.
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import shlex
import shutil
import socket
import ssl
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
import types
import unittest
from pathlib import Path
from unittest import mock

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "daodan/core"

from daodan.core import container  # noqa: E402
from daodan.core import egress  # noqa: E402
from daodan.core import egress_proxy  # noqa: E402
from daodan.core import secret_mask  # noqa: E402

RESOLVE = egress.resolve  # the real lookup: the tests replace it with none
PROXY = egress_proxy.container_exec_command()[2]  # as its container gets it: Windows takes no command line as long as
# the source


def gateway(*hosts: str, prelude: str = "", env: dict | None = None, ports: str = "0,0,0,0"):
    """The proxy's script as its container gets it, at free ports unless `ports` names them: the process and the port
    it said for each of its four doors (`ready`)."""
    server = subprocess.Popen([sys.executable, "-I", "-c", prelude + PROXY, "--ports", ports, *hosts],
                              stdout=subprocess.PIPE, text=True, env=env)
    said, *taken = server.stdout.readline().split()
    assert said == "ready", said
    return server, dict(zip(("dns", "http", "tls", "tunnel"), map(int, taken)))


def refused_in_tls(port: int, name: str) -> str:
    """What a TLS client told nothing of a proxy reads when the gateway at `port` refuses the server it names."""
    with socket.create_connection(("127.0.0.1", port), timeout=5) as plain:
        try:
            ssl.create_default_context().wrap_socket(plain, server_hostname=name).close()
        except ssl.SSLError as refusal:
            return str(refusal)
    return ""

FAKE_CLI = r'''
import io, json, shutil, sys, tarfile, time
from pathlib import Path

state = Path(sys.argv[1])
args = sys.argv[2:]
with (state / "calls.jsonl").open("a", encoding="utf-8") as log:
    log.write(json.dumps(args) + "\n")
VALUED = {"--name", "--network", "--memory", "--memory-swap", "--pids-limit", "--cpus", "--security-opt", "-w", "-e",
          "--env-file", "-v", "--mount", "--cap-drop", "--cap-add", "--user", "--entrypoint"}
box = lambda name: state / "containers" / name
volume = lambda name: state / "volumes" / name
verb = args[0] if args else ""
if verb == "version" or verb == "info":  # as Kiri 0.4.0, Daodan's engine: API 1.48 and its own server component
    kiri = any("Server.Components" in arg for arg in args)
    print("1.48" if "{{.Server.APIVersion}}" in args else "Kiri=0.4.0" if kiri else "linux")
elif verb == "create":
    rest, mounts, files = args[1:], [], []
    while rest[0] in VALUED or rest[0] == "-i":
        if rest[0] == "-i":
            rest = rest[1:]
            continue
        if rest[0] == "-v":
            mounts.append(rest[1].split(":", 1))
        if rest[0] == "--mount":  # one file of a volume, read-only: as Kiri mounts a `volume-subpath`
            files.append(dict(word.partition("=")[::2] for word in rest[1].split(",")))
        rest = rest[2:]
    image, command = rest[0], rest[1:]
    name = args[args.index("--name") + 1]
    (box(name)).mkdir(parents=True)
    saved = state / "images" / image.replace(":", "_")
    if saved.is_dir():
        shutil.copytree(saved, box(name) / "fs")
    else:
        (box(name) / "fs").mkdir()
    for source, target in mounts:
        if not volume(source).is_dir():
            sys.exit("Error: no such volume " + source)
        shutil.copytree(volume(source), box(name) / "fs" / target.lstrip("/"), dirs_exist_ok=True)
    for mount in files:
        source = volume(mount["src"]) / mount["volume-subpath"]
        if mount["type"] != "volume" or "readonly" not in mount or not source.is_file():
            sys.exit("Error: no such file in volume " + mount["src"])
        target = box(name) / "fs" / mount["dst"].lstrip("/")
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    (box(name) / "command.json").write_text(json.dumps(command))
    (box(name) / "mounts.json").write_text(json.dumps(mounts))
    print(name)
elif verb == "rm":
    name = args[-1]
    mounts = json.loads((box(name) / "mounts.json").read_text()) if (box(name) / "mounts.json").is_file() else []
    for source, target in mounts:
        if volume(source).is_dir():
            shutil.rmtree(volume(source))
            held = box(name) / "fs" / target.lstrip("/")
            shutil.copytree(held, volume(source)) if held.is_dir() else volume(source).mkdir()
elif verb == "volume":
    action, name = args[1], args[2]
    if action == "create":
        volume(name).mkdir(parents=True)
        print(name)
    elif action == "inspect":
        sys.exit(0 if volume(name).is_dir() else 1)
    elif action == "rm":
        if not volume(name).is_dir():
            sys.exit("Error: no such volume " + name)
        shutil.rmtree(volume(name))
elif verb == "cp" and args[1] == "-":
    name = args[2].split(":")[0]
    data = sys.stdin.buffer.read()
    (box(name) / "copy.tar").write_bytes(data)
    with tarfile.open(fileobj=io.BytesIO(data)) as bundle:
        bundle.extractall(box(name) / "fs", filter="data")
elif verb == "cp" and args[1] != "-" and (state / "served.tar").is_file():  # as a hostile container would
    sys.stdout.buffer.write((state / "served.tar").read_bytes())
elif verb == "cp":
    name, path = args[1].split(":", 1)
    if (state / "slow-output").is_file():
        time.sleep(30)
    if (state / "copy-error").is_file():
        sys.exit("Error: engine connection lost")
    target = box(name) / "fs" / path.lstrip("/")
    if not target.exists():
        sys.exit("Error: Could not find the file " + path)
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w") as bundle:
        bundle.add(target, arcname=target.name)
    sys.stdout.buffer.write(buffer.getvalue())
elif verb == "start":
    name = args[-1]
    if "-ai" in args:
        print("private-view", flush=True)
        print(sys.stdin.readline().strip(), flush=True)
        sys.exit(0)
    if "-a" not in args:
        sys.exit(0)
    command = json.loads((box(name) / "command.json").read_text())
    print("started", name)
    if command[:1] == ["emit"]:
        target = box(name) / "fs" / command[1].lstrip("/")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(command[2])
    elif command[:1] == ["copy"]:
        for source, target in zip(command[1::2], command[2::2]):
            target = box(name) / "fs" / target.lstrip("/")
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(box(name) / "fs" / source.lstrip("/"), target)
    elif command[:1] == ["sleep"]:
        time.sleep(float(command[1]))
    elif command[:1] == ["flood"]:  # a project that prints in a loop
        for _ in range(int(command[1])):
            sys.stdout.write("x" * 1023 + "\n")
    elif (command[:1] == ["sh"] and (state / "run-apt-wrapper").is_file()
          and any("@@daodan-apt-" in word for word in command)):
        import subprocess
        script = next(word for word in command if "@@daodan-apt-" in word)
        sys.exit(subprocess.run(["sh", "-c", script, "sh", "true"], timeout=10).returncode)
    elif command[:1] == ["exit"]:
        (box(name) / "code").write_text(command[1])
        sys.exit(int(command[1]))
    elif command[:1] == ["refused"]:  # a start the engine refuses: its message and 1, its own code in the container's state
        (box(name) / "code").write_text("128")
        sys.exit("Error response from daemon: " + command[1])
    elif command[:1] == ["agent-lost"]:  # Kiri closes the container with 255, then writes why to its daemon's output
        import subprocess
        (box(name) / "code").write_text("255")
        late = ("import sys, time; time.sleep(0.3); open(sys.argv[1], 'a', encoding='utf-8').write("
                "'2027-01-02T09:41:07.123Z ERROR the host agent stopped unexpectedly reason=unknown')")
        subprocess.Popen([sys.executable, "-c", late, command[1]], stdin=subprocess.DEVNULL,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        sys.exit(255)
    elif command[:1] == ["engine-gone"]:
        (state / "gone").touch()
        sys.exit(1)
    elif command[:1] == ["python3"]:  # a script of Daodan's (the reader of the .env files), run for real in /work
        import subprocess
        sys.exit(subprocess.run([sys.executable, *command[1:]], cwd=box(name) / "fs" / "work").returncode)
elif verb == "commit":
    if (state / "no-commit").exists():
        sys.exit("docker: 'commit' is not a docker command.")
    shutil.copytree(box(args[1]) / "fs", state / "images" / args[2].replace(":", "_"))
elif verb == "image" and args[1] == "rm":
    shutil.rmtree(state / "images" / args[-1].replace(":", "_"), ignore_errors=True)
elif verb == "inspect" and any("IPAddress" in arg for arg in args):  # the address of a container on a network
    print("" if (state / "no-address").is_file() else "172.30.0.2")
elif verb == "inspect" and "{{.State.ExitCode}}" in args:
    if (state / "gone").is_file():
        sys.exit("Cannot connect to the Docker daemon at unix:///run/kiri/docker.sock. Is the docker daemon running?")
    code = box(args[-1]) / "code"
    print(code.read_text() if code.is_file() else "")
elif verb == "logs":
    print("ready")
    if (state / "refused.log").is_file():  # what the proxy said of the hosts it refused
        sys.stdout.write((state / "refused.log").read_text())
'''


# A whole run of `FakeEngineTest` in a process of its own, to be killed while its execution prints a private value:
# the folder of the tests, the text of a supplied file, the value.
KILLED_RUN = r"""
import sys
from pathlib import Path
from unittest import mock

sys.path.insert(0, sys.argv[1])
import test_codebase_map_container as tests
from daodan.core import container

case = tests.FakeEngineTest("run_operation")
case.setUp()
attach = container.attached


def printing(engine, box, handle, *args, **kwargs):
    if "sleep" in (case.state / "containers" / box / "command.json").read_text():
        handle.write(f"booting with {sys.argv[3]}\n".encode())
        handle.flush()
        print("RUNNING", flush=True)
    return attach(engine, box, handle, *args, **kwargs)


with mock.patch.object(container, "attached", printing):
    case.run_operation(["sleep", "60"], prepare=["exit", "0"], secret_files={"/keys/shop.txt": sys.argv[2].encode()},
                       secret_env={"SHOP_SETTING": sys.argv[3]})
"""


def tree_digest(root: Path) -> dict[str, str]:
    """Every file under `root` but `.git`, with the sha256 of its bytes."""
    return {path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted(root.rglob("*")) if path.is_file() and ".git" not in path.relative_to(root).parts}


def unfixed_block(self, count):
    """`TarInfo._block` as CPython had it before its fix of CVE-2025-8194: a negative count goes back."""
    blocks, remainder = divmod(count, tarfile.BLOCKSIZE)
    return (blocks + 1 if remainder else blocks) * tarfile.BLOCKSIZE


def negative_size_tar() -> bytes:
    """A file, then a header whose size is -512. CPython before its fix reads that header again forever
    (CVE-2025-8194); after it, the archive silently ends there."""
    data = io.BytesIO()
    with tarfile.open(fileobj=data, mode="w", format=tarfile.USTAR_FORMAT) as bundle:
        first = tarfile.TarInfo("out/a.txt")
        first.size = 1
        bundle.addfile(first, io.BytesIO(b"a"))
        bundle.addfile(tarfile.TarInfo("out/again"), io.BytesIO(b""))
    raw = bytearray(data.getvalue())
    at = 2 * tarfile.BLOCKSIZE  # the first header and its one block of data
    raw[at + 124:at + 136] = b"\xff" + (256**11 - 512).to_bytes(11, "big")  # base-256: -512
    raw[at + 148:at + 156] = b" " * 8
    raw[at + 148:at + 155] = b"%06o\0" % sum(raw[at:at + tarfile.BLOCKSIZE])
    return bytes(raw)


class FakeEngineTest(unittest.TestCase):
    def setUp(self):
        self.scratch = Path(tempfile.mkdtemp(prefix="daodan-container-test-"))
        self.addCleanup(shutil.rmtree, self.scratch, ignore_errors=True)
        self.state = self.scratch / "state"
        (self.state / "containers").mkdir(parents=True)
        (self.state / "images").mkdir()
        self.fake = self.scratch / "fake_docker.py"
        self.fake.write_text(FAKE_CLI, encoding="utf-8")
        self.engine = container.Engine("fake", (sys.executable, str(self.fake), str(self.state)))
        self.registry = self.scratch / "registry"
        patcher = mock.patch.object(container, "volume_registry", return_value=self.registry)
        patcher.start()
        self.addCleanup(patcher.stop)
        env = mock.patch.dict(os.environ, {"DAODAN_SHARED_DIR": str(self.scratch / "shared")})  # the analysis's answers
        env.start()
        self.addCleanup(env.stop)
        lists = mock.patch.object(egress, "project_file_of", return_value=self.scratch / "project.daodan")
        lists.start()  # the project's lists, as in the project file of an app's checkout
        self.addCleanup(lists.stop)
        egress.PENDING.clear()
        lookup = mock.patch.object(egress, "resolve", side_effect=lambda rows, *_: [  # no lookup in a test
            {**row, "address": None, "network": False} for row in rows])
        lookup.start()
        self.addCleanup(lookup.stop)
        self.project = self.scratch / "project"
        self.out = self.scratch / "out"
        files = {
            ".gitignore": "ignored.txt\nbuild-out/\n",
            "package.json": '{"name": "fixture"}\n',
            "src/app.js": "export const run = () => 1;\n",
            "data/fixture.csv": "a,b\n1,2\n",
            "ignored.txt": "ignored by git\n",
            "build-out/bundle.js": "built\n",
            "src/secrets.json": '{"key": "value"}\n',
            "node_modules/lib/index.js": "module.exports = 1;\n",
            ".cache/entry": "cached\n",
        }
        for name, text in files.items():
            path = self.project / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        self.git = shutil.which("git")
        if self.git:
            subprocess.run([self.git, "init", "-q", str(self.project)], check=True)

    def calls(self) -> list[list[str]]:
        path = self.state / "calls.jsonl"
        return [json.loads(row) for row in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []

    def created(self) -> list[list[str]]:
        """The containers created, but the one that only receives the run's resolver file and never starts
        (`container.name_resolver`): `test_every_container_that_asks_the_outside_mounts_the_runs_resolver` reads it."""
        return [call for call in self.calls() if call[0] == "create" and not any(w.endswith(":/dns") for w in call)]

    def ran(self) -> list[list[str]]:
        """The containers of the run's own phases: not Daodan's proxy, nor its reader of the .env files."""
        return [call for call in self.created() if container.PROXY_IMAGE not in call]

    def volumes(self) -> list[str]:
        """The volumes the runs created for the project and its state, in order: not the resolver's."""
        return [call[2] for call in self.calls() if call[:2] == ["volume", "create"] and "-dns-" not in call[2]]

    @staticmethod
    def mounts(call: list[str]) -> list[str]:
        return [call[index + 1] for index, token in enumerate(call) if token == "-v"]

    def resolver_of(self, call: list[str]) -> str:
        """The volume whose one file a created container mounts read-only as its resolver: the only word that leads it
        to the run's proxy, with no proxy variable beside it."""
        self.assertEqual([word for word in call if word.partition("=")[0].lower().endswith("_proxy")], [])
        [mount] = [call[index + 1] for index, token in enumerate(call) if token == "--mount"]
        kind, source, *rest = mount.split(",")
        self.assertEqual((kind, rest), ("type=volume", ["dst=/etc/resolv.conf", "volume-subpath=resolv.conf", "readonly"]))
        return source.removeprefix("src=")

    def writers(self) -> list[str]:
        """The containers that only received a resolver file (`container.name_resolver`)."""
        return [call[2] for call in self.calls() if call[0] == "create" and any(w.endswith(":/dns") for w in call)]

    def run_operation(self, command, **options):
        options.setdefault("image", "fake/runtime:1")
        with mock.patch.object(container, "free_memory", return_value=64 * 2**30):
            return container.run_in_container(self.project, command, out_dir=self.out, engine=self.engine, **options)

    @contextlib.contextmanager
    def analyzer(self, seconds: float):
        """The runs inside are one analyzer's, which has `seconds` for all of them: its `container.StageTime`."""
        clock = container.StageTime(seconds)
        token = container.STAGE_TIME.set(clock)
        try:
            yield clock
        finally:
            container.STAGE_TIME.reset(token)

    def cut_gaps(self, result: dict) -> list[dict]:
        return [gap for gap in result.get("gaps") or () if gap["kind"] == "time_limit_reached"]

    def test_only_the_execution_has_a_private_exchange_and_no_frame_is_logged(self):
        async def interact(proc):
            self.assertEqual((await proc.stdout.readline()).strip(), b"private-view")
            proc.stdin.write(b"private-choice\n")
            await proc.stdin.drain()
            self.assertEqual((await proc.stdout.readline()).strip(), b"private-choice")

        result = self.run_operation(["driver"], prepare=["prepare"], before_start=["check"], exchange=interact)
        self.assertEqual((result["state"], result["exit_code"]), ("done", 0))
        self.assertEqual([call[-1] for call in self.ran() if "-i" in call], ["driver"])
        self.assertEqual(sum(call[:2] == ["start", "-ai"] for call in self.calls()), 1)
        self.assertFalse(any(b"private-" in path.read_bytes() for path in self.out.rglob("*") if path.is_file()))

    def test_timeout_during_interaction_stops_the_container_without_another_attempt(self):
        async def interact(proc):
            await proc.stdout.readline()
            await proc.stdout.readline()

        result = self.run_operation(["driver"], timeout=0.4, exchange=interact)
        self.assertEqual(result["state"], "timeout")
        self.assertEqual(sum(call[:2] == ["start", "-ai"] for call in self.calls()), 1)
        [box] = [call[-1] for call in self.calls() if call[:2] == ["start", "-ai"]]
        self.assertIn(["kill", box], self.calls())
        self.assertIn(box, [call[-1] for call in self.calls() if call[0] == "rm"])

    def test_bad_frame_never_becomes_a_public_error_or_a_second_exchange(self):
        async def interact(proc):
            raise ValueError((await proc.stdout.readline()).decode())

        result = self.run_operation(["driver"], exchange=interact)
        self.assertEqual(result["state"], "failed")
        self.assertNotIn("private-view", json.dumps(result))
        self.assertNotIn("private-view", (self.out / container.RECORD_NAME).read_text(encoding="utf-8"))
        self.assertEqual(sum(call[:2] == ["start", "-ai"] for call in self.calls()), 1)

    def test_an_end_of_the_engine_is_never_the_result_of_the_project(self):
        """A start the engine refuses, a lost agent and an engine that no longer answers all reach Daodan as the exit
        code of Docker's command line. The phase fails with the engine's own words, and no code is the project's."""
        limit = ("memory.max unavailable in /sys/fs/cgroup/kiri/1f (controller memory is available on cgroup v2 root "
                 "but not delegated to this cgroup)")
        home = self.scratch / "home"
        home.mkdir()

        def ended():  # as `kiri_linux.verify_daemon`, before every command on Linux
            if (self.state / "gone").is_file():
                raise RuntimeError("Daodan's Kiri daemon (pid 4242) is no longer running")
        plain, checking = self.engine, self.engine._replace(check=ended)
        for command, why, engine in ((["refused", limit], limit, plain),
                                     (["agent-lost", str(home / "daemon.log")], "it lost its agent", plain),
                                     (["engine-gone"], "Cannot connect to the Docker daemon", plain),
                                     (["engine-gone"], "Daodan's Kiri daemon (pid 4242)", checking)):
            for name in ("prepare", "execute"):
                with self.subTest(command=command[0], why=why, phase=name), \
                        mock.patch.object(self, "engine", engine), \
                        mock.patch.object(container, "engine_home", return_value=home):
                    (self.state / "gone").unlink(missing_ok=True)
                    result = (self.run_operation(["true"], prepare=command) if name == "prepare"
                              else self.run_operation(command))
                    self.assertEqual(result["state"], "failed")
                    self.assertIsNone(result.get("exit_code"))
                    self.assertIn(f"{name}: Daodan's Kiri did not run the command to its end: {why}", result["cause"])
                    if engine is plain:  # an engine whose daemon ended removes nothing
                        box = [call[-1] for call in self.calls() if call[:2] == ["start", "-a"]][-1]
                        self.assertIn(box, [call[-1] for call in self.calls() if call[0] == "rm"])

    def test_a_state_that_does_not_come_in_time_leaves_the_word_to_the_engines_output(self):
        home, cli = self.scratch / "home", container.cli
        home.mkdir()

        for error in (subprocess.TimeoutExpired("docker", 10), BlockingIOError("no process to spare")):
            def unread(engine, *args, **options):
                if "{{.State.ExitCode}}" in args:
                    raise error
                return cli(engine, *args, **options)
            with self.subTest(error=error), mock.patch.object(container, "engine_home", return_value=home), \
                    mock.patch.object(container, "cli", unread):
                lost = self.run_operation(["agent-lost", str(home / "daemon.log")])
                self.assertEqual((lost["state"], lost.get("exit_code")), ("failed", None))
                self.assertIn("it lost its agent", lost["cause"])
                for code in (1, 255):
                    own = self.run_operation(["exit", str(code)])
                    self.assertEqual((own["state"], own["exit_code"]), ("done", code))

    def test_the_projects_own_exit_code_stays_its_result(self):
        """255, as PHP ends a fatal error, also after an agent lost in an earlier phase, and any other code."""
        home = self.scratch / "home"
        home.mkdir()
        (home / "daemon.log").write_bytes(b"ERROR " + container.AGENT_LOST + b"\n")
        with mock.patch.object(container, "engine_home", return_value=home):
            for code in (1, 128, 255):
                with self.subTest(code=code):
                    result = self.run_operation(["exit", str(code)])
                    self.assertEqual((result["state"], result["exit_code"]), ("done", code))
                    self.assertNotIn("cause", result)

    def test_private_output_is_replaced_before_scanning_logs_json_progress_and_the_record(self):
        private = {"PASSWORD": "some-ordinary-password", "PIN": "6732", "CODE": "zQ"}
        message = "error some-ordinary-password id6732end (zQ) extra-token"
        scans, progress = [], []

        def scan(text, name):
            scans.append(text)
            return {"text": text.replace("extra-token", "***********"), "found": text.count("extra-token")}

        attach = container.attached

        def print_message(engine, box, handle, *args, **kwargs):
            handle.write(message.encode())
            if send := kwargs.get("output"):
                send(message[:10].encode())
                send(message[10:].encode())
            return attach(engine, box, handle, *args, **kwargs)

        with mock.patch.object(secret_mask, "masked", scan), mock.patch.object(container, "attached", print_message), \
                container.phase_reporting(lambda _, chunk: progress.append(chunk or b"")):
            result = self.run_operation(["emit", "/out/error.json", json.dumps({"message": message, "pin": 6732})],
                                        outputs=["/out"], secret_env=private)
        self.assertEqual(result["state"], "done")
        self.assertTrue(scans)
        output = json.loads((self.out / "out/error.json").read_text(encoding="utf-8"))
        self.assertEqual(output["pin"], "[user:PIN]")
        self.assertEqual(output["message"], "error [user:PASSWORD] id[user:PIN]end ([user:CODE]) ***********")
        self.assertIn(output["message"], (self.out / "execute.log").read_text(encoding="utf-8"))
        retained = b"".join(progress) + json.dumps(result).encode() + b"".join(
            path.read_bytes() for path in self.out.rglob("*") if path.is_file())
        self.assertNotIn(b"extra-token", retained)
        self.assertIn(output["message"].encode(), b"".join(progress))
        for value in ("some-ordinary-password", "id6732end", '"pin": 6732', "(zQ)"):
            self.assertNotIn(value, "".join(scans))
            self.assertNotIn(value.encode(), retained)

    def test_a_private_value_given_with_white_space_around_it_is_also_replaced_without_it(self):
        """A pasted value keeps a space nobody sees, and a reader of Daodan's that trims a line (`app.cjs`, `tail`)
        gives the value without it: the program still gets it as given."""
        given = "-".join(("invented", "pair", "7"))
        for number, around in enumerate((f"{given} ", f"{given}\t", f" {given}\n")):
            self.out = self.out.with_name(f"out-{number}")
            with self.subTest(around=around), mock.patch.object(secret_mask, "masked", lambda text, name: {"text": text, "found": 0}), \
                    mock.patch.object(container, "cli", wraps=container.cli) as cli:
                result = self.run_operation(["emit", "/out/driver-0.log", f"refused SHOP_SETTING: {given}"],
                                            outputs=["/out"], secret_env={"SHOP_SETTING": around})
                self.assertEqual(result["state"], "done")
                handed = [word for call in cli.call_args_list
                          for word in (*call.args[1:], *(call.kwargs.get("given", ("", b""))[1].decode().splitlines(True)))]
                self.assertTrue({f"SHOP_SETTING={around}", f"SHOP_SETTING={around}\n"} & set(handed))
                self.assertEqual((self.out / "out/driver-0.log").read_text(encoding="utf-8"),
                                 "refused SHOP_SETTING: [user:SHOP_SETTING]")
                self.assertNotIn(given.encode(), b"".join(p.read_bytes() for p in self.out.rglob("*") if p.is_file()))

    def test_a_number_stays_only_in_a_record_of_the_driver_that_daodan_asked_for_by_name(self):
        """The driver's counters stay (`_redact`) where the run asked for that one file. A file of the same name in
        a folder brought back whole is a program's: its number is replaced as in every output."""
        record = {"pages": [], "totals": {"pages": 2}, "gaps": []}
        for number, (outputs, kept) in enumerate(((["/out"], {"pages": "[user:SHOP_SETTING]"}),
                                                 ({"/out": ["explore-0.json"]}, {"pages": 2}))):
            self.out = self.out.with_name(f"out-{number}")
            with self.subTest(outputs=outputs), mock.patch.object(secret_mask, "masked", lambda text, name: {"text": text, "found": 0}):
                result = self.run_operation(["emit", "/out/explore-0.json", json.dumps(record)], outputs=outputs,
                                            secret_env={"SHOP_SETTING": "2"})
                self.assertEqual(result["state"], "done")
                self.assertEqual(json.loads((self.out / "out/explore-0.json").read_text(encoding="utf-8"))["totals"], kept)

    def test_a_variable_chosen_and_not_given_is_a_gap_with_its_remedy_and_not_an_error_of_the_mask(self):
        """`dynamic.resolve_env` gives None for a variable the person chose to supply and did not: the mask is
        built before the run's own check, and has nothing to register for it."""
        result = self.run_operation(["exit", "0"], secret_env={"SHOP_SETTING": None})
        self.assertEqual((result["state"], result["cause"], result["remedy"]),
                         ("gap", "missing selected value for SHOP_SETTING", "supply the value or change the selection"))

    def test_the_user_of_a_login_that_is_a_word_of_the_project_does_not_hide_its_pages(self):
        (self.project / "admin").mkdir()
        (self.project / "admin/orders.js").write_text("fetch('/api/orders')\n", encoding="utf-8")
        hidden = "/admin/orders by [user:DAODAN_LOGIN_USER], "
        # with a space at its end, as a paste leaves it: the page shows the user without it (`_labels`)
        for user, said in (("admin", "/admin/orders by admin, "), ("ada", hidden), ("admin ", "/admin/orders by admin, "), ("ada ", hidden)):
            self.out = self.out.with_name(f"out-{len(user)}")
            with self.subTest(user=user), mock.patch.object(secret_mask, "masked", lambda text, name: {"text": text, "found": 0}):
                result = self.run_operation(
                    ["emit", "/out/explore.json", json.dumps({"seen": f"/admin/orders by {user.strip()}, orders.js admin-pass"})], outputs=["/out"],
                    secret_env={container.LOGIN_USER: user, container.LOGIN_PASSWORD: "admin-pass"})
                self.assertEqual(result["state"], "done")
                self.assertEqual(json.loads((self.out / "out/explore.json").read_text(encoding="utf-8"))["seen"],
                                 f"{said}orders.js [user:DAODAN_LOGIN_PASSWORD]")

    def test_the_user_of_a_login_stays_readable_where_a_longer_word_of_the_project_holds_its_letters(self):
        """The mask replaces inside a word: with `ada` hidden, the project's own `metadata` would come back broken."""
        (self.project / "src/page.js").write_text("export const metadata = { title: 'Shop' };\n", encoding="utf-8")
        entered = "-".join(("invented", "pair", "9"))
        with mock.patch.object(secret_mask, "masked", lambda text, name: {"text": text, "found": 0}):
            result = self.run_operation(
                ["emit", "/out/explore.json", json.dumps({"seen": f"metadata, Esci (ada) {entered}"})], outputs=["/out"],
                secret_env={container.LOGIN_USER: "ada", container.LOGIN_PASSWORD: entered})
        self.assertEqual(result["state"], "done")
        self.assertEqual(json.loads((self.out / "out/explore.json").read_text(encoding="utf-8"))["seen"],
                         "metadata, Esci (ada) [user:DAODAN_LOGIN_PASSWORD]")

    def test_private_output_timeout_withholds_text_instead_of_returning_the_unchecked_file(self):
        with mock.patch.object(secret_mask, "masked", side_effect=TimeoutError("scanner quoted unverified-content")):
            result = self.run_operation(["emit", "/out/result.txt", "unverified-content 6732"],
                                        outputs=["/out"], secret_env={"PIN": "6732"})
        self.assertFalse((self.out / "out/result.txt").exists())
        self.assertTrue(any(g["kind"] == "output_withheld" for g in result["gaps"]))
        kept = json.dumps(result).encode() + b"".join(p.read_bytes() for p in self.out.rglob("*") if p.is_file())
        self.assertNotIn(b"unverified-content", kept)
        self.assertNotIn(b"scanner quoted", kept)

    def test_private_output_in_an_app_error_stays_masked_in_the_graph_export_and_mcp(self):
        import asyncio
        from contextlib import closing
        from daodan.core import mcp_server, project_file
        from daodan.core.dynamic import runner

        message = "login failed for ordinary-pass pin=6732"
        with mock.patch.object(secret_mask, "masked", side_effect=lambda text, _: {"text": text, "found": 0}):
            self.run_operation(["emit", "/out/driver-0.log", message], outputs=["/out"],
                               secret_env={"PASSWORD": "ordinary-pass", "PIN": "6732"})
            _, gaps = runner.outcome({"root": ".", "mode": "start", "declared_in": "package.json",
                                      "argv": ["npm", "start"]}, 0, None, "1", self.out / "out")
            safe = "login failed for [user:PASSWORD] pin=[user:PIN]"
            self.assertIn(safe, gaps[0]["detail"])
            path, export = self.scratch / "graph.daodan", self.scratch / "export.daodan"
            node = {"id": "app", "kind": "node", "fields": {
                "name": "app", "species": "cartella", "position": "interno", "status": "confermato",
                "abstraction": "concreto", "attributes": {"gaps": gaps}}}
            project_file.create(path, name="app", source={"git_commit": "a" * 40},
                                analysis={"daodan_version": "test", "config": {}}, rows=[node])
            project_file.copy(path, export)

            def graph():
                with closing(project_file.open_project(export)) as db:
                    return project_file.read(db, "app")

            result = asyncio.run(mcp_server._invoke(types.SimpleNamespace(report_progress=mock.AsyncMock()), graph))
        for data in (json.dumps(result).encode(), path.read_bytes(), export.read_bytes()):
            self.assertIn(safe.encode(), data)
            self.assertNotIn(b"ordinary-pass", data)
            self.assertNotIn(b"pin=6732", data)

    def test_private_output_interruption_cannot_leave_an_unchecked_log(self):
        def interrupt(engine, box, handle, *_args, **_kwargs):
            handle.write(b"unchecked-content 6732")
            handle.flush()
            raise KeyboardInterrupt

        with mock.patch.object(container, "attached", interrupt), self.assertRaises(KeyboardInterrupt):
            self.run_operation(["exit", "0"], secret_env={"PIN": "6732"})
        self.assertFalse(any(b"unchecked-content" in p.read_bytes() for p in self.out.rglob("*") if p.is_file()))

    def test_a_run_killed_in_its_execution_leaves_no_supplied_file_and_the_next_sweep_removes_its_scratch(self):
        """A killed process runs no `finally` and does not remove its temporary folder: the file a person gave is never
        written there, and the folder, with the log not checked yet, is on record for the next run to remove."""
        from daodan.core import engine_pass

        tmp = self.scratch / "tmp"
        tmp.mkdir()
        given, entered = "invented file " * 4, "-".join(("invented", "pair", "11"))
        child = subprocess.Popen([sys.executable, "-c", KILLED_RUN, str(Path(__file__).parent), given, entered],
                                 env={**os.environ, **dict.fromkeys(("TMPDIR", "TEMP", "TMP"), str(tmp))},
                                 stdout=subprocess.PIPE, text=True, start_new_session=True)
        watch = threading.Timer(90, child.kill)  # a child that never reaches its execution
        watch.start()
        try:
            self.assertTrue(any(line.strip() == "RUNNING" for line in child.stdout))
            engine_pass._terminate_tree(child.pid)  # as `stop_pass` and `reset_pass` end a pass
            child.wait(30)
        finally:
            watch.cancel()
            child.kill()
            child.stdout.close()
        [home] = tmp.glob("daodan-container-test-*")  # the child's own fake engine and registry
        left = {path.name: path.read_bytes() for folder in tmp.iterdir() if folder != home
                for path in folder.rglob("*") if path.is_file()}
        self.assertIn(entered.encode(), left["execute.log"])  # what the run had not checked yet
        self.assertEqual([name for name, data in left.items() if given.encode() in data], [])
        with mock.patch.object(container, "volume_registry", return_value=home / "registry"), \
                mock.patch.object(tempfile, "tempdir", str(tmp)):
            container.sweep(container.Engine("fake", (sys.executable, str(home / "fake_docker.py"), str(home / "state"))))
        self.assertEqual([path.name for path in tmp.iterdir()], [home.name])
        self.assertEqual(list((home / "registry").glob("*")), [])

    def test_sweep_removes_a_folder_only_by_a_scratch_name_in_the_temporary_folder_and_never_through_a_link(self):
        """The registry is a file any program of the person can write: what it names is no path, and a link with a
        scratch name stays, on record, with the folder it points to."""
        tmp, other, mine, link = (self.scratch / "tmp", self.scratch / "other",
                                  f"{container.SCRATCH}mine_0", f"{container.SCRATCH}link_0")
        for folder in (tmp / mine, tmp / "kept", tmp / f"{container.SCRATCH}alive_0", other):
            folder.mkdir(parents=True)
            (folder / "file").write_text("kept", encoding="utf-8")
        (tmp / link).symlink_to(other, target_is_directory=True)
        dead = int(subprocess.run([sys.executable, "-c", "import os; print(os.getpid())"], capture_output=True,
                                  text=True, check=True).stdout)
        self.registry.mkdir()
        (self.registry / "killed.json").write_text(json.dumps({"engine": "fake", "pid": dead, "volumes": [], "folders": [
            mine, link, "kept", str(other), "../other", f"{mine}/../kept", f"{container.SCRATCH}x/../../other", str(tmp / mine),
            f"{container.SCRATCH}MINE", container.SCRATCH, 7, None]}), encoding="utf-8")
        (self.registry / "running.json").write_text(json.dumps({
            "engine": "fake", "pid": os.getpid(), "volumes": [], "folders": [f"{container.SCRATCH}alive_0"]}), encoding="utf-8")
        # the engine's name holds its versions: a run killed before an update leaves a folder all the same, and only
        # the folder goes, as the rest is another engine's to remove
        older = [f"{container.SCRATCH}older_0", f"{container.SCRATCH}older_1"]
        for name in older:
            (tmp / name).mkdir()
        for stem, kept in (("older", {"volumes": ["daodan-run-older"]}), ("oldest", {"volumes": []})):
            (self.registry / f"{stem}.json").write_text(json.dumps({
                "engine": "fake@before", "pid": dead, "folders": [older.pop()], **kept}), encoding="utf-8")
        with mock.patch.object(tempfile, "tempdir", str(tmp)):
            container.sweep(self.engine)
            self.assertEqual(json.loads((self.registry / "older.json").read_text(encoding="utf-8")),
                             {"engine": "fake@before", "pid": dead, "volumes": ["daodan-run-older"]})
            self.assertFalse((self.registry / "oldest.json").exists())
            left = sorted(("kept", f"{container.SCRATCH}alive_0", link))
            self.assertEqual(sorted(path.name for path in tmp.iterdir()), left)
            self.assertEqual(json.loads((self.registry / "killed.json").read_text(encoding="utf-8"))["folders"], [link])
            self.assertEqual(self.run_operation(["exit", "0"])["state"], "done")  # a run that ends leaves none of its own
            self.assertEqual(sorted(path.name for path in tmp.iterdir()), left)
        self.assertTrue(all((folder / "file").is_file() for folder in (tmp / "kept", other, tmp / f"{container.SCRATCH}alive_0")))
        self.assertEqual(sorted(entry.stem for entry in self.registry.glob("*")), ["killed", "older", "running"])

    def test_private_output_does_not_publish_a_password_cut_at_the_log_limit(self):
        def truncated(engine, box, handle, *_args, **_kwargs):
            container.logged(io.BytesIO(b"password=ordinary-secret-phrase"), handle, cap=24)
            return 0

        with mock.patch.object(container, "attached", truncated), mock.patch.object(
                secret_mask, "masked", side_effect=lambda text, _: {"text": text, "found": 0}):
            result = self.run_operation(["exit", "0"], secret_env={"PASSWORD": "ordinary-secret-phrase"})
        self.assertNotIn(b"ordinary-secret", (self.out / "execute.log").read_bytes())
        self.assertTrue(any(g["kind"] == "output_withheld" for g in result["gaps"]))

    def test_private_output_never_exports_an_unchecked_text_in_an_unrecognised_format(self):
        def scan(text, name):
            return {"text": text.replace("extra-token", "***********"), "found": text.count("extra-token")}
        with mock.patch.object(secret_mask, "masked", scan):
            result = self.run_operation(["emit", "/out/failure.csv", "key,extra-token"],
                                        outputs=["/out"], secret_env={"PIN": "6732"})
        self.assertNotIn(str(self.out / "out/failure.csv"), result["outputs"])
        self.assertFalse((self.out / "out/failure.csv").exists())
        self.assertTrue(any(g["kind"] == "output_withheld" for g in result["gaps"]))

    def test_private_output_does_not_publish_a_private_path(self):
        with mock.patch.object(secret_mask, "masked", side_effect=lambda text, _: {"text": text, "found": 0}):
            result = self.run_operation(["emit", "/out/private-name.txt", "contents"],
                                        outputs=["/out"], secret_env={"PASSWORD": "private-name"})
        self.assertFalse(result["outputs"])
        self.assertNotIn("private-name", json.dumps(result))
        self.assertFalse(any("private-name" in p.name for p in self.out.rglob("*")))
        self.assertTrue(any(g["kind"] == "output_withheld" for g in result["gaps"]))

    def test_short_private_env_value_keeps_daodan_fixed_outputs_and_bounded_step_marks(self):
        """A short `.env` value like `0` (`microbin` `MICROBIN_DEFAULT_BURN_AFTER=0`) must not reject Daodan's own
        fixed `/daodan/out/app-0.json` filename or break bounded `@@daodan-step-<token>` parsing, while contents
        stay masked and project-invented filenames remain blocked."""
        with mock.patch.object(secret_mask, "masked", side_effect=lambda text, _: {"text": text, "found": 0}):
            result = self.run_operation(
                ["emit", "/out/app-0.json", json.dumps({"state": "ready", "seconds": 0})],
                outputs=["/out"], secret_env={"BURN_AFTER": "0"},
            )
        self.assertEqual(result["outputs"], [str(self.out / "out/app-0.json")])
        self.assertFalse(any(g["kind"] == "output_withheld" for g in result.get("gaps", ())))
        saved = json.loads((self.out / "out/app-0.json").read_text(encoding="utf-8"))
        self.assertEqual(saved["state"], "ready")
        self.assertEqual(saved["seconds"], "[user:BURN_AFTER]")

        token = "fe45ee2bf0c0"
        raw_log = (
            f"@@daodan-step-{token} begin 0\n"
            "Building microbin...\n"
            f"@@daodan-step-{token} end 0 0 54\n"
            f"@@daodan-step-{token} begin injected secret\n"
        )
        marks = container._bounded_step_marks(raw_log, token)
        self.assertEqual(marks, [f"@@daodan-step-{token} begin 0", f"@@daodan-step-{token} end 0 0 54"])
        masked_log = raw_log.replace("0", "[.env:BURN_AFTER]")
        [row] = container.stepped(masked_log, [{"declared_in": "ci.yml#0", "name": "Build"}], token, 600, marks=marks)
        self.assertEqual((row["outcome"], row["exit_code"], row["duration_seconds"]), ("exited", 0, 54))

    def test_a_run_without_private_values_masks_a_token_in_its_log_and_record_and_brings_its_outputs_as_printed(self):
        """A token can come from elsewhere than a `.env` file (an `.npmrc`, a URL in an error): what every run says is
        checked before it is kept, not only a run with private values: its log, its record and its result. The files
        it brings back are what Daodan's readers parse, so with no private value they come back as printed, whatever
        their format (`RunOutput`). The live chunks still go to the progress reader as they come
        (`module_runtime.Progress` reads only Daodan's bounded marks), once."""
        from secret_formats import BY_NAME

        token = BY_NAME["github-classic-pat"].value("container-output")
        line = f"npm ERR! 401 Unauthorized: token {token} was refused\n"
        attach = container.attached

        def print_token(engine, box, handle, *args, **kwargs):
            handle.write(line.encode())
            if send := kwargs.get("output"):
                send(b"DAODAN-MODULE 0 build 0\n")
            return attach(engine, box, handle, *args, **kwargs)

        for name, text in (("report.txt", line), ("unbound.jsonl", json.dumps({"said": line}) + "\n"),
                           ("broken.json", '{"said": "' + line)):
            with self.subTest(output=name):
                shutil.rmtree(self.out, ignore_errors=True)
                progress = []
                with mock.patch.object(container, "attached", print_token), \
                        container.phase_reporting(lambda phase, chunk: progress.append((phase, chunk))):
                    result = self.run_operation(["emit", f"/out/{name}", text], outputs=["/out"])
                self.assertEqual(result["state"], "done", result)
                self.assertEqual(result["outputs"], [str(self.out / "out" / name)])
                self.assertEqual((self.out / "out" / name).read_text(encoding="utf-8"), text)  # as printed
                said = [p.read_bytes() for p in self.out.rglob("*")  # the log and the record, beside the outputs
                        if p.is_file() and p.relative_to(self.out).parts[0] != "out"]
                self.assertEqual(len(said), 2)
                self.assertNotIn(token.encode(), json.dumps(result).encode() + b"".join(said))
                self.assertIn("npm ERR! 401 Unauthorized: token ", (self.out / "execute.log").read_text("utf-8"))
                live = [chunk for phase, chunk in progress if phase == "execute" and chunk]
                self.assertEqual(live[0], b"DAODAN-MODULE 0 build 0\n")  # as it came, not again with the whole log
                self.assertFalse(any(b"npm ERR!" in chunk for chunk in live))

    # Guarantee 2: a disposable copy, the project never written.
    def test_project_is_never_mounted_or_written_and_outputs_come_back(self):
        before = tree_digest(self.project)
        result = self.run_operation(["emit", "/out/result.txt", "hello"], outputs=["/out/result.txt"])
        self.assertEqual(result["state"], "done", result)
        self.assertEqual(result["exit_code"], 0)
        self.assertEqual(tree_digest(self.project), before)
        calls = self.calls()
        flat = [token for call in calls for token in call]
        for option in ("--volume", "--volumes-from"):
            self.assertNotIn(option, flat)
        # The one thing mounted is the run's own resolver volume: a name of the engine, never a path of the host.
        [volume] = [call[2] for call in calls if call[:2] == ["volume", "create"]]
        mounted = [call[index + 1] for call in calls for index, token in enumerate(call) if token in ("-v", "--mount")]
        self.assertEqual(mounted, [f"{volume}:/dns", "type=volume,src=" + volume
                                   + ",dst=/etc/resolv.conf,volume-subpath=resolv.conf,readonly"])
        self.assertEqual((self.out / "result.txt").read_text(), "hello")
        self.assertEqual(result["outputs"], [str(self.out / "result.txt")])

    def serve(self, *members: tuple[str, bytes | str, str]) -> None:
        """The tar the fake hands back for any output: (name, data or link target, kind)."""
        with tarfile.open(self.state / "served.tar", "w") as bundle:
            for name, data, kind in members:
                entry = tarfile.TarInfo(name)
                if kind == "file":
                    entry.size = len(data)
                    bundle.addfile(entry, io.BytesIO(data))
                    continue
                entry.type = {"dir": tarfile.DIRTYPE, "symlink": tarfile.SYMTYPE, "hardlink": tarfile.LNKTYPE,
                              "fifo": tarfile.FIFOTYPE, "device": tarfile.CHRTYPE}[kind]
                entry.linkname = data if kind in ("symlink", "hardlink") else ""
                bundle.addfile(entry)

    def test_named_outputs_skip_absent_files_and_never_request_the_parent(self):
        result = self.run_operation(["copy", "/work/src/app.js", "/out/app-0.json",
                                     "/work/src/app.js", "/out/other.json"], outputs={"/out": ["absent.log", "app-0.json"]})
        self.assertEqual(result["state"], "done", result)
        self.assertEqual(result["outputs"], [str(self.out / "out" / "app-0.json")])
        self.assertFalse((self.out / "out" / "other.json").exists())
        self.assertEqual([call[1].split(":", 1)[1] for call in self.calls() if call[0] == "cp" and call[-1] == "-"],
                         ["/out/absent.log", "/out/app-0.json"])

    def test_named_outputs_refuse_substitution_or_extra_members(self):
        named = ("app-0.json", b"{}", "file")
        extra = ("extra.json", b"{}", "file")
        for members in [(extra,), (named, extra), (named, named), (("app-0.json", "other", "symlink"),),
                        (("app-0.json", "", "dir"), ("app-0.json/extra", b"{}", "file"))]:
            with self.subTest(members=members):
                shutil.rmtree(self.out, ignore_errors=True)
                self.serve(*members)
                result = self.run_operation(["exit", "0"], outputs={"/out": ["app-0.json"]})
                self.assertEqual(result["state"], "failed", result)
                self.assertIn("expected one regular file", result["cause"])
                self.assertEqual(list((self.out / "out").iterdir()), [])

    def test_named_outputs_share_the_run_budget(self):
        with mock.patch.object(container, "OUTPUT_CAP", (self.project / "src/app.js").stat().st_size):
            result = self.run_operation(["copy", "/work/src/app.js", "/out/one.log", "/work/src/app.js", "/out/two.log"],
                                        outputs={"/out": ["one.log", "two.log"]})
        self.assertEqual(result["state"], "failed", result)
        self.assertIn("over the 0", result["cause"])
        self.assertEqual(result["outputs"], [str(self.out / "out" / "one.log")])
        self.assertFalse((self.out / "out" / "two.log").exists())

    def test_an_output_holding_anything_but_files_and_folders_is_refused(self):
        for kind, target in (("symlink", "../../outside"), ("symlink", "inside.txt"), ("hardlink", "out/a.txt"),
                             ("fifo", ""), ("device", "")):
            with self.subTest(kind=kind, target=target):
                shutil.rmtree(self.out, ignore_errors=True)
                self.serve(("out", "", "dir"), ("out/a.txt", b"a", "file"), ("out/odd", target, kind))
                result = self.run_operation(["exit", "0"], outputs=["/out"])
                self.assertEqual(result["state"], "failed", result)
                self.assertIn("not regular files", result["cause"])
                self.assertFalse((self.out / "out").exists())
                self.assertEqual([p.name for p in self.out.iterdir() if p.name.startswith(".incoming")], [])

    def test_outputs_are_summed_against_the_cap_before_anything_is_unpacked(self):
        self.serve(("out", "", "dir"), ("out/a.bin", b"x" * 600, "file"), ("out/b.bin", b"y" * 600, "file"))
        with mock.patch.object(container, "OUTPUT_CAP", 1000):
            result = self.run_operation(["exit", "0"], outputs=["/out"])
        self.assertEqual(result["state"], "failed", result)
        self.assertIn("1000", result["cause"])
        self.assertFalse((self.out / "out").exists())

    def test_an_archive_longer_than_the_cap_is_cut_while_it_streams(self):
        self.serve(("out", "", "dir"), ("out/a.bin", b"x" * 5000, "file"))
        with mock.patch.object(container, "OUTPUT_CAP", 1000), mock.patch.object(container, "STREAM_SLACK", 0):
            result = self.run_operation(["exit", "0"], outputs=["/out"])
        self.assertEqual(result["state"], "failed", result)
        self.assertIn("is over the 1000 bytes", result["cause"])
        self.assertFalse((self.out / "out").exists())

    def test_a_member_named_twice_is_refused(self):
        self.serve(("out", "", "dir"), ("out/a.txt", b"first", "file"), ("out/a.txt", b"second", "file"))
        result = self.run_operation(["exit", "0"], outputs=["/out"])
        self.assertEqual(result["state"], "failed", result)
        self.assertFalse((self.out / "out").exists())

    def test_an_output_never_replaces_a_file_already_in_the_output_folder(self):
        self.out.mkdir(parents=True, exist_ok=True)
        (self.out / "index.scip").write_bytes(b"earlier")
        self.serve(("index.scip", b"later", "file"))
        result = self.run_operation(["exit", "0"], outputs=["/out"])
        self.assertEqual(result["state"], "failed", result)
        self.assertEqual((self.out / "index.scip").read_bytes(), b"earlier")

    def test_an_output_never_replaces_a_file_of_the_run(self):
        self.serve((container.RECORD_NAME, b'{"phase": "forged"}\n', "file"))
        result = self.run_operation(["exit", "0"], outputs=["/out"])
        self.assertEqual(result["state"], "failed", result)
        rows = (self.out / container.RECORD_NAME).read_text(encoding="utf-8")
        self.assertNotIn("forged", rows)

    def bounded(self, outputs: list[str], seconds: int = 30) -> dict:
        """The operation bringing back `outputs`, which must end within `seconds`."""
        box = {}
        worker = threading.Thread(target=lambda: box.update(result=self.run_operation(["exit", "0"], outputs=outputs)),
                                  daemon=True)
        worker.start()
        worker.join(seconds)
        self.assertFalse(worker.is_alive(), f"the operation did not end within {seconds} s")
        return box["result"]

    def test_outputs_are_written_by_daodan_never_by_tarfile_extraction(self):
        refuse = mock.Mock(side_effect=AssertionError("tarfile extraction called"))
        with mock.patch.object(tarfile.TarFile, "extractall", refuse), \
                mock.patch.object(tarfile.TarFile, "extract", refuse):
            result = self.run_operation(["emit", "/out/r.txt", "hello"], outputs=["/out/r.txt"])
        self.assertEqual(result["state"], "done", result)
        self.assertEqual((self.out / "r.txt").read_text(), "hello")

    def test_an_output_naming_a_place_outside_its_folder_is_refused(self):
        for name in ("../escaped.txt", "out/../../escaped.txt", "/escaped.txt", "out\\..\\escaped.txt",
                     "C:escaped.txt", "out/CON", "out/trailing.", "out/a\x01b"):
            with self.subTest(name=name):
                shutil.rmtree(self.out, ignore_errors=True)
                self.serve(("out", "", "dir"), ("out/a.txt", b"a", "file"), (name, b"x", "file"))
                result = self.bounded(["/out"])
                self.assertEqual(result["state"], "failed", result)
                self.assertIn("name", result["cause"])
                self.assertFalse((self.out / "out").exists())
                self.assertEqual(list(self.scratch.rglob("escaped.txt")), [])
                self.assertFalse(Path("/escaped.txt").exists())
                self.assertEqual([p.name for p in self.out.iterdir() if p.name.startswith(".incoming")], [])

    def test_a_header_with_a_negative_size_fails_and_ends_on_any_python(self):
        for hook in ("_block", "_proc_pax", "_proc_gnulong"):  # the reader's methods Daodan guards, 3.12 to 3.14
            self.assertTrue(callable(getattr(tarfile.TarInfo, hook, None)), hook)
        (self.state / "served.tar").write_bytes(negative_size_tar())
        for label, block in (("this Python", tarfile.TarInfo._block), ("before the fix", unfixed_block)):
            with self.subTest(label), mock.patch.object(tarfile.TarInfo, "_block", block):
                shutil.rmtree(self.out, ignore_errors=True)
                result = self.bounded(["/out"])
                self.assertEqual(result["state"], "failed", result)
                self.assertIn("negative", result["cause"])
                self.assertFalse((self.out / "out").exists())

    def test_an_oversized_header_is_refused_before_it_is_parsed(self):
        for kind in ("pax", "gnu long name"):
            with self.subTest(kind):
                shutil.rmtree(self.out, ignore_errors=True)
                data = io.BytesIO()
                pax = kind == "pax"
                with tarfile.open(fileobj=data, mode="w",
                                  format=tarfile.PAX_FORMAT if pax else tarfile.GNU_FORMAT) as bundle:
                    entry = tarfile.TarInfo("out/a.txt" if pax else "out/" + "a" * (container.HEADER_CAP + 1))
                    entry.size = 1
                    if pax:
                        entry.pax_headers = {"comment": "1" * (container.HEADER_CAP + 1)}
                    bundle.addfile(entry, io.BytesIO(b"a"))
                (self.state / "served.tar").write_bytes(data.getvalue())
                result = self.bounded(["/out"])
                self.assertEqual(result["state"], "failed", result)
                self.assertIn("header", result["cause"])
                self.assertFalse((self.out / "out").exists())

    def test_out_dir_inside_the_project_is_refused(self):
        with self.assertRaises(ValueError):
            container.run_in_container(self.project, ["exit", "0"], image="fake/runtime:1",
                                       out_dir=self.project / "out", engine=self.engine)
        self.assertEqual(self.calls(), [])

    def test_out_dir_inside_daodan_own_untracked_store_is_accepted_and_left_out_of_the_copy(self):
        from daodan.core import run_store
        for bad in (self.project / ".daodan/map", self.project / ".random/out", self.project / ".github/store/runs/r1/out"):
            with self.assertRaises(ValueError):
                container.run_in_container(self.project, ["exit", "0"], image="fake/runtime:1",
                                           out_dir=bad, engine=self.engine)
        canonical = self.project / ".daodan/map/runs/r1/snapshot/premap-runs/noir"
        with mock.patch.object(container, "free_memory", return_value=64 * 2**30):
            done = container.run_in_container(self.project, ["exit", "0"], image="fake/runtime:1",
                                              out_dir=canonical, engine=self.engine)
        self.assertEqual(done["state"], "done", done)
        custom_root = self.project / ".my-store"
        custom_root.mkdir()
        (custom_root / run_store.STORE_MARKER).write_text(
            json.dumps({"schema": run_store.STORE_SCHEMA, "store": ".my-store"}), encoding="utf-8")
        with mock.patch.object(container, "free_memory", return_value=64 * 2**30):
            done_custom = container.run_in_container(self.project, ["exit", "0"], image="fake/runtime:1",
                                                     out_dir=custom_root / "runs/r1/out", engine=self.engine)
        self.assertEqual(done_custom["state"], "done", done_custom)
        _, kept, _, _ = container.carried(self.project)
        self.assertFalse([rel for rel, _, _ in kept if rel.startswith((".daodan/", ".my-store/"))])
        if self.git:
            tracked_file = self.project / ".daodan/map/tracked.txt"
            tracked_file.write_text("came with repo\n", encoding="utf-8")
            subprocess.run([self.git, "-C", str(self.project), "add", "-f", ".daodan/map/tracked.txt"], check=True)
            run_store._TRACKED.clear()
            with self.assertRaises(ValueError):
                container.run_in_container(self.project, ["exit", "0"], image="fake/runtime:1",
                                           out_dir=canonical, engine=self.engine)

    # Guarantee 2: only the snapshot perimeter enters the copy.
    def test_copy_holds_the_perimeter_without_what_git_ignores_and_no_file_is_left_out_for_its_name(self):
        if not self.git:
            self.skipTest("git is needed to ask what Git ignores")
        self.run_operation(["exit", "0"])
        name = self.ran()[0][self.ran()[0].index("--name") + 1]
        with tarfile.open(self.state / "containers" / name / "copy.tar") as bundle:
            names = sorted(member.name for member in bundle.getmembers() if member.isfile())
        self.assertEqual(names, ["work/.gitignore", "work/data/fixture.csv", "work/package.json", "work/src/app.js",
                                 "work/src/secrets.json"])

    def test_a_file_named_as_a_secret_is_in_the_copy_in_every_folder_tracked_or_not(self):
        """The owner's rule of 10 December 2026: what is in the project is in the copy. In the Kiri corpus (run
        48558041954) the copy left out by name what the build reads: atuin's `secrets.rs`, pocket-id's `secrets.go`,
        dex's test `*.pem`, the `.npmrc` with `legacy-peer-deps=true` of spring-boot-admin (`npm ci` failed)."""
        written = [".npmrc", "packages/app/.npmrc", ".pypirc", "tools/.netrc", "src/secrets.rs", "certs/test.pem",
                   "internal/credentials.go", ".aws/credentials"]
        for name in written:
            (self.project / name).parent.mkdir(parents=True, exist_ok=True)
            (self.project / name).write_text("legacy-peer-deps=true\n", encoding="utf-8")
        if self.git:
            git = [self.git, "-C", str(self.project)]
            subprocess.run([*git, "add", "-f", *written], check=True, capture_output=True)
        self.run_operation(["exit", "0"])
        name = self.ran()[0][self.ran()[0].index("--name") + 1]
        with tarfile.open(self.state / "containers" / name / "copy.tar") as bundle:
            names = [member.name for member in bundle.getmembers()]
        for one in written:
            self.assertIn(f"work/{one}", names)

    def test_copy_holds_what_git_tracks_in_dot_directories_with_the_mode_git_records(self):
        if not self.git:
            self.skipTest("git is needed to ask what Git tracks")
        written = {".mvn/wrapper/maven-wrapper.properties": "distributionUrl=x\n", ".mvn/jvm.config": "-Xmx1g\n",
                   "mvnw": "#!/bin/sh\n", ".mvn/cache/entry": "ignored by git\n", ".env": "TOKEN=abc\n"}
        for name, text in written.items():
            path = self.project / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        (self.project / "mvnw").chmod(0o755)
        with (self.project / ".gitignore").open("a", encoding="utf-8") as handle:
            handle.write(".mvn/cache/\n")
        git = [self.git, "-C", str(self.project)]
        subprocess.run([*git, "add", ".gitignore", ".mvn/wrapper/maven-wrapper.properties", ".mvn/jvm.config", ".env"],
                       check=True)
        subprocess.run([*git, "add", "--chmod=+x", "mvnw"], check=True)
        self.run_operation(["exit", "0"])
        [run] = [call for call in self.created() if container.PROXY_IMAGE not in call]  # not the .env reader's
        name = run[run.index("--name") + 1]
        with tarfile.open(self.state / "containers" / name / "copy.tar") as bundle:
            files = {member.name: member.mode for member in bundle.getmembers() if member.isfile()}
            env_body = bundle.extractfile("work/.env").read().decode("utf-8")
        self.assertEqual(sorted(files), ["work/.env", "work/.gitignore", "work/.mvn/jvm.config",
                                         "work/.mvn/wrapper/maven-wrapper.properties", "work/data/fixture.csv",
                                         "work/mvnw", "work/package.json", "work/src/app.js", "work/src/secrets.json"])
        self.assertEqual(env_body, f"TOKEN=./daodan-dotenv-{b'.env'.hex()}-{b'TOKEN'.hex()}\n")
        self.assertEqual(files["work/mvnw"], 0o755)
        self.assertEqual(files["work/.mvn/jvm.config"], 0o644)

    def test_a_tracked_link_into_the_project_is_copied_as_that_link_and_one_out_of_it_is_a_gap(self):
        """python-semver: tests/coerce.py is a link Git tracks to docs/advanced/coerce.py, and the tests
        import it. A tracked link whose target lies inside the project enters the copy as that link, never followed;
        one whose target lies outside it (above it, or an absolute path) stays out, a gap of the run naming the link
        and its target. Where Git checks a link out as a small file holding its target (core.symlinks false, as on
        Windows), the copy holds the link all the same."""
        if not self.git:
            self.skipTest("git is needed to ask what Git tracks")
        (self.project / "docs/advanced").mkdir(parents=True)
        (self.project / "docs/advanced/coerce.py").write_text("def coerce(): pass\n", encoding="utf-8")
        (self.project / "tests").mkdir()
        links = {"tests/coerce.py": "../docs/advanced/coerce.py", "tests/plain.py": "../docs/advanced/coerce.py",
                 "tests/up.py": "../../outside.py", "tests/root.py": "/etc/passwd", "docs/all": "advanced"}
        git = [self.git, "-C", str(self.project)]
        for name, target in links.items():
            path = self.project / name
            if name == "tests/plain.py":
                path.write_text(target, encoding="utf-8")  # as Git writes a link it cannot make
            else:
                os.symlink(target, path)
            blob = subprocess.run([*git, "hash-object", "-w", "--stdin"], input=target, capture_output=True,
                                  text=True, check=True).stdout.strip()
            subprocess.run([*git, "update-index", "--add", "--cacheinfo", f"120000,{blob},{name}"], check=True)
        subprocess.run([*git, "add", "docs/advanced/coerce.py"], check=True)
        result = self.run_operation(["exit", "0"])
        name = self.ran()[0][self.ran()[0].index("--name") + 1]
        with tarfile.open(self.state / "containers" / name / "copy.tar") as bundle:
            members = {member.name: member for member in bundle.getmembers()}
        copied = {name: member.linkname for name, member in members.items() if member.issym()}
        self.assertEqual(copied, {"work/tests/coerce.py": "../docs/advanced/coerce.py",
                                  "work/tests/plain.py": "../docs/advanced/coerce.py", "work/docs/all": "advanced"})
        self.assertTrue(members["work/docs/advanced/coerce.py"].isfile() and members["work/tests"].isdir())
        self.assertNotIn("work/tests/up.py", members)
        self.assertNotIn("work/tests/root.py", members)
        self.assertEqual([(gap["kind"], gap["path"], gap["target"]) for gap in result["gaps"]
                          if gap["kind"] == "link_outside"], [
            ("link_outside", "tests/root.py", "/etc/passwd"), ("link_outside", "tests/up.py", "../../outside.py")])
        self.assertIn("../../outside.py", [gap for gap in result["gaps"] if gap["kind"] == "link_outside"][1]["detail"])

    def test_a_work_tree_git_does_not_answer_for_is_a_gap_not_a_copy_of_ignored_files(self):
        (self.project / ".git").mkdir(exist_ok=True)
        refusing = self.scratch / ("git.cmd" if os.name == "nt" else "git")
        script = "import sys; sys.stderr.write('fatal: detected dubious ownership'); sys.exit(128)"
        if os.name == "nt":
            refusing.write_text(f'@"{sys.executable}" -c "{script}"\r\n')
        else:
            refusing.write_text(f'#!/bin/sh\nexec "{sys.executable}" -c "{script}"\n')
            refusing.chmod(0o755)
        for git in (None, str(refusing)):
            with self.subTest(git=git), mock.patch.object(container, "git_executable", return_value=git):
                result = self.run_operation(["exit", "0"])
                self.assertEqual(result["state"], "gap", result)
                self.assertIn("Git", result["cause"])
                self.assertTrue(result["remedy"])
        self.assertEqual(self.created(), [])

    def test_a_project_outside_any_work_tree_is_copied_without_git(self):
        loose = self.scratch / "loose"
        (loose / "src").mkdir(parents=True)
        (loose / "src" / "a.py").write_text("x = 1\n", encoding="utf-8")
        with mock.patch.object(container, "git_executable", return_value=None), \
                mock.patch.object(container, "free_memory", return_value=64 * 2**30):
            result = container.run_in_container(loose, ["exit", "0"], image="fake/runtime:1", out_dir=self.out,
                                                engine=self.engine)
        self.assertEqual(result["state"], "done", result)

    def test_inputs_reach_the_container_at_their_own_paths(self):
        tool = self.scratch / "served" / "tool.zip"
        tool.parent.mkdir()
        tool.write_bytes(b"the distribution")
        result = self.run_operation(["exit", "0"], inputs={"/daodan/tools/tool.zip": tool})
        self.assertEqual(result["state"], "done", result)
        name = self.ran()[0][self.ran()[0].index("--name") + 1]
        self.assertEqual((self.state / "containers" / name / "fs" / "daodan/tools/tool.zip").read_bytes(),
                         b"the distribution")

    def test_inputs_are_asked_for_only_once_an_engine_answers_and_may_be_a_gap(self):
        asked = []

        def refuse():
            asked.append(1)
            raise container.Gap("the wrapper names a host that is not the distribution site", "fix the wrapper")

        with mock.patch.object(container, "find_engine", side_effect=container.Gap("no engine", "start one")), \
                mock.patch.object(container, "free_memory", return_value=64 * 2**30):
            result = container.run_in_container(self.project, ["exit", "0"], image="fake/runtime:1", out_dir=self.out,
                                                inputs=refuse)
        self.assertEqual((result["state"], result["cause"], asked), ("gap", "no engine", []))
        result = self.run_operation(["exit", "0"], prepare=["exit", "0"], inputs=refuse)
        self.assertEqual((result["state"], result["remedy"], asked), ("gap", "fix the wrapper", [1]))
        self.assertEqual(self.created(), [])
        rows = (self.out / container.RECORD_NAME).read_text(encoding="utf-8").splitlines()
        self.assertEqual(json.loads(rows[-1])["outcome"], "gap")

    def test_engine_without_host_bridge_isolation_leaves_a_gap_before_running(self):
        """Only Kiri 0.3.0 or later, Daodan's engine, keeps the host off the run's bridge: an engine without a `Kiri`
        server component stops with `gateway_open` whatever API it reports, Docker Engine 28's 1.48 among them."""
        for said in ("1.48", "1.51", "1.47", "1.41", "linux", ""):
            with self.subTest(said=said):
                (self.state / "calls.jsonl").unlink(missing_ok=True)
                fake = self.scratch / "fake_old.py"
                fake.write_text(FAKE_CLI.replace('"1.48" if', f'"{said}" if').replace('"Kiri=0.4.0" if kiri',
                                                                                      '"Engine=28.0.0" if kiri'),
                                encoding="utf-8")
                old = container.Engine("old", (sys.executable, str(fake), str(self.state)))
                with mock.patch.object(container, "free_memory", return_value=64 * 2**30):
                    result = container.run_in_container(self.project, ["exit", "0"], prepare=["exit", "0"],
                                                        image="fake/runtime:1", out_dir=self.out, engine=old)
                self.assertEqual(result["state"], "gap", result)
                self.assertEqual([call for call in self.calls() if call[:2] == ["network", "create"]], [])
                self.assertEqual(self.ran(), [])
                [gap] = [gap for gap in result.get("gaps") or () if gap["kind"] == "gateway_open"]
                self.assertEqual((gap["engine"], gap["api"]), ("old", said or "unknown"))
                self.assertIn("cannot isolate the host", gap["detail"])
                self.assertIn("Kiri 0.3.0", gap["remedy"])
                self.assertNotIn("Docker", gap["remedy"])

    def test_kiri_0_3_0_or_newer_isolates_the_internal_network_whatever_api_it_advertises(self):
        """Kiri advertises API 1.47 up to 0.3.3 and 1.48 from 0.3.4, puts its own semver in `Server.Components`
        (`Kiri`), and takes the host's address off `--internal` bridges via `gateway_mode_ipv4=isolated`. Older Kiri
        (0.2.x), pre-releases and engines without a `Kiri` component stop with `gateway_open`."""
        option = ["--opt", "com.docker.network.bridge.gateway_mode_ipv4=isolated"]
        cases = (
            ("Engine=27.5.1\nKiri=0.3.0\n", True),
            ("Engine=27.5.1\nKiri=0.3.1\n", True),
            ("Engine=28.0.0\nKiri=0.4.0\n", True),
            ("Engine=28.0.0\nKiri=1.0.0\n", True),
            ("Engine=27.5.1\nKiri=0.3.0+build.1\n", True),
            ("Engine=27.5.1\nKiri=0.2.0\n", False),
            ("Engine=27.5.1\nKiri=0.2.1\n", False),
            ("Engine=27.5.1\nKiri=0.3.0-rc.1\n", False),
            ("Engine=27.5.1\n", False),
        )
        for output, isolated in cases:
            with self.subTest(output=output):
                (self.state / "calls.jsonl").unlink(missing_ok=True)
                fake = self.scratch / "fake_kiri.py"
                fake.write_text(FAKE_CLI.replace('"Kiri=0.4.0" if kiri', f"{output!r} if kiri"), encoding="utf-8")
                engine = container.Engine("kiri-probe", (sys.executable, str(fake), str(self.state)))
                with mock.patch.object(container, "free_memory", return_value=64 * 2**30):
                    result = container.run_in_container(self.project, ["exit", "0"], prepare=["exit", "0"],
                                                        image="fake/runtime:1", out_dir=self.out, engine=engine)
                self.assertEqual(result["state"], "done" if isolated else "gap", result)
                networks = [call for call in self.calls() if call[:2] == ["network", "create"]]
                gaps = [gap for gap in result.get("gaps") or () if gap["kind"] == "gateway_open"]
                if isolated:
                    [created] = networks
                    self.assertEqual(created[:-1], ["network", "create", "--internal", "--ipv6=false", *option])
                    self.assertEqual(gaps, [])
                else:
                    self.assertEqual(networks, [])
                    self.assertEqual(self.ran(), [])
                    [gap] = gaps
                    self.assertEqual((gap["engine"], gap["api"]), ("kiri-probe", "1.48"))
                    self.assertIn("Kiri 0.3.0", gap["remedy"])

    # Guarantee 3: the preparation and the execution reach out only through the proxy (`T1.F.3`).
    def test_the_preparation_and_the_execution_reach_only_the_proxy(self):
        result = self.run_operation(["exit", "0"], prepare=["exit", "0"], registries=("registry.npmjs.org",))
        self.assertEqual(result["state"], "done", result)
        calls = self.calls()
        internal = [call for call in calls if call[:2] == ["network", "create"]]
        self.assertEqual(len(internal), 1)
        network = internal[0][-1]
        # No way out, no IPv6, and no address of the host on the bridge: the gateway is no way to the host.
        self.assertEqual(internal[0], ["network", "create", "--internal", "--ipv6=false", "--opt",
                                       "com.docker.network.bridge.gateway_mode_ipv4=isolated", network])
        self.assertIn(["version", "--format", "{{.Server.APIVersion}}"], calls)
        proxy, prepare, execute = self.created()
        self.assertNotIn("--network", proxy)
        self.assertEqual(proxy[3:9], ["--cap-drop", "ALL", "--user", "65532:65532", "--security-opt",
                                      "no-new-privileges"])  # Daodan's own code: no capability, not root
        self.assertIn("registry.npmjs.org", proxy)
        self.assertIn(["network", "connect", "--alias", "proxy", network, proxy[proxy.index("--name") + 1]], calls)
        self.assertEqual(prepare[prepare.index("--network") + 1], network)
        self.assertEqual(execute[execute.index("--network") + 1], network)  # the same network, the same proxy
        # No program is told about the proxy: both ask it for every name, through the same file.
        self.assertEqual(self.resolver_of(prepare), self.resolver_of(execute))
        self.assertNotIn(["network", "disconnect"], [call[:2] for call in calls])
        self.assertLess(calls.index(["rm", "-f", execute[execute.index("--name") + 1]]),
                        calls.index(["rm", "-f", proxy[proxy.index("--name") + 1]]))  # the proxy outlives the run
        self.assertIn("fake/runtime:1", prepare)
        self.assertIn("fake/runtime:1", execute)
        self.assertEqual([call for call in calls if call[0] in ("commit", "rmi", "image")], [])
        copied = [call[2].split(":")[0] for call in calls if call[:2] == ["cp", "-"]]
        self.assertEqual(copied, [*self.writers(), prepare[2]])  # the resolver's file, then the copy, once
        self.assertIn(["network", "rm", network], calls)

    def test_a_run_without_a_preparation_is_behind_the_proxy_and_its_refusals_are_requests(self):
        """The owner's decision of 28 November 2026: every run has network, behind Daodan's firewall. A run with no
        preparation (an analyzer's, an observer's) makes the internal network and its proxy before its execution, and a
        host the proxy refused there is a request as in a preparation."""
        (self.state / "refused.log").write_text('@@daodan-refused {"host": "git.example.com", "port": "443"}\n',
                                                encoding="utf-8")
        result = self.run_operation(["exit", "0"])
        self.assertEqual(result["state"], "done", result)
        calls = self.calls()
        [internal] = [call for call in calls if call[:2] == ["network", "create"]]
        network = internal[-1]
        proxy, execute = self.created()
        self.assertIn(container.PROXY_IMAGE, proxy)
        self.assertEqual(execute[execute.index("--network") + 1], network)
        self.resolver_of(execute)
        self.assertLess(calls.index(proxy), calls.index(execute))
        self.assertEqual([row["host"] for row in result["asked"]], ["git.example.com"])
        self.assertEqual([row["host"] for row in egress.pending(str(self.project))], ["git.example.com"])
        self.assertIn(["network", "rm", network], calls)

    def test_the_preparation_hands_its_state_to_execution_in_two_named_volumes(self):
        seen, real = [], container.cli

        def spy(engine, *args, **options):
            if args[:2] == ("volume", "create"):  # the name is on record before the volume exists
                seen.append(any(args[2] in entry.read_text(encoding="utf-8") for entry in self.registry.glob("*")))
            return real(engine, *args, **options)

        with mock.patch.object(container, "cli", spy):
            result = self.run_operation(
                ["copy", "/daodan/state/built.txt", "/out/built.txt", "/work/src/app.js", "/out/app.js"],
                prepare=["emit", "/daodan/state/built.txt", "built"], outputs=["/out"])
        self.assertEqual(result["state"], "done", result)
        self.assertEqual((self.out / "out/built.txt").read_text(), "built")
        self.assertEqual((self.out / "out/app.js").read_text(), "export const run = () => 1;\n")
        work, state = self.volumes()
        self.assertRegex(work, r"^daodan-work-[0-9a-f]{12}$")
        self.assertEqual(state, "daodan-state-" + work.rsplit("-", 1)[1])
        self.assertEqual(seen, [True, True, True])  # the resolver's volume too
        proxy, prepare, execute = self.created()
        self.assertEqual(self.mounts(proxy), [])
        for call in (prepare, execute):
            self.assertEqual(self.mounts(call), [f"{work}:/work", f"{state}:/daodan/state"])
        calls = self.calls()
        removed = [index for index, call in enumerate(calls) if call[:2] == ["volume", "rm"]]
        self.assertEqual([calls[index][2] for index in removed], [work, state, self.resolver_of(execute)])
        self.assertGreater(removed[0], calls.index(["rm", "-f", execute[execute.index("--name") + 1]]))
        self.assertEqual(list(self.registry.glob("*")), [])

    def test_a_restore_runs_as_nobody_after_its_tools_install_as_root_without_the_work_volume(self):
        """`T3.A.6b`: the copy goes into the volumes, given to 65532 by Daodan's `chown` alone (root, CHOWN only, no
        network); the recipes of `NEEDS` run as root on the state volume alone, with their capabilities and CHOWN; the
        restore runs as 65532 with no capability."""
        tools = {"lines": ["emit-tools"], "caps": ["CHOWN", "FOWNER"]}
        result = self.run_operation(["exit", "0"], prepare=["emit", "/daodan/state/restored", "yes"], tools=tools,
                                    inputs={"/daodan/state/in/tool.tgz": self.project / "package.json"})
        self.assertEqual(result["state"], "done", result)
        owned, _proxy, made, prepare, execute = self.created()
        work, state = self.mounts(prepare)
        self.assertEqual(owned[3:7], ["--cap-drop", "ALL", "--cap-add", "CHOWN"])
        self.assertEqual(owned[owned.index("--network") + 1], "none")
        self.assertEqual(json.loads((self.state / "containers" / owned[2] / "command.json").read_text()),
                         ["chown", "-R", "65532:65532", "/work"])  # the state: the tools' to give
        self.assertEqual(self.mounts(owned), [work, state])
        self.assertEqual(made[3:9], ["--cap-drop", "ALL", "--cap-add", "CHOWN", "--cap-add", "FOWNER"])
        self.assertEqual(self.mounts(made), [state])  # no /work: no file of the project
        script = json.loads((self.state / "containers" / made[2] / "command.json").read_text())[-1]
        self.assertEqual(script.splitlines()[2:], ["emit-tools", "chown -R 65532:65532 /daodan/state"])
        self.assertEqual(made[made.index("--network") + 1], prepare[prepare.index("--network") + 1])
        self.assertEqual(prepare[3:7], ["--cap-drop", "ALL", "--user", "65532:65532"])
        self.assertNotIn("--user", execute)
        self.assertEqual(execute[3:7], ["--cap-drop", "ALL", "--cap-add", "DAC_OVERRIDE"])
        copied = [call[2].split(":")[0] for call in self.calls() if call[:2] == ["cp", "-"]]
        self.assertEqual(copied, [owned[2], *self.writers()])  # the copy goes in once, given to 65532
        self.assertIn("started " + made[2], (self.out / "prepare.log").read_text())
        self.assertIn("started " + prepare[2], (self.out / "prepare.log").read_text())

    def test_the_execution_writes_a_copy_given_to_nobody_whoever_ran_the_preparation(self):
        """umami, sveltekit-realworld, astro-paper (`benchmarks/ui-flows-auth`): the copy and the state are 65532's
        after `own` or the Node clone, also when the preparation runs as root (a kept image, the CI's steps, no
        tools). The execution is root: without DAC_OVERRIDE its build or app cannot write its checkout or its HOME
        (EACCES). A copy that stays root's needs none."""
        from daodan.core import node_preparation
        writes = ["--cap-drop", "ALL", "--cap-add", "DAC_OVERRIDE"]
        result = self.run_operation(["exit", "0"], prepare=["exit", "0"], tools={"lines": [], "caps": []},
                                    keep_root=True)
        self.assertEqual(result["state"], "done", result)
        owned, _proxy, prepare, execute = self.created()
        self.assertEqual(owned[3:7], ["--cap-drop", "ALL", "--cap-add", "CHOWN"])
        self.assertNotIn("--user", prepare)  # root: the image it installs into is kept
        self.assertEqual(execute[3:7], writes)
        with mock.patch.object(node_preparation, "clone", return_value=(None, [])) as cloned:
            result = self.run_operation(["exit", "0"], prepare=["exit", "0"], node_restore={"script": "restore"})
        self.assertEqual(result["state"], "done", result)
        cloned.assert_called_once()
        prepare, execute = self.created()[-2:]
        self.assertNotIn("--user", prepare)
        self.assertEqual(execute[3:7], writes)
        result = self.run_operation(["exit", "0"], prepare=["exit", "0"])
        self.assertEqual(result["state"], "done", result)
        self.assertNotIn("DAC_OVERRIDE", self.created()[-1])  # root's own copy

    def test_a_restore_whose_tools_fail_stops_before_it_runs(self):
        with mock.patch.object(container, "free_memory", return_value=64 * 2**30), \
                mock.patch.object(container, "tool_phase", return_value={
                    "phase": "tools", "outcome": "exited", "exit_code": 1, "log": str(self.out / "prepare.log")}):
            result = self.run_operation(["exit", "0"], prepare=["exit", "0"], tools={"lines": ["x"], "caps": []})
        self.assertEqual(result["state"], "failed")
        self.assertIn("the tools did not install", result["cause"])
        self.assertEqual(len(self.created()), 2)  # the proxy and `own`: no restore, no execution

    def test_the_lifecycle_scripts_run_after_the_preparation_behind_its_proxy_as_its_user(self):
        """`T3.A.6d`: `generate` (`preparation.rebuild`) runs in a phase of its own after the preparation, behind the
        same proxy (`T1.F.3`), with its volumes and its user, its output in `prepare.log`; a preparation that fails has
        none."""
        result = self.run_operation(["exit", "0"], prepare=["exit", "0"], generate="npm rebuild")
        self.assertEqual(result["state"], "done", result)
        _proxy, prepare, made, execute = self.created()
        self.assertTrue(prepare[prepare.index("--network") + 1].startswith("daodan-net-"))
        self.assertEqual(made[made.index("--network") + 1], prepare[prepare.index("--network") + 1])
        self.assertEqual(self.resolver_of(made), self.resolver_of(prepare))
        self.assertEqual(self.mounts(made), self.mounts(prepare))
        self.assertEqual(made[3:made.index("--network")], prepare[3:prepare.index("--network")])
        self.assertEqual(json.loads((self.state / "containers" / made[2] / "command.json").read_text()),
                         ["sh", "-c", "npm rebuild"])
        self.assertIn("started " + made[2], (self.out / "prepare.log").read_text())
        self.assertIn("started " + execute[2], (self.out / "execute.log").read_text())
        (self.state / "calls.jsonl").unlink()
        result = self.run_operation(["exit", "0"], prepare=["exit", "3"], generate="npm rebuild")
        self.assertEqual(result["state"], "failed")
        self.assertEqual(len(self.created()), 2)  # the proxy and the preparation

    def test_the_volumes_are_removed_by_name_after_a_failed_preparation_or_a_timeout(self):
        for prepare, command, timeout in ((["exit", "3"], ["exit", "0"], 600), (["exit", "0"], ["sleep", "30"], 2)):
            with self.subTest(prepare=prepare, command=command):
                held = len(self.volumes())
                result = self.run_operation(command, prepare=prepare, timeout=timeout)
                self.assertEqual(result["state"], "failed" if prepare == ["exit", "3"] else "timeout")
                made = self.volumes()[held:]
                self.assertEqual(len(made), 2)
                self.assertEqual([call[2] for call in self.calls() if call[:2] == ["volume", "rm"]
                                  and "-dns-" not in call[2]][-2:], made)
                self.assertFalse((self.state / "volumes" / made[0]).exists())
                self.assertEqual(list(self.registry.glob("*")), [])

    def test_a_volume_that_cannot_be_removed_stays_on_record(self):
        real = container.cli

        def stuck(engine, *args, **options):
            if args[:2] == ("volume", "rm"):
                return subprocess.CompletedProcess([*engine.argv, *args], 1, b"", b"volume is in use")
            return real(engine, *args, **options)

        with mock.patch.object(container, "cli", stuck):
            self.run_operation(["exit", "0"], prepare=["exit", "0"])
        entries = [json.loads(entry.read_text(encoding="utf-8")) for entry in self.registry.glob("*")]
        self.assertEqual([entry["volumes"] for entry in entries],  # the resolver's too
                         [[call[2] for call in self.calls() if call[:2] == ["volume", "create"]]])
        self.assertEqual((entries[0]["engine"], entries[0]["pid"]), ("fake", 0))

    def test_a_reused_pid_does_not_inherit_the_previous_runs_resources(self):
        from daodan.core import engine_pass

        entry = self.registry / "old.json"
        name = "daodan-state-aaaaaaaaaaaa"
        with mock.patch.object(engine_pass, "_process_started", return_value="previous:42"):
            container.record_volumes(entry, self.engine.name, os.getpid(), [name])
            container.sweep(self.engine)
            self.assertTrue(entry.exists())
        with mock.patch.object(engine_pass, "_process_started", return_value=None):
            container.sweep(self.engine)
            self.assertTrue(entry.exists())
        with mock.patch.object(engine_pass, "_process_started", return_value="current:42"), \
                mock.patch.object(container, "_removed", return_value=False) as remove:
            container.sweep(self.engine)
            remove.assert_called_once_with(self.engine, "volume", name)
        self.assertEqual(json.loads(entry.read_text())["pid"], 0)
        with mock.patch.object(container, "_removed", return_value=True):
            container.sweep(self.engine)
        self.assertFalse(entry.exists())

    def test_the_volumes_a_killed_run_left_are_removed_by_name_at_the_next_run(self):
        dead = int(subprocess.run([sys.executable, "-c", "import os; print(os.getpid())"], capture_output=True,
                                  text=True, check=True).stdout)
        entries = {"killed": ("fake", dead, ["daodan-work-aaaaaaaaaaaa", "daodan-state-aaaaaaaaaaaa"]),
                   "running": ("fake", os.getpid(), ["daodan-work-bbbbbbbbbbbb", "daodan-state-bbbbbbbbbbbb"]),
                   "other-engine": ("docker", dead, ["daodan-work-cccccccccccc"]),
                   "not-daodan": ("fake", dead, ["projectdb", "daodan-state-dddddddddddd"])}
        self.registry.mkdir()
        for token, (engine, pid, names) in entries.items():
            (self.registry / f"{token}.json").write_text(json.dumps({"engine": engine, "pid": pid, "volumes": names}),
                                                         encoding="utf-8")
            for name in names:
                (self.state / "volumes" / name).mkdir(parents=True)
        result = self.run_operation(["exit", "0"])
        self.assertEqual(result["state"], "done", result)
        volume_calls = [call for call in self.calls() if call[0] == "volume" and "-dns-" not in call[2]]  # not its own
        self.assertEqual(sorted(call[2] for call in volume_calls if call[1] == "rm"),
                         ["daodan-state-aaaaaaaaaaaa", "daodan-state-dddddddddddd", "daodan-work-aaaaaaaaaaaa"])
        self.assertEqual({call[1] for call in volume_calls} - {"rm", "inspect"}, set())
        self.assertFalse(any("projectdb" in call for call in self.calls()))
        self.assertEqual(sorted(entry.stem for entry in self.registry.glob("*")), ["other-engine", "running"])
        self.assertTrue((self.state / "volumes" / "projectdb").is_dir())

    def test_an_input_outside_the_volumes_or_an_output_inside_them_is_refused(self):
        tool = self.scratch / "tool.zip"
        tool.write_bytes(b"the distribution")
        with self.assertRaises(ValueError):  # it would stay in the preparation's container
            self.run_operation(["exit", "0"], prepare=["exit", "0"], inputs={"/app/tool.zip": tool})
        with self.assertRaises(ValueError):  # the engine cannot copy a file out of a volume
            self.run_operation(["exit", "0"], prepare=["exit", "0"], outputs=["/daodan/state/out"])
        self.assertEqual(self.created(), [])
        self.assertEqual(self.volumes(), [])

    def test_home_is_in_the_state_volume_unless_the_caller_gives_it(self):
        self.run_operation(["exit", "0"], prepare=["exit", "0"])
        self.run_operation(["exit", "0"], prepare=["exit", "0"], env={"HOME": "/root"})
        self.run_operation(["exit", "0"])
        homes = [[token for token in call if token.startswith("HOME=")] for call in self.created()
                 if "--network" in call]
        self.assertEqual(homes, [["HOME=/daodan/state/home"]] * 2 + [["HOME=/root"]] * 2 + [[]])

    def test_a_kept_root_hands_execution_everything_the_preparation_wrote_and_goes_by_name(self):
        """A Dockerfile's build stage installs into the image's own folders (`apk add` into /usr): with
        `keep_root`, execution starts from the preparation's container committed as `daodan-prepared-<token>`,
        on record before it exists, behind the same proxy, and the image is removed by name at the end."""
        seen, real = [], container.cli

        def spy(engine, *args, **options):
            if args[:1] == ("commit",):
                seen.append(any(args[2] in entry.read_text(encoding="utf-8") for entry in self.registry.glob("*")))
            return real(engine, *args, **options)

        with mock.patch.object(container, "cli", spy):
            result = self.run_operation(["copy", "/usr/lib/built.txt", "/out/built.txt"], outputs=["/out/built.txt"],
                                        prepare=["emit", "/usr/lib/built.txt", "installed"], keep_root=True)
        self.assertEqual(result["state"], "done", result)
        self.assertEqual((self.out / "built.txt").read_text(), "installed")
        calls = self.calls()
        [commit] = [call for call in calls if call[0] == "commit"]
        image = commit[2]
        self.assertRegex(image, r"^daodan-prepared-[0-9a-f]{12}$")
        self.assertEqual(seen, [True])
        _proxy, prepare, execute = self.created()
        self.assertEqual(commit[1], prepare[prepare.index("--name") + 1])
        self.assertIn(image, execute)
        self.assertEqual(execute[execute.index("--network") + 1], prepare[prepare.index("--network") + 1])
        self.assertLess(calls.index(commit), calls.index(["rm", "-f", commit[1]]))
        self.assertIn(["image", "rm", "-f", image], calls)
        self.assertFalse((self.state / "images" / image).exists())
        rows = [json.loads(line) for line in (self.out / container.RECORD_NAME).read_text().splitlines()]
        self.assertEqual([(r.get("image"), r.get("from")) for r in rows if r.get("phase") == "execute"],
                         [(image, "fake/runtime:1")])  # the record names the pinned base it came from
        self.assertEqual(list(self.registry.glob("*")), [])

    def test_an_engine_that_cannot_commit_a_container_is_a_gap_with_its_answer(self):
        (self.state / "no-commit").write_text("", encoding="utf-8")
        result = self.run_operation(["exit", "0"], prepare=["exit", "0"], keep_root=True)
        self.assertEqual(result["state"], "gap", result)
        self.assertIn("'commit' is not a docker command", result["cause"])
        self.assertEqual(len(self.created()), 2)  # the proxy and the preparation: no execution
        self.assertEqual(list(self.registry.glob("*")), [])

    def test_the_prepared_images_a_killed_run_left_are_removed_by_name_at_the_next_run(self):
        dead = int(subprocess.run([sys.executable, "-c", "import os; print(os.getpid())"], capture_output=True,
                                  text=True, check=True).stdout)
        self.registry.mkdir()
        (self.registry / "killed.json").write_text(json.dumps({
            "engine": "fake", "pid": dead, "volumes": ["daodan-work-aaaaaaaaaaaa"],
            "images": ["daodan-prepared-aaaaaaaaaaaa", "project/app:1"]}), encoding="utf-8")
        (self.state / "volumes" / "daodan-work-aaaaaaaaaaaa").mkdir(parents=True)
        self.assertEqual(self.run_operation(["exit", "0"])["state"], "done")
        calls = self.calls()
        self.assertIn(["image", "rm", "-f", "daodan-prepared-aaaaaaaaaaaa"], calls)
        self.assertFalse(any("project/app:1" in call for call in calls))
        self.assertEqual(list(self.registry.glob("*")), [])

    def test_each_container_and_network_of_a_run_is_on_record_before_it_exists_and_off_it_at_the_end(self):
        """A run that is killed runs no `finally`: what it made is removed by the next run, by the names on record."""
        seen, real = [], container.cli

        def on_record(kind: str, name: str) -> bool:
            return any(name in json.loads(entry.read_text(encoding="utf-8")).get(kind, ())
                       for entry in self.registry.glob("*.json"))

        def spy(engine, *args, **options):
            if args[:1] == ("create",):
                seen.append(("containers", on_record("containers", args[args.index("--name") + 1])))
            if args[:2] == ("network", "create"):
                seen.append(("networks", on_record("networks", args[-1])))
            return real(engine, *args, **options)

        with mock.patch.object(container, "cli", spy):
            result = self.run_operation(["exit", "0"], prepare=["exit", "0"])
        self.assertEqual(result["state"], "done", result)
        self.assertEqual(seen, [("networks", True), *[("containers", True)] * 4])  # proxy, its writer, the two phases
        self.assertEqual(list(self.registry.glob("*")), [])
        self.assertEqual(self.run_operation(["exit", "0"])["state"], "done")  # without volumes too
        self.assertEqual(list(self.registry.glob("*")), [])

    def test_the_containers_and_networks_a_killed_run_left_are_removed_by_name_at_the_next_run(self):
        """Containers first, running or not, then the network and the volumes they hold; only names of Daodan's own
        shape, and nothing of a process that lives. An entry that cannot be emptied keeps what is still there."""
        dead = int(subprocess.run([sys.executable, "-c", "import os; print(os.getpid())"], capture_output=True,
                                  text=True, check=True).stdout)
        boxes = ["daodan-aaaaaaaaaaaa", "daodan-proxy-aaaaaaaaaaaa", "daodan-pod-aaaaaaaaaaaa",
                 "daodan-svc-aaaaaaaaaaaa-0", "daodan-dotenv-aaaaaaaaaaaa", "daodan-bkd-aaaaaaaaaaaa",
                 "daodan-bctl-aaaaaaaaaaaa"]
        self.registry.mkdir()
        (self.registry / "killed.json").write_text(json.dumps({
            "engine": "fake", "pid": dead, "volumes": ["daodan-work-aaaaaaaaaaaa"],
            "containers": [*boxes, "projectdb", "daodan-app-aaaaaaaaaaaa", "daodan-aaaaaaaaaaaa -v"],
            "networks": ["daodan-net-aaaaaaaaaaaa", "bridge"]}), encoding="utf-8")
        (self.registry / "running.json").write_text(json.dumps({
            "engine": "fake", "pid": os.getpid(), "volumes": [], "containers": ["daodan-bbbbbbbbbbbb"],
            "networks": ["daodan-net-bbbbbbbbbbbb"]}), encoding="utf-8")
        (self.state / "volumes" / "daodan-work-aaaaaaaaaaaa").mkdir(parents=True)
        self.assertEqual(self.run_operation(["exit", "0"])["state"], "done")
        calls = self.calls()
        swept = [call for call in calls if any("aaaaaaaaaaaa" in word for word in call)]
        self.assertEqual(swept, [*(["rm", "-f", box] for box in boxes), ["network", "rm", "daodan-net-aaaaaaaaaaaa"],
                                 ["volume", "rm", "daodan-work-aaaaaaaaaaaa"]])
        self.assertFalse(any(word in call for call in calls for word in ("projectdb", "bridge")))
        self.assertFalse(any("bbbbbbbbbbbb" in word for call in calls for word in call))
        self.assertEqual([entry.stem for entry in self.registry.glob("*")], ["running"])

        real = container.cli

        def stuck(engine, *args, **options):  # the engine does not remove the container, which is still there
            if args[:2] == ("rm", "-f") and args[2] == "daodan-cccccccccccc":
                return subprocess.CompletedProcess([*engine.argv, *args], 1, b"", b"cannot remove")
            return real(engine, *args, **options)

        (self.registry / "killed.json").write_text(json.dumps({
            "engine": "fake", "pid": dead, "volumes": [], "containers": ["daodan-cccccccccccc"],
            "networks": ["daodan-net-cccccccccccc"]}), encoding="utf-8")
        with mock.patch.object(container, "cli", stuck):
            container.sweep(self.engine)
        self.assertEqual(json.loads((self.registry / "killed.json").read_text(encoding="utf-8")),
                         {"engine": "fake", "pid": dead, "volumes": [], "containers": ["daodan-cccccccccccc"]})

    def test_the_proxy_opens_only_the_hosts_egress_allows_and_the_rest_asks(self):
        """A canonical host and one the user approved for this project pass; any other host, GitHub's and a host the
        project declares among them, is left to the proxy to refuse: it is a request to answer."""
        hosts = ("registry.npmjs.org", "git.example.com", "github.com", "http://deb.example.com", "blocked.example.com",
                 "http://archive.ubuntu.com")
        for host, reply in (("git.example.com", "always"), ("deb.example.com", "always"),
                            ("blocked.example.com", "block")):
            egress.respond(host, str(self.project), reply)
        self.assertEqual(self.run_operation(["exit", "0"], prepare=["exit", "0"], registries=hosts)["state"], "done")
        [proxy, *_] = self.created()
        self.assertEqual(proxy[proxy.index(PROXY) + 1:], ["registry.npmjs.org", "git.example.com",
                                                          "http://deb.example.com", "http://archive.ubuntu.com",
                                                          "deb.example.com"])  # approved: open at 443 too
        egress.respond("github.com", str(self.project), "always")
        self.assertEqual(self.run_operation(["exit", "0"], prepare=["exit", "0"], registries=hosts)["state"], "done")
        self.assertIn("github.com", self.created()[3])  # the second run's proxy

    def test_a_host_approved_and_then_blocked_never_reaches_the_proxy(self):
        """"Block" wins over every list: an approval for always or for this analysis no longer opens the host."""
        project = str(self.project)
        egress.respond("git.example.com", project, "always")
        egress.respond("git.example.com", project, "once")
        egress.respond("git.example.com", project, "block")
        self.assertEqual(self.run_operation(["exit", "0"], prepare=["exit", "0"],
                                            registries=("registry.npmjs.org", "git.example.com"))["state"], "done")
        [proxy] = [call for call in self.created() if PROXY in call]
        self.assertEqual(proxy[proxy.index(PROXY) + 1:], ["registry.npmjs.org"])

    def test_private_output_network_request_never_publishes_a_private_host(self):
        private = "git.example.com"
        (self.state / "refused.log").write_text(
            '@@daodan-refused {"host": "git.example.com", "port": "443"}\n'
            '@@daodan-refused {"host": "other.example.com", "port": "443"}\n', encoding="utf-8")
        with mock.patch.object(secret_mask, "masked", side_effect=lambda text, _: {"text": text, "found": 0}):
            result = self.run_operation(["exit", "0"], prepare=["exit", "3"], secret_env={"HOST": private})
        self.assertNotIn(private, json.dumps(result))
        self.assertEqual([r["host"] for r in egress.pending(str(self.project))], ["other.example.com"])
        self.assertTrue(any(g["kind"] == "output_withheld" for g in result["gaps"]))

    def test_private_output_held_request_is_denied_without_showing_a_private_host(self):
        (self.state / "refused.log").write_text(
            '@@daodan-asked {"host": "git.example.com", "port": "443"}\n', encoding="utf-8")
        values = {"user": {"HOST": "git.example.com"}}
        active = container.RunOutput(self.scratch, values, container.masker(values), [])
        token = container.RUN_OUTPUT.set(active)
        try:
            held = container.Asked(self.engine, "daodan-proxy-test", str(self.project))
            with mock.patch.object(held, "answer") as reply, mock.patch.object(
                    secret_mask, "masked", side_effect=lambda text, _: {"text": text, "found": 0}):
                held.turn()
            self.assertEqual(egress.pending(str(self.project)), [])
            reply.assert_called_once_with("git.example.com", "deny")
            self.assertFalse(held.waiting())
        finally:
            container.RUN_OUTPUT.reset(token)

    def test_private_output_keeps_a_ready_state_when_the_port_or_index_matches_a_setting(self):
        from daodan.core.dynamic import runner
        one = {"root": ".", "mode": "start", "declared_in": "package.json", "argv": ["npm", "start"]}
        with mock.patch.object(secret_mask, "masked", side_effect=lambda text, _: {"text": text, "found": 0}):
            self.run_operation(["emit", "/out/app-0.json", json.dumps({"state": "ready", "port": 3000, "seconds": 0})],
                               outputs={"/out": ["app-0.json"]}, secret_env={"PORT": "3000", "DEBUG": "0"})
        entry, gaps = runner.outcome(one, 0, None, "0", self.out / "out")
        self.assertEqual(entry["state"], "ready", gaps)
        self.assertNotIn("3000", json.dumps(entry))
        self.assertNotIn(b"3000", (self.out / "out/app-0.json").read_bytes())

    def test_a_refused_host_is_a_request_and_a_step_that_fails_with_one_needs_approval(self):
        (self.state / "refused.log").write_text(
            '@@daodan-refused {"host": "git.example.com", "port": "443"}\n'
            '@@daodan-refused {"host": "blocked.example.com", "port": "443"}\n', encoding="utf-8")
        egress.respond("blocked.example.com", str(self.project), "block")
        done = self.run_operation(["exit", "0"], prepare=["exit", "0"])
        self.assertEqual(done["state"], "done")  # a step that succeeds keeps its result, the request stays visible
        self.assertEqual([row["host"] for row in done["asked"]], ["git.example.com"])
        self.assertEqual([gap["kind"] for gap in done["gaps"]], ["host_denied"])
        self.assertEqual([row["host"] for row in egress.pending(str(self.project))], ["git.example.com"])
        failed = self.run_operation(["exit", "0"], prepare=["exit", "3"])
        gaps = failed["gaps"]
        self.assertEqual([gap["kind"] for gap in gaps], ["host_denied", "approval_required"])
        self.assertEqual(gaps[1]["hosts"], ["git.example.com"])
        self.assertEqual(len(egress.pending(str(self.project))), 1)  # once, however many runs asked

    def test_run_commands_says_approval_required_when_a_command_failed_where_a_host_was_asked(self):
        asked = [{"host": "git.example.com", "port": "443", "address": None, "network": False, "declared_in": []}]
        for code, kinds in (("1", ["approval_required"]), ("0", [])):
            out = self.scratch / f"commands-{code}"

            def ran(*_, **__):  # the container's answer: the command's code, in the folder the run brings back
                (out / "results" / "0").mkdir(parents=True)
                (out / "results" / "0" / "code").write_text(code + "\n", encoding="utf-8")
                return {"state": "done", "asked": asked}
            with mock.patch.object(container, "run_in_container", ran):
                result = container.run_commands(self.project, [{"tool": "t", "argv": ["x"]}], image="fake/runtime:1",
                                                out_dir=out)
            self.assertEqual([gap["kind"] for gap in result.get("gaps", [])], kinds)

    def test_the_hosts_the_proxy_refused_come_back_in_the_result_even_when_the_preparation_fails(self):
        (self.state / "refused.log").write_text(
            '@@daodan-refused {"host": "git.example.com", "port": "443"}\nnoise\n'
            '@@daodan-refused {"host": "git.example.com", "port": "443"}\n'
            '@@daodan-refused {"host": "10.0.0.5", "port": "8080"}\n', encoding="utf-8")
        wanted = [{"host": "git.example.com", "port": "443"}, {"host": "10.0.0.5", "port": "8080"}]
        done = self.run_operation(["exit", "0"], prepare=["exit", "0"])
        self.assertEqual((done["state"], done["refused"]), ("done", wanted))
        failed = self.run_operation(["exit", "0"], prepare=["exit", "3"])
        self.assertEqual((failed["state"], failed["refused"]), ("failed", wanted))
        (self.state / "refused.log").unlink()
        self.assertNotIn("refused", self.run_operation(["exit", "0"], prepare=["exit", "0"]))
        self.assertNotIn("refused", self.run_operation(["exit", "0"]))  # no preparation: its proxy refused nothing

    def test_a_host_that_is_no_valid_name_is_a_request_and_the_proxy_and_its_network_still_go(self):
        """A label of 64 characters and an empty one make the real lookup raise ValueError, not OSError: the run
        keeps its result, the requests have no address, and the proxy, its network and the volumes are removed."""
        long, empty = "a" * 64 + ".x", "a..b"
        (self.state / "refused.log").write_text(
            f'@@daodan-refused {{"host": "{long}", "port": "443"}}\n'
            f'@@daodan-refused {{"host": "{empty}", "port": "443"}}\n', encoding="utf-8")
        with mock.patch.object(egress, "resolve", RESOLVE):  # the real lookup, which raises before any DNS query
            done = self.run_operation(["exit", "0"], prepare=["exit", "0"])
        self.assertEqual(done["state"], "done")
        self.assertEqual([(row["host"], row["address"]) for row in done["asked"]], [(long, None), (empty, None)])
        [proxy] = [call[call.index("--name") + 1] for call in self.created() if PROXY in call]
        calls = self.calls()
        self.assertIn(["rm", "-f", proxy], calls)
        self.assertIn(["network", "rm", proxy.replace("daodan-proxy-", "daodan-net-")], calls)
        self.assertEqual(list((self.state / "volumes").iterdir()), [])

    def test_the_refusals_of_a_preparation_that_raised_are_still_read_before_the_proxy_goes(self):
        (self.state / "refused.log").write_text('@@daodan-refused {"host": "git.example.com", "port": "443"}\n',
                                                encoding="utf-8")
        real = container.phase

        def phase(engine, name, **options):
            if name == "prepare":
                raise subprocess.TimeoutExpired(["prepare"], 1)
            return real(engine, name, **options)

        with mock.patch.object(container, "phase", side_effect=phase):
            failed = self.run_operation(["exit", "0"], prepare=["exit", "0"])
        self.assertEqual(failed["state"], "failed")
        self.assertEqual(failed["refused"], [{"host": "git.example.com", "port": "443"}])
        self.assertEqual([gap["kind"] for gap in failed["gaps"]], ["approval_required"])
        self.assertEqual([row["host"] for row in egress.pending(str(self.project))], ["git.example.com"])
        calls = self.calls()
        logs = max(index for index, call in enumerate(calls) if call[0] == "logs")
        self.assertLess(logs, next(index for index, call in enumerate(calls) if call[:2] == ["rm", "-f"]
                                   and call[2].startswith("daodan-proxy-")))

    def test_an_approved_host_is_open_and_refused_at_another_port_is_a_host_denied_gap(self):
        egress.respond("git.example.com", str(self.project), "always")
        (self.state / "refused.log").write_text('@@daodan-refused {"host": "git.example.com", "port": "8443"}\n',
                                                encoding="utf-8")
        done = self.run_operation(["exit", "0"], prepare=["exit", "0"], registries=("registry.npmjs.org",))
        [proxy] = [call for call in self.created() if PROXY in call]
        self.assertEqual(proxy[proxy.index(PROXY) + 1:], ["registry.npmjs.org", "git.example.com"])
        self.assertEqual(done.get("asked"), [])
        [gap] = done["gaps"]
        self.assertEqual((gap["kind"], gap["host"], gap["port"]), ("host_denied", "git.example.com", "8443"))
        self.assertIn("port 443 only", gap["detail"])

    def test_failed_preparation_stops_before_execution(self):
        result = self.run_operation(["exit", "0"], prepare=["exit", "3"])
        self.assertEqual(result["state"], "failed")
        self.assertIn("3", result["cause"])
        self.assertEqual(len(self.created()), 2)
        self.assertEqual(len([call for call in self.calls() if call[:2] == ["volume", "rm"]]), 3)  # the resolver's too

    def test_the_registries_are_the_hosts_of_the_package_managers_file(self):
        data = json.loads((Path(container.__file__).resolve().parents[1] / "data/package-managers.json")
                          .read_text(encoding="utf-8"))
        hosts = [host for part in ("managers", "toolchains") for names in data[part].values() for host in names]
        self.assertIn("oldid=", data["source"])  # the revision of Wikipedia's list the names were read from
        self.assertEqual(sorted(container.REGISTRIES), sorted(set(hosts)))
        self.assertEqual(len(hosts), len(set(hosts)))  # a host under one manager only
        for host in hosts:  # names only (`http://` for an apt archive): a port, a path or a wildcard would widen
            self.assertRegex(host, r"\A(http://)?[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+\Z")
        self.assertLessEqual({"registry.npmjs.org", "pypi.org", "http://archive.ubuntu.com", "nodejs.org",
                              "repo.yarnpkg.com", "download.visualstudio.microsoft.com"}, set(hosts))
        for host in hosts:  # hosts that take more than a package publish: a preparation runs project code
            self.assertFalse(host == "ghcr.io" or "github" in host or "docker" in host, host)
        for host in ("storage.googleapis.com", "aka.ms", "cache-redirector.jetbrains.com", "scala.jfrog.io",
                     "d2xrhe97vsfxuc.cloudfront.net", "dotnetcli.azureedge.net", "playwright.azureedge.net"):
            self.assertNotIn(host, hosts)  # generic hosts and the azureedge ones ask (owner, 27 November 2026)

    def test_proxy_refuses_every_host_outside_the_registries(self):
        server, ports = gateway("registry.npmjs.org", "localhost")
        self.addCleanup(server.wait)
        self.addCleanup(server.kill)

        def ask(door: str, request: bytes) -> bytes:
            with socket.create_connection(("127.0.0.1", ports[door]), timeout=5) as client:
                client.sendall(request)
                return client.recv(1024)

        def said() -> dict:
            return json.loads(server.stdout.readline().split(" ", 1)[1])

        # every name leads to the gateway, and nothing is asked outside for it
        query = (b"\x12\x34\x01\x00\x00\x01\x00\x00\x00\x00\x00\x00" b"\x07example\x03com\x00" b"\x00\x01\x00\x01")
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as names:
            names.settimeout(5)
            names.sendto(query, ("127.0.0.1", ports["dns"]))
            self.assertEqual(names.recvfrom(512)[0][-4:], socket.inet_aton("127.0.0.1"))

        # an approved name that resolves to the loopback is refused before any connection (`T3.A`, row a): a
        # listener at its port 443 would take it, and gets nothing
        try:
            listener = socket.create_server(("127.0.0.1", 443))
        except OSError:
            listener = None
        if listener:
            self.addCleanup(listener.close)
            listener.settimeout(0.5)
        self.assertIn("ACCESS_DENIED", refused_in_tls(ports["tls"], "localhost"))
        self.assertEqual(said(), {"host": "localhost", "port": "443"})
        if listener:
            with self.assertRaises(socket.timeout):
                listener.accept()

        # a program told nothing: refused in its own protocol, at the port it reached
        self.assertIn("ACCESS_DENIED", refused_in_tls(ports["tls"], "example.com"))
        self.assertTrue(ask("http", b"GET / HTTP/1.1\r\nHost: example.com\r\n\r\n").startswith(b"HTTP/1.1 403"))
        self.assertTrue(ask("http", b"GET /x HTTP/1.1\r\nHost: 10.0.0.1:8080\r\n\r\n").startswith(b"HTTP/1.1 403"))
        self.assertTrue(ask("http", b"GET /x HTTP/1.1\r\nHost: [::1]\r\n\r\n").startswith(b"HTTP/1.1 403"))
        self.assertTrue(ask("http", b"GET /x HTTP/1.1\r\nHost: word@example.com\r\n\r\n").startswith(b"HTTP/1.1 403"))
        # Daodan's own route, which asks for a tunnel: to port 443 of the same hosts, and nothing else
        self.assertTrue(ask("tunnel", b"CONNECT example.com:443 HTTP/1.1\r\n\r\n").startswith(b"HTTP/1.1 403"))
        self.assertTrue(ask("tunnel", b"CONNECT registry.npmjs.org:80 HTTP/1.1\r\n\r\n").startswith(b"HTTP/1.1 403"))
        self.assertTrue(ask("tunnel", b"CONNECT 169.254.169.254:443 HTTP/1.1\r\n\r\n").startswith(b"HTTP/1.1 403"))
        self.assertTrue(ask("tunnel", b"GET http://registry.npmjs.org/ HTTP/1.1\r\n\r\n").startswith(b"HTTP/1.1 403"))
        self.assertTrue(ask("tunnel", b"BREW\r\n\r\n").startswith(b"HTTP/1.1 403"))
        # each refusal is one line of the log, once, the host and port as asked and none resolved by the proxy; what
        # names no host says none, and what stands before an `@` can be a secret
        self.assertEqual([said() for _ in range(7)], [
            {"host": "example.com", "port": "443"}, {"host": "example.com", "port": "80"},
            {"host": "10.0.0.1", "port": "8080"}, {"host": "[::1]", "port": "80"}, {"host": "", "port": ""},
            {"host": "registry.npmjs.org", "port": "80"}, {"host": "169.254.169.254", "port": "443"}])

    def test_a_connection_the_proxy_has_no_thread_for_is_said(self):
        """Closed as before, and said: a build that opens more connections than the proxy holds sees them reset
        (Gradle then leaves the repository out for the whole build: `https://github.com/acaprino/daodan/tree/3e5513e9/benchmarks/gradle-restore`)."""
        none = "import threading\ndef start(self):\n    raise RuntimeError\nthreading.Thread.start = start\n"
        server, ports = gateway(prelude=none)
        self.addCleanup(server.wait)
        self.addCleanup(server.kill)
        with socket.create_connection(("127.0.0.1", ports["tls"]), timeout=5) as client:
            self.assertEqual(client.recv(1), b"")
        server.kill()  # read to its end: a proxy that said nothing fails here, and does not hang
        self.assertEqual(server.stdout.read(), "@@daodan-full\n")

    def test_every_container_that_asks_the_outside_mounts_the_runs_resolver(self):
        """Kiri's own resolver answers no outside name on an internal network, so the run brings its own: one file in
        a volume, `nameserver` and the address the engine gave the proxy, mounted read-only where every program looks.
        It is written by `cp` into a container that never starts, and leaves with the run."""
        result = self.run_operation(["exit", "0"], prepare=["exit", "0"])
        self.assertEqual(result["state"], "done", result)
        proxy, prepare, _ = self.created()
        [writer] = [call for call in self.calls() if call[0] == "create" and call[-1] == "true"]
        volume = self.resolver_of(prepare)
        for flag in container.UNPRIVILEGED:
            self.assertIn(flag, writer)
        self.assertEqual(writer[writer.index("--network") + 1], "none")
        self.assertEqual(self.mounts(writer), [f"{volume}:/dns"])
        self.assertIn(container.PROXY_IMAGE, writer)  # an image the run already holds: nothing more is pulled
        self.assertNotIn(writer[2], [call[-1] for call in self.calls() if call[0] == "start"])
        self.assertEqual((self.state / "containers" / prepare[2] / "fs" / "etc" / "resolv.conf").read_text(),
                         "nameserver 172.30.0.2\n")
        self.assertNotIn("--mount", proxy)  # the proxy keeps the engine's resolver: it is the one that looks outside
        self.assertFalse((self.state / "volumes" / volume).exists())
        self.assertEqual(container.RESOLVERS, {})

        # An engine that says no address for the proxy: no container of the run starts behind names nobody answers.
        (self.state / "no-address").write_text("")
        (self.state / "calls.jsonl").unlink()
        result = self.run_operation(["exit", "0"], prepare=["exit", "0"])
        self.assertEqual(result["state"], "failed", result)
        self.assertRegex(result["cause"], r"^the engine gave the proxy no address on daodan-net-[0-9a-f]{12}$")
        self.assertEqual(self.ran(), [])
        self.assertEqual(list((self.state / "volumes").iterdir()), [])
        self.assertEqual(container.RESOLVERS, {})

    def test_the_proxy_holds_the_connections_of_a_parallel_build_within_what_select_reads(self):
        """Gradle's `dependencies` of spring-petclinic opened up to 82 at once (`https://github.com/acaprino/daodan/tree/3e5513e9/benchmarks/gradle-restore`); a tunnel is two
        descriptors, and `select` reads none above 1023."""
        self.run_operation(["exit", "0"])
        [proxy] = [call for call in self.created() if PROXY in call]
        self.assertEqual(proxy[proxy.index("--pids-limit") + 1], str(container.PROXY_PIDS))
        self.assertGreater(container.PROXY_PIDS, 82)
        self.assertLess(2 * container.PROXY_PIDS, 1023)

    def test_the_connections_the_proxy_closed_are_one_gap_with_their_count(self):
        (self.state / "refused.log").write_text("@@daodan-full\nnoise\n@@daodan-full\n", encoding="utf-8")
        for prepare in (["exit", "0"], ["exit", "3"]):
            result = self.run_operation(["exit", "0"], prepare=prepare)
            [gap] = [gap for gap in result["gaps"] if gap["kind"] == "proxy_connections_full"]
            self.assertEqual(gap["connections"], 2)
            self.assertIn(str(container.PROXY_PIDS), gap["detail"])
            self.assertNotIn("refused", result)
        (self.state / "refused.log").unlink()
        self.assertFalse([gap for gap in self.run_operation(["exit", "0"]).get("gaps") or ()
                          if gap["kind"] == "proxy_connections_full"])

    def test_with_an_answer_folder_the_proxy_holds_a_host_to_ask_until_the_answer(self):
        """`T1.F.3`, as a PC's firewall: with DAODAN_ASK (a person answers) a connection to a host the proxy does not
        open is held in its own protocol (here the tunnel Daodan's own route asks for), said once (`@@daodan-asked`), until the file named by the sha256 of the host says "deny"
        (refused) or "allow" (it goes on as an allowed host: here a private address, refused at its check); a client
        that leaves first is said (`@@daodan-gone`); another port is refused at once, as without the folder."""
        folder = self.scratch / "answers"
        folder.mkdir()
        named = lambda host: folder / hashlib.sha256(host.encode("utf-8")).hexdigest()  # noqa: E731
        server, ports = gateway("registry.npmjs.org", env={**os.environ, "DAODAN_ASK": str(folder)})
        self.addCleanup(server.wait)
        self.addCleanup(server.kill)
        port = ports["tunnel"]
        line = lambda: (server.stdout.readline().split(" ", 1) + [""])[:2]  # noqa: E731

        held = socket.create_connection(("127.0.0.1", port), timeout=5)
        self.addCleanup(held.close)
        held.sendall(b"CONNECT held.example:443 HTTP/1.1\r\n\r\n")
        mark, row = line()
        self.assertEqual((mark, json.loads(row)), ("@@daodan-asked", {"host": "held.example", "port": "443"}))
        held.settimeout(1.5)
        with self.assertRaises(socket.timeout):  # no answer yet: it waits
            held.recv(1024)
        named("held.example").write_text("deny", encoding="ascii")
        held.settimeout(5)
        self.assertTrue(held.recv(1024).startswith(b"HTTP/1.1 403"))
        mark, row = line()
        self.assertEqual((mark, json.loads(row)), ("@@daodan-refused", {"host": "held.example", "port": "443"}))

        with socket.create_connection(("127.0.0.1", port), timeout=5) as gone:
            gone.sendall(b"CONNECT gone.example:443 HTTP/1.1\r\n\r\n")
            self.assertEqual(line()[0], "@@daodan-asked")
        mark, row = line()
        self.assertEqual((mark, json.loads(row)), ("@@daodan-gone", {"host": "gone.example", "port": "443"}))

        named("10.255.255.1").write_text("allow", encoding="ascii")  # answered before: no line, no wait
        with socket.create_connection(("127.0.0.1", port), timeout=5) as opened:
            opened.sendall(b"CONNECT 10.255.255.1:443 HTTP/1.1\r\n\r\n")
            self.assertTrue(opened.recv(1024).startswith(b"HTTP/1.1 403"))  # allowed, then refused at its address
        mark, row = line()
        self.assertEqual((mark, json.loads(row)), ("@@daodan-refused", {"host": "10.255.255.1", "port": "443"}))
        with socket.create_connection(("127.0.0.1", port), timeout=5) as other:
            other.sendall(b"CONNECT held.example:8443 HTTP/1.1\r\n\r\n")
            self.assertTrue(other.recv(1024).startswith(b"HTTP/1.1 403"))  # at once
        mark, row = line()
        self.assertEqual((mark, json.loads(row)), ("@@daodan-refused", {"host": "held.example", "port": "8443"}))

        # a program told nothing waits the same way: its handshake gets no answer until the person's
        with socket.create_connection(("127.0.0.1", ports["tls"]), timeout=5) as plain:
            plain.settimeout(1.5)
            with self.assertRaises(socket.timeout):
                ssl.create_default_context().wrap_socket(plain, server_hostname="later.example")
            mark, row = line()
            self.assertEqual((mark, json.loads(row)), ("@@daodan-asked", {"host": "later.example", "port": "443"}))
        self.assertIn("ACCESS_DENIED", refused_in_tls(ports["tls"], "held.example"))  # answered before: at once

    def test_the_time_a_connection_waits_for_the_person_does_not_count_against_the_limit(self):
        """`attached`: with `paused`, the seconds while it holds are not the command's; without, its limit stops it."""
        for paused, ends in ((lambda: time.monotonic() < until, "exited"), (lambda: False, "timeout"),
                             (None, "timeout")):
            with self.subTest(paused=paused):
                box = f"daodan-{os.urandom(6).hex()}"
                container.checked(container.cli(self.engine, "create", "--name", box, "fake/runtime:1", "sleep", "2"),
                                  "create")
                until = time.monotonic() + 3  # a connection waits for the first 3 s, longer than the command
                with (self.scratch / f"{box}.log").open("wb") as handle:
                    try:
                        code, said = container.attached(self.engine, box, handle, 1, paused), "exited"
                    except subprocess.TimeoutExpired:
                        code, said = None, "timeout"
                self.assertEqual(said, ends)
                if said == "exited":
                    self.assertEqual(code, 0)

    def test_the_time_a_connection_waits_for_the_person_is_not_the_analyzers(self):
        """The wait is counted apart (`StageTime.waited`), so the phase's time leaves the analyzer's without it."""
        attached = container.attached

        def held(engine, box, handle, limit, _paused=None):
            until = time.monotonic() + 3  # a connection waits longer than the command
            return attached(engine, box, handle, limit, lambda: time.monotonic() < until)
        with self.analyzer(600) as clock, mock.patch.object(container, "attached", held):
            result = self.run_operation(["sleep", "2"], timeout=1)
        self.assertEqual((result["state"], self.cut_gaps(result)), ("done", []))
        [row] = clock.phases
        self.assertGreater(row["waited"], 1)
        self.assertGreater(row["seconds"], row["waited"])
        self.assertAlmostEqual(clock.left, 600 - row["seconds"] + row["waited"], delta=0.2)

    def test_a_phase_an_analyzer_loses_to_its_time_limit_is_a_gap_that_names_its_log(self):
        """Every phase of the run is on the analyzer's record with its time, and a line of the engine log says it even
        where the stage itself is stopped later. Outside an analyzer (an observation) nothing changes."""
        said = io.StringIO()
        with self.analyzer(600) as clock, contextlib.redirect_stderr(said):
            result = self.run_operation(["sleep", "30"], prepare=["exit", "0"], timeout=2)
        self.assertEqual((result["state"], result["cause"]), ("timeout", "execute: cut off at its time limit (2 s)"))
        [gap] = self.cut_gaps(result)
        self.assertEqual((gap["path"], gap["detail"]), ("execute.log", result["cause"]))
        rows = {row["phase"]: row for row in clock.phases}
        self.assertEqual((rows["prepare"]["outcome"], rows["execute"]["outcome"]), ("exited", "timeout"))
        self.assertGreaterEqual(rows["execute"]["seconds"], 2)
        self.assertLess(clock.left, 598)
        self.assertIn("engine stage: prepare exited after", said.getvalue())
        self.assertIn("engine stage: execute timeout after", said.getvalue())
        result = self.run_operation(["sleep", "30"], timeout=2)
        self.assertEqual((result["state"], "cause" in result, self.cut_gaps(result)), ("timeout", False, []))

    def test_an_indexer_reads_the_sources_after_a_preparation_cut_at_its_time_limit(self):
        """`despite_cut`: what was installed before the cut serves, and the run is never told apart from a whole one
        without its gap. A preparation that fails by itself, or a run that did not ask for it, stops there."""
        with self.analyzer(600):
            result = self.run_operation(["emit", "/out/index.txt", "read"], prepare=["sleep", "30"], prepare_timeout=2,
                                        outputs=["/out"], despite_cut=True)
        self.assertEqual((result["state"], result["exit_code"]), ("done", 0))
        self.assertEqual((self.out / "out/index.txt").read_text(encoding="utf-8"), "read")
        self.assertEqual([gap["path"] for gap in self.cut_gaps(result)], ["prepare.log"])
        for prepare, options, gaps in ((["exit", "3"], {"despite_cut": True}, 0), (["sleep", "30"], {}, 1)):
            with self.subTest(prepare=prepare), self.analyzer(600):
                started = len(self.ran())
                result = self.run_operation(["exit", "0"], prepare=prepare, prepare_timeout=2, **options)
                self.assertEqual((result["state"], len(self.cut_gaps(result))), ("failed", gaps))
                self.assertNotIn(["exit", "0"], [call[-2:] for call in self.ran()[started:]])
        result = self.run_operation(["exit", "0"], prepare=["sleep", "30"], prepare_timeout=2, despite_cut=True)
        self.assertEqual(result["state"], "failed")  # an observation has no analyzer's time: the run stops as ever

    def test_the_phases_of_an_analyzer_share_one_time_and_none_starts_after_it(self):
        """However long each limit is, the sum is the analyzer's: what is left cuts a phase, and the next one does not
        start. Both are gaps, so an analyzer never looks complete for want of time."""
        with self.analyzer(4) as clock:
            first = self.run_operation(["sleep", "30"], prepare=["exit", "0"], timeout=600)
            self.assertEqual(first["state"], "timeout")
            self.assertLessEqual(clock.left, 0)
            started = len(self.ran())
            second = self.run_operation(["exit", "0"], timeout=600)
        self.assertEqual((second["state"], second["cause"]),
                         ("failed", "execute: not started, the 4 s of the analyzer are spent"))
        self.assertEqual(len(self.ran()), started)
        self.assertEqual([gap["detail"] for gap in self.cut_gaps(second)], [second["cause"]])

    def test_a_copy_that_fails_after_a_cut_says_both_causes(self):
        (self.state / "copy-error").touch()
        with self.analyzer(600):
            result = self.run_operation(["sleep", "30"], timeout=2, outputs=["/out"])
        self.assertEqual(result["state"], "failed")
        self.assertTrue(result["cause"].startswith("execute: cut off at its time limit (2 s); "), result["cause"])
        # The gap says the limit alone: a copy's error can quote what the run wrote.
        self.assertEqual([gap["detail"] for gap in self.cut_gaps(result)], ["execute: cut off at its time limit (2 s)"])

    def test_a_container_that_prints_without_end_fills_its_log_to_the_cap_and_no_further(self):
        """`attached`: the log holds `LOG_CAP` bytes and the mark that it is cut; the rest is read, so the container
        ends as it would, and dropped. One that prints less has its log whole."""
        for paused in (None, lambda: False):
            with self.subTest(paused=paused), mock.patch.object(container, "LOG_CAP", 4096):
                box = f"daodan-{os.urandom(6).hex()}"
                container.checked(container.cli(self.engine, "create", "--name", box, "fake/runtime:1", "flood",
                                                "2048"), "create")  # 2 MiB: far more than a pipe holds
                log = self.scratch / f"{box}.log"
                with log.open("wb") as handle:
                    self.assertEqual(container.attached(self.engine, box, handle, 60, paused), 0)
                kept = log.read_bytes()
                self.assertEqual(len(kept), 4096 + len(container.LOG_CUT))
                self.assertTrue(kept.startswith(f"started {box}\n".encode()) and kept.endswith(container.LOG_CUT))
        result = self.run_operation(["exit", "0"])
        self.assertEqual(result["state"], "done", result)
        self.assertRegex((self.out / "execute.log").read_text(), r"^started daodan-[0-9a-f]{12}\n$")

    def answering(self, reply: str, held: list | None = None) -> threading.Thread:
        """The person in the app: once a request of the project waits, `reply` to it (`egress.reply`)."""
        project = str(self.project.resolve())

        def person():
            deadline = time.monotonic() + 30
            while not egress.pending(project) and time.monotonic() < deadline:
                time.sleep(0.05)
            if held is not None:
                held.extend((row["host"], row.get("held")) for row in egress.pending(project))
            egress.reply(project, [row["host"] for row in egress.pending(project)], reply)
        thread = threading.Thread(target=person, daemon=True)
        thread.start()
        return thread

    def test_in_the_app_a_held_connection_is_a_request_at_once_and_its_answer_goes_into_the_proxy(self):
        """`T1.F.3`: where a person answers (`DAODAN_ANSWERS=app`) the proxy holds the host (`DAODAN_ASK`), the request
        is pending while the run goes, marked `held` (the plan's `awaiting_approval`), and the user's answer is copied
        into the proxy's container, through the engine's `cp`, where the proxy reads it; the run goes on, once. Without
        a person (MCP, the command line) the proxy has no folder: it refuses at once."""
        (self.state / "refused.log").write_text('@@daodan-asked {"host": "git.example.com", "port": "443"}\n',
                                                encoding="utf-8")
        self.assertEqual(self.run_operation(["exit", "0"])["state"], "done")
        self.assertFalse(any(f"DAODAN_ASK={container.ANSWER_DIR}" in call for call in self.created()))
        (self.state / "calls.jsonl").unlink()
        held = []
        with mock.patch.dict(os.environ, {egress.ANSWERS: "app"}), mock.patch.object(egress, "POLL", 0.1):
            person = self.answering("once", held)
            result = self.run_operation(["sleep", "3"])
            person.join(30)
        self.assertEqual(result["state"], "done", result)
        self.assertNotIn("again", result)
        self.assertEqual(held, [("git.example.com", True)])
        proxy, execute = self.created()
        self.assertIn(f"DAODAN_ASK={container.ANSWER_DIR}", proxy)
        said = (self.state / "containers" / proxy[proxy.index("--name") + 1] / "fs" / container.ANSWER_DIR.lstrip("/")
                / hashlib.sha256(b"git.example.com").hexdigest())
        self.assertEqual(said.read_text(encoding="ascii"), "allow")
        self.assertEqual(egress.pending(str(self.project)), [])
        self.assertEqual(len(self.ran()), 1)  # answered while it waited: no second run

    def test_late_approval_does_not_repeat_a_requested_browser_visit(self):
        from daodan.core.dynamic import app
        run = container.run_in_container

        def fixed_output(project, command, **options):
            # Use the runner's retry policy, but no real toolchain or browser on the fake engine.
            return run(project, ["emit", "/out/first.txt", "kept"], engine=self.engine, image="fake/runtime:1",
                       out_dir=options["out_dir"], outputs=["/out/first.txt"],
                       **{k: options[k] for k in ("replay_execution",) if k in options})

        for runner, argv in (("npm", ["npm", "run", "dev"]), ("python", ["python", "web.py"])):
            with self.subTest(runner=runner):
                entry = dict(root=".", runner=runner, argv=argv, mode="start", declared_in=argv[-1],
                             surface="web", needs_build=False, port=None)
                chosen = dict(entry, kind="starts", source="project", passive_scan=True)
                planned = app.plan({"starts": [entry]}, explore=True, picked=[chosen], choices=[chosen])
                (self.state / "refused.log").write_text('@@daodan-asked {"host":"git.example.com","port":"443"}\n'
                                                        '@@daodan-gone {"host":"git.example.com","port":"443"}\n')
                out = self.out / runner
                before = len(self.ran())
                with mock.patch.dict(os.environ, {egress.ANSWERS: "app"}), mock.patch.object(egress, "POLL", 0.1), \
                        mock.patch.object(container, "run_in_container", fixed_output), \
                        mock.patch.object(container, "free_memory", return_value=64 * 2**30):
                    person = self.answering("once")
                    seen = app.observe(self.project, planned, out)
                    person.join(30)
                egress.end(str(self.project))
                self.assertEqual(len(self.ran()) - before, 1, seen)
                self.assertEqual((out / "first.txt").read_text(), "kept")
                self.assertTrue(any(g["kind"] == "execution_not_repeated" for g in seen["gaps"]), seen)

    def test_late_approval_can_still_repeat_preparation_before_a_single_execution(self):
        (self.state / "refused.log").write_text('@@daodan-asked {"host":"git.example.com","port":"443"}\n'
                                                '@@daodan-gone {"host":"git.example.com","port":"443"}\n')
        with mock.patch.dict(os.environ, {egress.ANSWERS: "app"}), mock.patch.object(egress, "POLL", 0.1):
            person = self.answering("once")
            result = self.run_operation(["exit", "0"], prepare=["exit", "1"], replay_execution=False)
            person.join(30)
        self.assertEqual(len(self.ran()), 2, result)
        self.assertTrue(all(call[-2:] == ["exit", "1"] for call in self.ran()), self.ran())
        self.assertFalse(any(g["kind"] == "execution_not_repeated" for g in result.get("gaps", ())))

    def test_a_second_run_without_its_memory_leaves_the_result_and_the_outputs_of_the_first(self):
        (self.state / "refused.log").write_text('@@daodan-asked {"host":"git.example.com","port":"443"}\n'
                                                '@@daodan-gone {"host":"git.example.com","port":"443"}\n')
        free = mock.Mock(side_effect=[64 * 2**30, 64 * 2**30, 2**30])  # sized, started, and not free any more
        with mock.patch.dict(os.environ, {egress.ANSWERS: "app"}), mock.patch.object(egress, "POLL", 0.1), \
                mock.patch.object(container, "free_memory", free):
            person = self.answering("once")
            result = container.run_in_container(self.project, ["emit", "/out/window.txt", "Till"], image="fake/runtime:1",
                                                out_dir=self.out, engine=self.engine, outputs=["/out/window.txt"])
            person.join(30)
        self.assertEqual((result["state"], len(self.ran())), ("done", 1), result)
        self.assertEqual((self.out / "window.txt").read_text(), "Till")
        [kept] = [gap["detail"] for gap in result["gaps"] if gap["kind"] == "execution_not_repeated"]
        self.assertIn("1.0 GB of memory free; the container's limit is 16.0 GB", kept)

    def test_a_second_run_with_less_time_than_the_first_took_is_not_started(self):
        """You allowed a host after the indexer, six minutes at work, had given up on it. With four minutes left the
        second run would be cut and take the first index with it: the first stays, and the gap makes it partial."""
        for seconds, runs in ((600, 1), (720, 2)):
            with self.subTest(seconds=seconds), self.analyzer(seconds) as clock, \
                    mock.patch.object(container, "free_memory", return_value=64 * 2**30):
                def ran(*_args, **_options):
                    clock.add("execute", 360, "exited", 0)
                    return {"state": "done", "exit_code": 0, "outputs": [], "again": True}
                with mock.patch.object(container, "run_once", side_effect=ran) as once:
                    result = container.run_in_container(self.project, ["index"], image="fake/runtime:1",
                                                        out_dir=self.out, engine=self.engine)
                self.assertEqual((result["state"], once.call_count), ("done", runs))
                kept = [gap["detail"] for gap in result.get("gaps") or () if gap["kind"] == "execution_not_repeated"]
                self.assertEqual(len(kept), 2 - runs)
                for detail in kept:
                    self.assertIn("240 s of the analyzer's time left, and the first run took 360 s", detail)

    def test_in_the_app_a_tool_that_gave_up_waiting_runs_once_more_after_the_yes_and_after_a_no_is_denied(self):
        """A tool whose own timeout gave up the held connection (`@@daodan-gone`): the run waits, once ended, for the
        answer; after "once" it runs once more, with the host open from the start (`run_in_container`), its outputs
        of the first go removed; after "no" it does not, and the host is a `host_denied` gap."""
        (self.state / "refused.log").write_text('@@daodan-asked {"host": "git.example.com", "port": "443"}\n'
                                                '@@daodan-gone {"host": "git.example.com", "port": "443"}\n',
                                                encoding="utf-8")
        with mock.patch.dict(os.environ, {egress.ANSWERS: "app"}), mock.patch.object(egress, "POLL", 0.1):
            person = self.answering("once")
            result = self.run_operation(["emit", "/out/result.txt", "hello"], outputs=["/out/result.txt"])
            person.join(30)
        self.assertEqual(result["state"], "done", result)
        self.assertNotIn("again", result)
        self.assertEqual(len(self.ran()), 2)  # once more, and only once
        second = [call for call in self.created() if container.PROXY_IMAGE in call][-1]
        self.assertIn("git.example.com", second[second.index(PROXY) + 1:])  # open from the start
        self.assertEqual((self.out / "result.txt").read_text(), "hello")
        shutil.rmtree(self.out)
        (self.state / "calls.jsonl").unlink()
        egress.end(str(self.project))  # a new analysis: "once" is forgotten
        with mock.patch.dict(os.environ, {egress.ANSWERS: "app"}), mock.patch.object(egress, "POLL", 0.1):
            person = self.answering("no")
            result = self.run_operation(["exit", "0"])
            person.join(30)
        self.assertEqual(len(self.ran()), 1)
        self.assertEqual([(gap["kind"], gap["host"]) for gap in result["gaps"] if gap["kind"] == "host_denied"],
                         [("host_denied", "git.example.com")])

    # Guarantee 3: limits.
    def test_limits_are_passed_and_a_timed_out_container_is_removed(self):
        result = self.run_operation(["sleep", "30"], timeout=2, memory=512 * 2**20, memory_exact=True, pids=64, cpus=1.5)
        self.assertEqual((result["state"], result["memory"]), ("timeout", 512 * 2**20))
        [execute] = self.ran()
        name = execute[execute.index("--name") + 1]
        self.assertEqual(execute[execute.index("--memory") + 1], str(512 * 2**20))
        self.assertEqual(execute[execute.index("--memory-swap") + 1], str(512 * 2**20))
        self.assertEqual(execute[execute.index("--pids-limit") + 1], "64")
        self.assertEqual(execute[execute.index("--cpus") + 1], "1.5")
        self.assertEqual(execute[execute.index("--security-opt") + 1], "no-new-privileges")
        self.assertIn(["kill", name], self.calls())
        self.assertIn(["rm", "-f", name], self.calls())

    def test_a_container_takes_its_memory_from_the_host_as_it_starts_and_never_under_what_its_tool_starts_with(self):
        """No fixed limit (`container.granted`): a CI runner's 16 GB where the host has them free, else what its free
        memory carries at one process a CPU, and the tool's own least where that is more; the result says the limit.
        A host without the least free is the gap that says the memory that is free."""
        self.assertEqual([container.shape(free and free * 2**30) for free in (64, None, 12, 6, 3, 2)],
                         [(4, 16 * 2**30), (4, 16 * 2**30), (4, 10 * 2**30), (2, 5 * 2**30), (1, 5 * 2**29), None])
        limits = []
        for free, least in ((64, 2), (9, 2), (9, 8), (2, 2)):
            self.engine_calls = None
            with mock.patch.object(container, "free_memory", return_value=free * 2**30):
                result = container.run_in_container(self.project, ["emit", "/out/a.txt", "a"], image="fake/runtime:1",
                                                    out_dir=self.out, engine=self.engine, memory=least * 2**30)
            self.assertEqual(result["state"], "done", result)
            execute = self.ran()[-1]
            self.assertEqual(execute[execute.index("--memory") + 1], str(result["memory"]))
            limits.append(result["memory"] / 2**30)
        self.assertEqual(limits, [16, 7.5, 8, 2])
        with mock.patch.object(container, "free_memory", return_value=2**30):
            result = container.run_in_container(self.project, ["emit", "/out/a.txt", "a"], image="fake/runtime:1",
                                                out_dir=self.out, engine=self.engine, memory=2 * 2**30)
        self.assertEqual(result["state"], "gap")
        self.assertIn("1.0 GB of memory free; the container's limit is 2.0 GB", result["cause"])

    def test_a_stalled_artifact_copy_fails_and_releases_the_run(self):
        (self.state / "slow-output").touch()
        with mock.patch.object(container, "OUTPUT_COPY_TIMEOUT", 1):
            result = self.run_operation(["emit", "/work/report.txt", "done"], outputs=["/work/report.txt"])
        self.assertEqual(result["state"], "failed")
        self.assertIn("copy of /work/report.txt timed out", result["cause"])
        [execute] = self.ran()
        self.assertIn(["rm", "-f", execute[execute.index("--name") + 1]], self.calls())
        self.assertEqual(list(self.registry.glob("*.json")), [])

    def test_artifact_copy_distinguishes_missing_files_and_engine_errors(self):
        self.assertEqual(self.run_operation(["exit", "0"], outputs=["/work/report.txt"])["state"], "done")
        (self.state / "copy-error").touch()
        result = self.run_operation(["exit", "0"], outputs=["/work/report.txt"])
        self.assertEqual(result["state"], "failed")
        self.assertIn("engine connection lost", result["cause"])

    def test_failed_proxy_removal_is_registered_and_retried_on_the_next_run(self):
        real = container.cli

        def delayed_removal(engine, *args, **options):
            if args[:2] == ("rm", "-f") and args[-1].startswith("daodan-proxy-"):
                return subprocess.CompletedProcess(args, 1, b"", b"engine unavailable")
            return real(engine, *args, **options)

        with mock.patch.object(container, "cli", delayed_removal):
            result = self.run_operation(["exit", "0"])
        self.assertEqual(result["state"], "done")
        [entry] = self.registry.glob("*.json")
        receipt = json.loads(entry.read_text(encoding="utf-8"))
        [name] = receipt["containers"]
        self.assertEqual(receipt["pid"], 0)
        self.assertEqual(self.run_operation(["exit", "0"])["state"], "done")
        self.assertIn(["rm", "-f", name], self.calls())
        self.assertFalse(entry.exists())

    def test_a_project_limit_reaches_both_container_entry_points_and_exact_limits_still_win(self):
        limit = 2 * 2**30
        with mock.patch.object(container, "configured", side_effect=lambda p: (4, limit) if p == self.project else None), \
                mock.patch.object(container, "run_once", return_value={}) as run, \
                mock.patch.object(container, "_build_image_once", return_value={}) as build:
            for operation, args, observed in ((container.run_in_container, ["check"], run),
                                              (container.build_image, {}, build)):
                operation(self.project, args)
                self.assertEqual(observed.call_args.kwargs["memory"], limit)
                operation(self.project, args, memory=3 * 2**30, memory_exact=True)
                self.assertEqual(observed.call_args.kwargs["memory"], 3 * 2**30)

    def test_free_memory_below_the_limit_is_a_gap(self):
        with mock.patch.object(container, "free_memory", return_value=2**30):
            result = container.run_in_container(self.project, ["exit", "0"], image="fake/runtime:1",
                                                out_dir=self.out, engine=self.engine, memory=2 * 2**30)
        self.assertEqual(result["state"], "gap")
        self.assertTrue(result["cause"] and result["remedy"])
        self.assertEqual(self.created(), [])

    # Guarantee 3: no host variable.
    def test_no_host_variable_reaches_the_container(self):
        with mock.patch.dict(os.environ, {"DAODAN_SENTINEL": "host-value-7f3a", "HTTPS_PROXY": "http://host-proxy:1"}):
            self.run_operation(["exit", "0"], env={"CI": "1"}, prepare=["exit", "0"])
        for call in self.created():
            values = [call[index + 1] for index, token in enumerate(call) if token in ("-e", "--env")]
            self.assertTrue(all("=" in value for value in values), values)
            self.assertNotIn("--env-file", call)
            self.assertFalse(any("host-value-7f3a" in token or "host-proxy" in token for token in call))
        execute = self.created()[-1]
        self.assertIn("CI=1", execute)

    # Commands as data: one container run, the registries' commands in the preparation.
    def test_commands_run_by_network_with_their_streams_apart_and_in_order(self):
        seeded = self.state / "images" / "fake" / "runtime_1" / "daodan/out/results"  # what the scripts leave
        for number, (code, out, err) in enumerate((("0", "go list\n", ""), ("3", "", "no such crate\n"))):
            (seeded / str(number)).mkdir(parents=True)
            for name, value in (("code", code + "\n"), ("stdout", out), ("stderr", err)):
                (seeded / str(number) / name).write_text(value, encoding="utf-8")
        commands = [{"tool": "go", "argv": ["go", "list", "-m", "all"], "cwd": ".", "phase": "prepare"},
                    {"tool": "cargo", "argv": ["cargo", "metadata", "--offline"], "cwd": "sub dir",
                     "env": {"CARGO_HOME": "/daodan/state/home/a b"}, "phase": "execute"}]
        with mock.patch.object(container, "free_memory", return_value=64 * 2**30):
            result = container.run_commands(self.project, commands, image="fake/runtime:1", out_dir=self.out,
                                            engine=self.engine)
        self.assertEqual(result["state"], "done", result)
        self.assertEqual(result["root"], "/work")
        self.assertEqual(result["results"], [{"returncode": 0, "stdout": "go list\n", "stderr": ""},
                                             {"returncode": 3, "stdout": "", "stderr": "no such crate\n"}])
        proxy, prepare, execute = self.created()
        early, late = prepare[-1], execute[-1]
        self.assertIn("go list -m all", early)
        self.assertNotIn("cargo", early)
        self.assertIn("cd '/work/sub dir'", late)
        self.assertIn("'CARGO_HOME=/daodan/state/home/a b' cargo metadata --offline", late)
        self.assertNotIn("go list", late)
        self.assertIn(f"{container.STATE}/results/0/stdout", early)  # kept for execution, which brings it out
        self.assertIn(f"cp -R {container.STATE}/results/. /daodan/out/results/", late)
        self.assertEqual(execute[execute.index("--network") + 1], prepare[prepare.index("--network") + 1])

    def test_a_blind_command_s_streams_reach_its_reader_as_printed_and_its_log_is_checked(self):
        """A run with no private value brings its commands' streams back as printed: they are what Daodan's readers
        parse. `premap.mercury_ci` reads each CI workflow as a line of compact JSON, and a job's `DATABASE_URL` is what
        its tests then get beside the CI's own database: the password in the URL stays as the project wrote it there,
        and the JSON whole. What the run itself says is checked all the same (`RunOutput`), and a reader's gaps where
        the pre-map keeps them (`premap._run`)."""
        from secret_formats import BY_NAME

        password = "".join(["pg", "pass", "word", "42"])
        url = f"postgres://app:{password}@localhost:5432/app_test"
        token = BY_NAME["github-classic-pat"].value("blind-streams")
        workflows = [json.dumps(doc, separators=(",", ":")) for doc in (
            {"jobs": {"test": {"env": {"DATABASE_URL": url}, "steps": [{"run": "npm test"}]}}},
            {"env": {"DATABASE_URL": url + "?sslmode=disable"}, "on": "push"})]
        stdout = "".join(f".github/workflows/{number}.yml\n{line}\n" for number, line in enumerate(workflows))
        stderr = f"warning: token {token} ignored\n"
        seeded = self.state / "images" / "fake" / "runtime_1" / "daodan/out/results" / "0"
        seeded.mkdir(parents=True)
        for name, value in (("code", "0\n"), ("stdout", stdout), ("stderr", stderr)):
            (seeded / name).write_text(value, encoding="utf-8")
        attach = container.attached

        def print_token(engine, box, handle, *args, **kwargs):
            handle.write(f"npm ERR! token {token} was refused\n".encode())
            return attach(engine, box, handle, *args, **kwargs)

        with mock.patch.object(container, "attached", print_token), \
                mock.patch.object(container, "free_memory", return_value=64 * 2**30):
            result = container.run_commands(self.project, [{"tool": "mercury", "argv": ["sh", "-c", "true"]}],
                                            image="fake/runtime:1", out_dir=self.out, engine=self.engine)
        self.assertEqual(result["state"], "done", result)
        self.assertEqual(result["results"], [{"returncode": 0, "stdout": stdout, "stderr": stderr}])
        self.assertEqual([json.loads(line)["jobs" if "jobs" in line else "env"] for line in
                          result.pop("results")[0]["stdout"].splitlines()[1::2]],
                         [{"test": {"env": {"DATABASE_URL": url}, "steps": [{"run": "npm test"}]}},
                          {"DATABASE_URL": url + "?sslmode=disable"}])
        log = (self.out / "execute.log").read_text(encoding="utf-8")
        self.assertIn("npm ERR! token ", log)
        kept = log + json.dumps(result) + (self.out / container.RECORD_NAME).read_text(encoding="utf-8")
        self.assertNotIn(token, kept)

    def test_without_a_registry_command_there_is_one_phase(self):
        with mock.patch.object(container, "free_memory", return_value=64 * 2**30):
            result = container.run_commands(self.project, [{"tool": "uv", "argv": ["uv", "tree", "--offline"]}],
                                            image="fake/runtime:1", out_dir=self.out, engine=self.engine)
        self.assertEqual(len(self.ran()), 1)  # beside the proxy, which every run has
        self.assertEqual(self.volumes(), [])
        self.assertEqual(result["results"], [{"returncode": None, "stdout": "", "stderr": ""}])

    def test_long_phase_scripts_are_copied_with_the_callers_lazy_inputs(self):
        supplied = self.scratch / "tool.txt"
        supplied.write_bytes(b"caller input")
        opened = []

        def inputs():
            opened.append(True)
            return {f"{container.STATE}/in/tool.txt": supplied}

        commands = [{"argv": ["printf", "%s", "word " * 200], "phase": phase}
                    for phase in ("prepare", "execute") for _ in range(140)]
        with mock.patch.object(container, "free_memory", return_value=64 * 2**30):
            result = container.run_commands(self.project, commands, image="fake/runtime:1", out_dir=self.out,
                                            engine=self.engine, inputs=inputs)
        self.assertEqual(result["state"], "done", result)
        self.assertEqual(opened, [True])
        self.assertEqual(len(result["results"]), len(commands))
        self.assertEqual(len(self.ran()), 2)
        for call in self.ran():
            box = call[call.index("--name") + 1]
            filesystem = self.state / "containers" / box / "fs"
            self.assertEqual(call[-6:-2], ["sh", "-c", container.SCRIPT_VERIFY, "sh"])
            path, digest = call[-2:]
            self.assertEqual(path, f"{container.STATE}/commands/{digest}.sh")
            script = (filesystem / path.lstrip("/")).read_text(encoding="utf-8")
            self.assertEqual(script.count("env printf"), 140)
            self.assertGreater(len(script.encode("utf-8")), 128 * 1024)
            self.assertEqual(digest, hashlib.sha256(script.encode("utf-8")).hexdigest())
            self.assertEqual((filesystem / container.STATE.lstrip("/") / "in/tool.txt").read_bytes(), b"caller input")

    def test_no_script_of_a_run_is_longer_than_a_command_line_takes(self):
        """Four services on the JVM repeat their setup in one script of over 42,000 characters: Windows takes 32,767."""
        def script(name: str) -> str:
            return f"echo {name}\n" * container.SCRIPT_ARG_CAP

        result = self.run_operation(["bash", "-c", script("start")], prepare=["sh", "-c", script("prepare")],
                                    before_start=["bash", "-c", script("checks")])
        self.assertEqual((result["state"], result["exit_code"]), ("done", 0), result)
        self.assertEqual(len(self.ran()), 3)
        for call, shell, name in zip(self.ran(), ("sh", "bash", "bash"), ("prepare", "checks", "start")):
            self.assertLess(len(subprocess.list2cmdline(call)), 2 * container.SCRIPT_ARG_CAP)
            self.assertEqual(call[-6:-2], [shell, "-c", container.SCRIPT_VERIFY, shell])
            box = self.state / "containers" / call[call.index("--name") + 1]
            self.assertEqual((box / "fs" / call[-2].lstrip("/")).read_text(encoding="utf-8"), script(name))

    def test_a_script_the_preparation_changed_ends_the_run_with_its_cause(self):
        long = ["sh", "-c", "true\n" * container.SCRIPT_ARG_CAP]
        for command, cause in ((long, "could not verify the staged execution script; see execute.log"),
                               (["sh", "-c", "exit 125"], None)):  # the tool's own code
            with self.subTest(cause=cause), \
                    mock.patch.object(container, "attached", side_effect=[0, container.SCRIPT_REFUSED]):
                result = self.run_operation(command, prepare=["prepare"])
                self.assertEqual((result["state"], result.get("cause"), result["exit_code"]),
                                 ("failed" if cause else "done", cause, container.SCRIPT_REFUSED))

    @unittest.skipIf(os.name == "nt", "a POSIX shell runs the script")
    def test_a_staged_script_runs_as_on_the_command_line_and_only_with_its_hash(self):
        body = 'set -u\ntrap "echo left" EXIT\necho "$0 $#"\ncat\ncat <<\'END\'\nwritten\nEND\nexit 3\n\n'
        for shell in filter(shutil.which, ("sh", "bash")):
            files: dict[str, Path] = {}
            argv = container.staged([shell, "-c", body + "#" * container.SCRIPT_ARG_CAP], self.scratch, files)
            [(path, file)] = files.items()
            argv[argv.index(path)] = str(file)
            for script, code, said in ((argv, 3, f"{shell} 0\ngiven\nwritten\nleft\n"),
                                       ([shell, "-c", body], 3, f"{shell} 0\ngiven\nwritten\nleft\n")):
                done = subprocess.run(script, input="given\n", capture_output=True, text=True)
                self.assertEqual((done.returncode, done.stdout, done.stderr), (code, said, ""))
            file.write_text("echo changed\n", encoding="utf-8")
            done = subprocess.run(argv, input="given\n", capture_output=True, text=True)
            self.assertEqual((done.returncode, done.stdout), (container.SCRIPT_REFUSED, ""))
            self.assertIn("could not verify the staged command script", done.stderr)

    def test_a_command_outside_the_copy_or_with_an_unknown_phase_is_refused(self):
        for command in ({"argv": ["ls"], "cwd": "../elsewhere"}, {"argv": ["ls"], "cwd": "/etc"},
                        {"argv": ["ls"], "phase": "internet"}, {"argv": []}):
            with self.subTest(command=command), self.assertRaises(ValueError):
                container.run_commands(self.project, [command], image="fake/runtime:1", out_dir=self.out,
                                       engine=self.engine)
        self.assertEqual(self.calls(), [])

    # Guarantee 4: a record for every run.
    def test_every_run_is_recorded(self):
        self.run_operation(["exit", "4"], prepare=["exit", "0"])
        rows = [json.loads(row) for row in (self.out / container.RECORD_NAME).read_text(encoding="utf-8").splitlines()]
        self.assertEqual([row["phase"] for row in rows], ["prepare", "execute"])
        for row in rows:
            self.assertEqual(row["engine"], "fake")
            self.assertGreaterEqual(row["duration_seconds"], 0)
            self.assertIn("started_at", row)
        self.assertEqual(rows[0]["image"], "fake/runtime:1")
        self.assertEqual(rows[1]["command"], ["exit", "4"])
        self.assertEqual((rows[0]["outcome"], rows[0]["exit_code"]), ("exited", 0))
        self.assertEqual((rows[1]["outcome"], rows[1]["exit_code"]), ("exited", 4))
        self.assertEqual(len(rows[0]["copy"]["sha256"]), 64)

    # Guarantee 5: no engine, a declared gap and nothing on the host.
    def test_without_an_engine_the_gap_and_no_host_execution(self):
        empty = self.scratch / "empty-path"
        empty.mkdir()
        sentinel = self.scratch / "ran-on-host"
        command = [sys.executable, "-c", f"open({str(sentinel)!r}, 'w')"]
        started = []
        real_run, real_popen = subprocess.run, subprocess.Popen

        def spy_run(argv, *args, **kwargs):
            started.append(list(argv))
            return real_run(argv, *args, **kwargs)

        def spy_popen(argv, *args, **kwargs):
            started.append(list(argv))
            return real_popen(argv, *args, **kwargs)

        with mock.patch.dict(os.environ, {"PATH": str(empty)}), \
                mock.patch.object(container, "wsl_executable", return_value=None), \
                mock.patch.object(container.subprocess, "run", spy_run), \
                mock.patch.object(container.subprocess, "Popen", spy_popen), \
                mock.patch.object(container, "free_memory", return_value=64 * 2**30):
            result = container.run_in_container(self.project, command, image="fake/runtime:1", out_dir=self.out)
        self.assertEqual(result["state"], "gap")
        self.assertTrue(result["cause"] and result["remedy"])
        self.assertFalse(sentinel.exists())
        self.assertFalse(any(str(sentinel) in " ".join(argv) for argv in started))
        rows = (self.out / container.RECORD_NAME).read_text(encoding="utf-8").splitlines()
        self.assertEqual(json.loads(rows[-1])["outcome"], "gap")

    # Section 3: a pinned download with a wrong checksum is refused and leaves nothing.
    def test_a_wrong_checksum_is_refused(self):
        package = self.scratch / "served" / "kiri.rpm"
        package.parent.mkdir()
        package.write_bytes(b"not the pinned package")
        home = self.scratch / "engine-home"
        arch = container.architecture()
        with mock.patch.object(container, "KIRI_PACKAGES", {arch: ("kiri.rpm", "0" * 64)}), \
                mock.patch.object(container, "KIRI_URL", package.parent.as_uri() + "/{asset}"), \
                mock.patch("daodan.core.resolve_edges.time.sleep"):
            with self.assertRaises(container.Gap) as caught:
                container.kiri_files(home)
        self.assertIn("checksum", caught.exception.cause)
        self.assertTrue(caught.exception.remedy)
        self.assertEqual([path for path in home.rglob("*") if path.is_file()] if home.exists() else [], [])

    @unittest.skipUnless(os.name == "nt", "Daodan brings its own engine only on Windows")
    def test_own_engine_needs_free_disk_before_any_download(self):
        usage = types.SimpleNamespace(total=2**40, used=2**40 - 100 * 2**20, free=100 * 2**20)
        with mock.patch.object(container, "wsl_executable", return_value="wsl.exe"),                 mock.patch.object(container, "wsl", return_value=subprocess.CompletedProcess([], 0, b"", b"")),                 mock.patch.object(container, "engine_home", return_value=self.scratch / "home"),                 mock.patch.object(container.shutil, "disk_usage", return_value=usage),                 mock.patch.object(container, "download") as fetched:
            with self.assertRaises(container.Gap) as caught:
                container.own_engine()
        self.assertIn("free", caught.exception.cause)
        self.assertTrue(caught.exception.remedy)
        fetched.assert_not_called()

    def test_beside_a_running_kiri_of_the_user_daodan_starts_its_own_in_a_network_of_its_own(self):
        """D-219: Kiri engines in WSL share the VM's network namespace, where each builds at start and removes at stop
        the nftables table `kiri`. Daodan's daemon runs in a network namespace of its own, joined to the outside by
        pasta (`DAEMON`), so beside the user's running Kiri Daodan starts its own: WSL is asked only about Daodan's
        distribution, what an earlier run left of it ends once the engine is Daodan's to use (the lock), and nothing
        names the user's distribution (the owner's rule: never use, restart, stop or reconfigure it)."""
        events = []

        def wsl(*args, timeout=120):
            events.append(("wsl", args))
            return subprocess.CompletedProcess(args, 0, b"kiri\nUbuntu\n", b"")

        class Daemon:
            def __init__(self, argv, **_):
                events.append(("start", tuple(argv)))

            def poll(self):
                return None

            def wait(self, timeout=None):
                return 0

        lock = types.SimpleNamespace(LK_NBLCK=2, locking=lambda *_: events.append(("lock", ())))
        answer = subprocess.CompletedProcess([], 0, b"linux\n", b"")
        with mock.patch.object(container.os, "name", "nt"), mock.patch.dict(os.environ, {"DAODAN_CONTAINER": ""}), \
                mock.patch.dict(sys.modules, {"msvcrt": lock}), \
                mock.patch.object(container, "program", side_effect=AssertionError("no engine of the user's")), \
                mock.patch.object(container, "wsl_executable", return_value="wsl.exe"), \
                mock.patch.object(container, "wsl", side_effect=wsl), \
                mock.patch.object(container, "engine_home",
                                  return_value=self.scratch / "kiri" / container.KIRI_VERSION), \
                mock.patch.object(container, "ensure_distro", return_value=(False, "2026.05.26-r0")), \
                mock.patch.object(container.subprocess, "Popen", Daemon), \
                mock.patch.object(container, "cli", return_value=answer):
            engine = container.find_engine()
            engine.stop()
        self.assertEqual(engine.name, f"daodan-kiri@{container.KIRI_VERSION}+pasta@2026.05.26-r0")  # in every record
        self.assertEqual(engine.argv[1:3] + engine.argv[-3:], ("-d", container.DISTRO, "/usr/bin/docker", "-H",
                                                               container.SOCKET))
        terminate = ("wsl", ("--terminate", container.DISTRO))
        self.assertEqual([kind for kind, _ in events], ["lock", "wsl", "start", "wsl"])
        self.assertEqual((events[1], events[3]), (terminate, terminate))
        started = events[2][1]
        self.assertEqual(started[1:3] + started[-3:], ("-d", container.DISTRO, "/bin/sh", "-c", container.DAEMON))
        self.assertNotIn("kiri", [arg for _, args in events for arg in args])
        netns = container.NETNS
        self.assertIn(f"unshare --net={netns} true", container.DAEMON)
        self.assertIn(f"--netns {netns}", container.DAEMON)  # pasta joins it to the outside
        self.assertIn("KIRI_WSL_DIR=/run/daodan/wsl", container.DAEMON)
        self.assertIn(" KIRI_NO_UPDATE_CHECK=1;", container.DAEMON)  # Daodan alone chooses its engine's version
        self.assertTrue(container.DAEMON.endswith(f"exec nsenter --net={netns} /usr/bin/kiri daemon"))

    def test_no_engine_of_the_user_is_ever_started_on_any_system(self):
        """The owner's rule (7 December 2026): on every system the engine is always and only Daodan's own Kiri, never
        the Docker, Podman or Kiri the user has. A `docker` and a `podman` on PATH that would leave a mark, and answer
        as a Linux engine, are never started: on Windows and Linux as root Daodan's Kiri is found, on non-root Linux
        and macOS a gap until it runs there."""
        bin_dir, mark = self.scratch / "bin", self.scratch / "asked"
        bin_dir.mkdir()
        for name in ("docker", "podman"):  # the name `program` finds: `.cmd` on Windows
            if os.name == "nt":
                (bin_dir / f"{name}.cmd").write_text(f'@echo {name}>> "{mark}"\r\n@echo linux\r\n')
            else:
                script = bin_dir / name
                script.write_text(f'#!/bin/sh\necho {name} >> "{mark}"\necho linux\n')
                script.chmod(0o755)
        own = container.Engine(f"daodan-kiri@{container.KIRI_VERSION}", ("wsl.exe",))
        cases = (
            ("nt", "win32", 0, own),
            ("posix", "linux", 0, own),
            ("posix", "linux", 1000, container.NO_KIRI_LINUX_USER),
            ("posix", "darwin", 0, container.NO_KIRI_HERE),
        )
        for system, platform_name, euid, expected in cases:
            with self.subTest(system=system, platform=platform_name, euid=euid), \
                    mock.patch.dict(os.environ, {"PATH": str(bin_dir), "DAODAN_CONTAINER": ""}), \
                    mock.patch.object(container.os, "name", system), \
                    mock.patch.object(container.sys, "platform", platform_name), \
                    mock.patch.object(container.os, "geteuid", return_value=euid, create=True), \
                    mock.patch.object(container, "own_engine", return_value=own):
                try:
                    found = container.find_engine()
                except container.Gap as gap:
                    found = (gap.cause, gap.remedy)
            self.assertEqual(found, expected)
            self.assertFalse(mark.exists())

    def test_where_daodan_s_kiri_does_not_run_the_gap_comes_before_anything_is_looked_for_or_started(self):
        """Where Daodan's Kiri does not run yet (non-root Linux and macOS), `find_engine` and `own_engine` say so
        before looking for a program, starting a process or downloading anything: no engine takes Kiri's place.
        `DAODAN_CONTAINER=off` comes first (`unavailable`)."""
        refused = AssertionError("nothing is looked for, started or downloaded where Daodan's Kiri does not run")
        cases = (
            ("darwin", 0, container.NO_KIRI_HERE),
            ("linux", 1000, container.NO_KIRI_LINUX_USER),
        )
        with mock.patch.dict(os.environ, {"DAODAN_CONTAINER": ""}), \
                mock.patch.object(container, "program", side_effect=refused), \
                mock.patch.object(container.subprocess, "run", side_effect=refused), \
                mock.patch.object(container.subprocess, "Popen", side_effect=refused), \
                mock.patch.object(container, "download", side_effect=refused), \
                mock.patch.object(container.os, "name", "posix"):
            for platform_name, euid, expected in cases:
                with self.subTest(platform=platform_name, euid=euid), \
                        mock.patch.object(container.sys, "platform", platform_name), \
                        mock.patch.object(container.os, "geteuid", return_value=euid, create=True):
                    said = []
                    for acquire in (container.find_engine, container.own_engine):
                        try:
                            acquire()
                        except container.Gap as gap:
                            said.append((gap.cause, gap.remedy))
                    self.assertEqual(said, [expected] * 2)
            with mock.patch.dict(os.environ, {"DAODAN_CONTAINER": "off"}), \
                    mock.patch.object(container.sys, "platform", "linux"), \
                    mock.patch.object(container.os, "geteuid", return_value=0, create=True):
                off = container.unavailable()
        self.assertEqual(off.cause, container.OFF_CAUSE)

    def distro_fakes(self) -> types.SimpleNamespace:
        """`ensure_distro`'s world for the rest of the test: the pinned Alpine base served, Kiri's files, and a WSL that
        records each call and answers the command run in the distribution with `install` (code, stdout, stderr), or
        raises it; by default apk-tools 3.0.9's answer in Alpine 3.24 (notes, section 8)."""
        served, binaries = self.scratch / "served", self.scratch / "bin"
        served.mkdir()
        binaries.mkdir()
        arch = container.architecture()
        with tarfile.open(served / Path(container.ALPINE[arch][0]).name, "w:gz") as out:
            for name, content in {"etc/alpine-release": b"3.24.4\n", "etc/apk/keys/alpine.rsa.pub": b"a key\n"}.items():
                info = tarfile.TarInfo(name)
                info.size = len(content)
                out.addfile(info, io.BytesIO(content))
        for name in container.KIRI_FILES.values():
            (binaries / name).write_bytes(name.encode())
        world = types.SimpleNamespace(fetched=[], asked=[], imported={}, install=(
            0, b"(1/1) Installing passt (2026.05.26-r0)\nOK: 8784 KiB in 17 packages\n", b""))

        def download(url, target, *, sha256=None):
            world.fetched.append((url, sha256))
            return Path(shutil.copyfile(served / Path(url).name, target))

        def wsl(*args, timeout=120):
            world.asked.append(args)
            if args[0] == "--import":
                with tarfile.open(args[3]) as rootfs:
                    world.imported = {member.name: (member.mode, member.uid, rootfs.extractfile(member).read())
                                      for member in rootfs if member.isfile()}
            if args[0] != "-d":
                return subprocess.CompletedProcess(args, 0, b"", b"")
            if isinstance(world.install, BaseException):
                raise world.install
            return subprocess.CompletedProcess(args, *world.install)

        for name, fake in (("download", download), ("wsl", wsl), ("kiri_files", lambda home: binaries)):
            self.enterContext(mock.patch.object(container, name, side_effect=fake))
        return world

    def test_daodan_s_distribution_gets_pasta_from_apk_checked_against_its_pinned_base_s_keys(self):
        """pasta joins Daodan's distribution at import, installed by apk in the distribution from the repositories its
        pinned Alpine base names, the signature checked against the keys that base carries (apk's own defaults, never
        `--allow-untrusted`, never a package unpacked by hand): only the base is downloaded. The version apk says it
        installed is kept with the distribution and named by the engine. The folder is named by what decides the
        result, the install included, so a distribution imported another way is unregistered and imported again;
        once imported, it is used as it is."""
        home = self.scratch / "home"
        home.mkdir()
        world = self.distro_fakes()
        arch = container.architecture()
        older = {container.DISTRO: str(home / "distro-5e639bca07d0"), "kiri": r"C:\kiri"}
        with mock.patch.object(container, "registered_distros", return_value=("kiri", older)):
            self.assertEqual(container.ensure_distro(home), (False, "2026.05.26-r0"))
        self.assertEqual(world.fetched, [container.ALPINE[arch]])
        self.assertEqual([args[0] for args in world.asked], ["--unregister", "--import", "-d"])
        self.assertEqual(world.asked[2], ("-d", container.DISTRO, "--cd", "/", "--exec", *container.INSTALL_PASTA))
        self.assertEqual(container.INSTALL_PASTA, ("/sbin/apk", "add", "--no-cache", "passt"))
        self.assertNotIn("usr/bin/pasta", world.imported)
        self.assertEqual(world.imported["usr/bin/kiri"], (0o755, 0, b"kiri"))
        self.assertIn("etc/wsl.conf", world.imported)
        self.assertFalse((home / "rootfs.tar").exists())
        folders = [path for path in home.iterdir() if path.is_dir() and path.name.startswith("distro-")]
        self.assertEqual([str(folder) for folder in folders], [world.asked[1][2]])
        world.asked.clear()
        current = {container.DISTRO: str(folders[0]), "kiri": r"C:\kiri"}
        with mock.patch.object(container, "registered_distros", return_value=("kiri", current)):
            self.assertEqual(container.ensure_distro(home), (False, "2026.05.26-r0"))
            self.assertEqual(world.asked, [])
            with mock.patch.object(container, "INSTALL_PASTA", (*container.INSTALL_PASTA, "nftables")):
                container.ensure_distro(home)
        self.assertEqual([args[0] for args in world.asked], ["--unregister", "--import", "-d"])
        self.assertNotEqual(world.asked[1][2], str(folders[0]))
        self.assertEqual(world.fetched, [container.ALPINE[arch]])

    def test_a_failed_pasta_install_is_a_gap_and_leaves_no_distribution_registered(self):
        """apk's answers in Alpine 3.24 (notes, section 7) when the mirror is not reached, when the index's signature
        does not verify against the base's keys, when the package is not there, and no answer in time: each a Gap with
        apk's words and a remedy, the distribution unregistered and its folder gone. One that stays registered (its
        removal failed, or a run ended between import and install) has no record of pasta, so the next start imports
        it again: never a start without pasta."""
        world = self.distro_fakes()
        fetching = "WARNING: fetching https://dl-cdn.alpinelinux.org/alpine/v3.24/main/x86_64/APKINDEX.tar.gz: "
        unselected = "ERROR: unable to select packages:\n  passt (no such package):\n    required by: world[passt]\n"
        installed = world.install
        for index, (answer, cause, remedy) in enumerate((
                ((1, b"", f"{fetching}DNS: transient error (try again later)\n{unselected}".encode()), "DNS", "connection"),
                ((1, b"", f"{fetching}UNTRUSTED signature\n{unselected}".encode()), "UNTRUSTED signature", "keys"),
                ((1, b"", unselected.encode()), "passt (no such package)", "update Daodan"),
                (subprocess.TimeoutExpired("wsl.exe", 300), "300 s", "connection"))):
            home = self.scratch / f"home-{index}"
            home.mkdir()
            world.install, world.asked = answer, []
            with self.subTest(cause), \
                    mock.patch.object(container, "registered_distros", return_value=("kiri", {"kiri": r"C:\kiri"})):
                with self.assertRaises(container.Gap) as caught:
                    container.ensure_distro(home)
                self.assertIn(cause, caught.exception.cause)
                self.assertIn(remedy, caught.exception.remedy)
                self.assertEqual([args[:2] for args in world.asked],
                                 [("--import", container.DISTRO), ("-d", container.DISTRO),
                                  ("--unregister", container.DISTRO)])
                self.assertFalse(Path(world.asked[0][2]).exists())
                self.assertFalse((home / "rootfs.tar").exists())
        left = {container.DISTRO: world.asked[0][2], "kiri": r"C:\kiri"}  # its removal failed
        Path(left[container.DISTRO]).mkdir()
        world.install, world.asked = installed, []
        with mock.patch.object(container, "registered_distros", return_value=("kiri", left)):
            self.assertEqual(container.ensure_distro(home), (False, "2026.05.26-r0"))
        self.assertEqual([args[0] for args in world.asked], ["--unregister", "--import", "-d"])

    def test_an_imported_distribution_is_used_whichever_folder_carries_the_long_path_prefix(self):
        """WSL's `BasePath` and Daodan's own folder (a LOCALAPPDATA given as `\\\\?\\D:\\...`) may each carry the
        `\\\\?\\` prefix of long paths or not: compared in one form, the distribution already imported is used as it is,
        never unregistered and imported again with its images lost."""
        home = self.scratch / "home"
        home.mkdir()
        world = self.distro_fakes()
        with mock.patch.object(container, "registered_distros", return_value=(None, {})):
            container.ensure_distro(home)
        folder, prefix = world.asked[0][2], "\\\\?\\"
        world.asked.clear()
        pairs = [(home, prefix + folder)]
        if os.name == "nt":  # only there is a path with the prefix a path
            pairs += [(Path(prefix + str(home)), folder), (Path(prefix + str(home)), prefix + folder)]
        for given, registered in pairs:
            with self.subTest(home=str(given), registered=registered), \
                    mock.patch.object(container, "registered_distros",
                                      return_value=(None, {container.DISTRO: registered})):
                self.assertEqual(container.ensure_distro(given), (True, "2026.05.26-r0"))
        self.assertEqual(world.asked, [])

    def test_a_distribution_registered_in_the_old_shared_folder_is_made_again_in_the_new_one(self):
        """`DAODAN_SHARED_DIR` decides where the distribution's folder is (`engine_home`). Named again, with the
        distribution still registered in the old place, it is not reused (WSL's `BasePath` is not the new folder):
        unregistered, which WSL ends with its own disk, and imported again in the new folder, the Alpine base
        downloaded there. Daodan moves nothing and removes no folder of the old place."""
        world = self.distro_fakes()
        old, new = self.scratch / "old", self.scratch / "new"
        default = {"LOCALAPPDATA": str(self.scratch / "default"), "XDG_CACHE_HOME": str(self.scratch / "default")}
        with mock.patch.dict(os.environ, {**default, "DAODAN_SHARED_DIR": str(old)}):
            old_home = container.engine_home()
            old_home.mkdir(parents=True, exist_ok=True)
            with mock.patch.object(container, "registered_distros", return_value=(None, {})):
                container.ensure_distro(old_home)
            registered = world.asked[0][2]
            self.assertEqual(Path(registered).parent, old / "engines" / "kiri" / container.KIRI_VERSION)
            world.asked.clear()
            with mock.patch.object(container, "registered_distros",
                                   return_value=(None, {container.DISTRO: registered})):
                container.ensure_distro(container.engine_home())  # the setting unchanged: used as it is
            self.assertEqual(world.asked, [])
        with mock.patch.dict(os.environ, {**default, "DAODAN_SHARED_DIR": str(new)}):
            new_home = container.engine_home()
            new_home.mkdir(parents=True, exist_ok=True)
            with mock.patch.object(container, "registered_distros",
                                   return_value=(None, {container.DISTRO: registered})):
                container.ensure_distro(new_home)
        self.assertEqual([args[0] for args in world.asked], ["--unregister", "--import", "-d"])
        self.assertEqual(Path(world.asked[1][2]).parent, new / "engines" / "kiri" / container.KIRI_VERSION)
        self.assertEqual(len(world.fetched), 2)  # the base once in each place
        self.assertTrue(Path(registered).is_dir())  # nothing of the old place is removed by Daodan


def test_each_unit_of_an_analyzer_keeps_its_own_part_of_the_time_and_of_it_a_half_for_the_index():
    """Two Python services in 1000 s: the first may take 500, and its preparation no more than what leaves the index
    its own time, up to a half. What the first did not use is the second's; a wait for the person costs neither."""
    clock = container.StageTime(1000)
    clock.unit(2)
    assert clock.allow(3000) == 500 and clock.allow(30) == 30
    clock.keep(3000)
    assert clock.allow(1800) == 250
    clock.keep(100)
    assert clock.allow(1800) == 400
    clock.keep(0)
    assert clock.allow(1800) == 500
    clock.add("prepare", 300, "exited", 0, waited=100)
    clock.unit(1)
    assert clock.left == clock.allow(3000) == 800
    clock.add("execute", 800, "timeout")
    assert clock.allow(3000) == 0
    clock.keep(3000)  # with nothing left nothing is kept back, and nothing is given
    assert clock.allow(3000) == 0
    assert clock.phases == [{"phase": "prepare", "seconds": 300, "outcome": "exited", "waited": 100},
                            {"phase": "execute", "seconds": 800, "outcome": "timeout"}]


def test_a_bind_source_above_the_project_is_an_empty_folder_at_its_target(tmp_path):
    """`..` (a CI service's `./..:/data`) is `.` beside the copy's `work/`, which holds none of its files: the target
    is an empty folder, as the engine makes for a missing source, never the project under mangled names."""
    copy = tmp_path / "copy.tar"
    with tarfile.open(copy, "w") as tar:
        folder, app = tarfile.TarInfo("work"), tarfile.TarInfo("work/app.py")
        folder.type, app.size = tarfile.DIRTYPE, 9
        tar.addfile(folder)
        tar.addfile(app, io.BytesIO(b"print(1)\n"))
    with container.bound(copy, [["..", "/data"], [".", "/app"]]) as out, tarfile.open(fileobj=out) as tar:
        assert sorted(tar.getnames()) == ["app", "app/app.py", "data"]


def behind(command: str, folder: Path) -> list[str]:
    """`command` with the gateway at 127.0.0.1 as its only resolver, in a mount namespace of its own: what a container
    of a run gets by mounting the run's `resolv.conf` (`container.resolver`). The gateway keeps the machine's resolver,
    as the proxy's container keeps the engine's."""
    names = folder / "resolv.conf"
    names.write_text("nameserver 127.0.0.1\n", encoding="ascii")
    return ["unshare", "--mount", "sh", "-c", f"mount --bind {shlex.quote(str(names))} /etc/resolv.conf && {command}"]


@unittest.skipUnless(os.environ.get("MODAL_TASK_ID"), "a real proof on Modal (tests/modal_pytest.py)")
def test_on_modal_the_proxy_opens_an_allowed_host_at_the_global_address_it_resolves_to():
    """`T3.A`: the proxy resolves an allowed host, checks the address and connects to it: a TLS client told of no
    proxy, which reached it by the name alone, completes its handshake with the registry and checks the registry's
    own certificate."""
    server, ports = gateway("registry.npmjs.org")
    try:
        with socket.create_connection(("127.0.0.1", ports["tls"]), timeout=30) as client, \
                ssl.create_default_context().wrap_socket(client, server_hostname="registry.npmjs.org") as tls:
            tls.sendall(b"HEAD / HTTP/1.1\r\nHost: registry.npmjs.org\r\nConnection: close\r\n\r\n")
            assert tls.recv(1024).startswith(b"HTTP/1.1 ")
        assert "ACCESS_DENIED" in refused_in_tls(ports["tls"], "pypi.org")
    finally:
        server.kill()
        server.wait()


@unittest.skipUnless(os.environ.get("MODAL_TASK_ID"), "a real proof on Modal (tests/modal_pytest.py)")
def test_on_modal_apt_updates_and_downloads_from_debian_s_plain_http_archive_through_the_proxy(tmp_path):
    """Debian's own apt, its sources plain HTTP as the image names them and no proxy named to it, behind the gateway
    with deb.debian.org given as `http://deb.debian.org`: the signed indexes and a package come, and the gateway
    refuses nothing apt asks."""
    server, _ = gateway("http://deb.debian.org", ports="53,80,443,3128")
    try:
        for folder in ("lists/partial", "cache/archives/partial"):
            (tmp_path / folder).mkdir(parents=True)
        options = shlex.join(["-o", f"Dir::State::Lists={tmp_path}/lists", "-o", f"Dir::Cache={tmp_path}/cache",
                              "-o", "APT::Sandbox::User=root", "-o", "Debug::NoLocking=1"])
        update = subprocess.run(behind(f"apt-get {options} update", tmp_path), capture_output=True, text=True,
                                timeout=600)
        print(update.stdout[-2000:], update.stderr[-2000:], flush=True)
        assert update.returncode == 0 and "InRelease" in update.stdout
        got = subprocess.run(behind(f"apt-get {options} download hello", tmp_path), cwd=tmp_path, capture_output=True,
                             text=True, timeout=600)
        print(got.stdout[-1000:], got.stderr[-1000:], flush=True)
        assert got.returncode == 0 and list(tmp_path.glob("hello_*.deb"))
    finally:
        server.kill()
        refused = egress.refused(server.stdout.read())
        server.wait()
    assert refused == []


@unittest.skipUnless(os.environ.get("MODAL_TASK_ID"), "a real proof on Modal (tests/modal_pytest.py)")
def test_on_modal_the_git_recipe_installs_from_debian_s_archive_through_a_proxy_open_only_to_its_hosts(tmp_path):
    """`preparation.NEEDS["git"]`'s own line, behind a gateway open only to the recipe's hosts (canonical ones): apt
    reaches the archive by plain HTTP and asks nothing else, no https connection the image could not verify."""
    from daodan.core import preparation
    hosts = preparation.NEEDS["git"]["hosts"]
    assert all(egress.decide(host, "/work/p", egress.load("/work/p")) == "allow" for host in hosts)
    server, _ = gateway(*hosts, ports="53,80,443,3128")
    try:
        done = subprocess.run(behind(" && ".join(preparation.NEEDS["git"]["setup"]) + " && git --version", tmp_path),
                              capture_output=True, text=True, timeout=600)
        print(done.stdout[-2000:], done.stderr[-2000:], flush=True)
        assert done.returncode == 0 and "git version" in done.stdout
    finally:
        server.kill()
        refused = egress.refused(server.stdout.read())
        server.wait()
    assert refused == []


SMOKE = os.environ.get("DAODAN_CONTAINER_SMOKE") == "1"
ALPINE = "alpine:3.24@sha256:f59abe656b692d901e184be3445e084786602108599d2a51d229c0f5a48c71bf"
# nft in a root of its own inside Daodan's distribution, fetched and checked by apk; it reads the namespace it runs in.
PROBE = ("[ -x /opt/daodan-probe/usr/sbin/nft ] || apk --root /opt/daodan-probe --initdb --keys-dir /etc/apk/keys "
         "--repositories-file /etc/apk/repositories --no-cache --quiet add nftables")
# What the network namespace of every WSL distribution holds, read from Daodan's distribution outside its own.
SHARED = ("chroot /opt/daodan-probe nft list ruleset; ip -o link | cut -d: -f2 | sort; ip route; ip -6 route; "
          "cat /proc/sys/net/ipv4/ip_forward /proc/sys/net/ipv6/conf/all/forwarding")


def user_settings() -> dict:
    """What the user owns and the operation must leave as it was: PATH, Docker config and contexts, WSL."""
    settings = {"PATH": os.environ.get("PATH")}
    docker = Path(os.environ.get("DOCKER_CONFIG") or Path.home() / ".docker")
    settings["docker"] = tree_digest(docker) if docker.is_dir() else None
    if os.name == "nt":
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as key:
            settings["user PATH"] = winreg.QueryValueEx(key, "Path")[0]
        default, folders = container.registered_distros()
        # Daodan's distribution is not the user's: that it is registered counts, not the folder an import names.
        settings["wsl"] = (default, {name: path for name, path in folders.items() if name != container.DISTRO},
                           container.DISTRO in folders)
    return settings


@unittest.skipUnless(SMOKE, "set DAODAN_CONTAINER_SMOKE=1 to run a real container")
class RealEngineSmokeTest(unittest.TestCase):
    def test_memory_kills_are_reported_in_preparation_and_execution_but_an_exit_code_alone_is_not_proof(self):
        from daodan.core import preparation

        with tempfile.TemporaryDirectory() as scratch, container.lease() as engine:
            project = Path(scratch) / "project"
            project.mkdir()
            (project / "eat.py").write_text("held = []\nwhile True:\n    held.append(b'x' * 2**24)\n")
            eat = ["/usr/bin/python3", "eat.py"]
            for name, prepare, command in (("prepare", eat, ["true"]), ("execute", None, eat),
                                           ("ordinary", None, ["sh", "-c", "exit 137"])):
                with self.subTest(name=name):
                    seen = container.run_in_container(project, command, prepare=prepare, engine=engine, keep_engine=True,
                                                      image=preparation.IMAGE, out_dir=Path(scratch) / name,
                                                      memory=256 * 2**20, memory_exact=True, timeout=45, prepare_timeout=45)
                    gaps = [g for g in seen.get("gaps", []) if g["kind"] == "memory_limit_reached"]
                    if name == "ordinary":
                        self.assertEqual(seen.get("exit_code"), 137)
                        self.assertFalse(gaps)
                    else:
                        self.assertTrue(gaps, seen)
                        self.assertIn(name, gaps[0]["detail"])
                        self.assertIn("memory", seen.get("cause", ""))

    def test_prepare_timeout_releases_the_project_and_its_one_time_permission(self):
        """Stop an active preparation, then use the same lease for a fresh analysis. The processes are read from
        procfs: the host's on Linux, the distribution's on Windows, which sees those of its containers."""
        import contextlib

        with tempfile.TemporaryDirectory() as scratch, contextlib.ExitStack() as stack:
            project = Path(scratch) / "project"
            project.mkdir()
            ran = Path(scratch) / "host-marker"
            traps = ("unshare", "nsenter", "kiri", "docker", "pasta", "wsl")
            for name in traps:  # one started leaves the marker, or on Windows is refused: either fails the test
                program = project / (f"{name}.exe" if os.name == "nt" else name)
                program.write_text(f'#!/bin/sh\n: > "{ran}"\nexit 1\n')
                program.chmod(0o755)
            stack.enter_context(contextlib.chdir(project))
            stack.enter_context(mock.patch.dict(os.environ, {"PATH": "." + os.pathsep + os.environ["PATH"]}))
            self.assertEqual({Path(shutil.which(name)).resolve().parent for name in traps}, {project.resolve()})
            engine = stack.enter_context(container.lease())
            name, host = str(project.resolve()), "once.example.com"
            marker = "preparing-" + project.parent.name
            (project / "prepare.sh").write_text("set -e\ntouch preparing\nsleep 3600 &\necho ready\nwait\n", newline="\n")
            (project / "execute.sh").write_text("test ! -e preparing && touch started && echo started\n", newline="\n")
            original = tree_digest(project)
            receipts = set(container.volume_registry().glob("*.json"))
            observed = set()
            workers = set()
            shell = container.distro_argv() if os.name == "nt" else ()
            table = ("for p in /proc/[0-9]*; do printf '%s\\t%s\\t%s\\n' \"${p#/proc/}\" "
                     "\"$(tr '\\000\\n' '\\037 ' < $p/cmdline)\" \"$(cat $p/task/*/children)\"; done 2>/dev/null")

            def processes():
                """Every process by its number: its arguments and its children's numbers."""
                said = subprocess.run([*shell, "/bin/sh", "-c", table], stdin=subprocess.DEVNULL, capture_output=True,
                                      timeout=60, check=False).stdout.decode("utf-8", "replace")
                rows = (line.split("\t") for line in said.splitlines() if line.count("\t") == 2)
                return {pid: (argv.split("\037"), children.split()) for pid, argv, children in rows}

            def progress(phase, chunk):
                if phase == "prepare" and chunk:
                    running = processes()
                    observed.update(pid for pid, (argv, _) in running.items() if marker in argv)
                    for pid in observed:
                        workers.update(running.get(pid, ((), ()))[1])

            options = dict(image=ALPINE, engine=engine, keep_engine=True, memory=256 * 2**20, timeout=30)
            out = Path(scratch) / "first"
            with egress.analysis(name), container.phase_reporting(progress):
                egress.respond(host, name, "once")
                self.assertEqual(egress.decide(host, name, egress.load(name), egress.session(name)), "allow")
                result = container.run_in_container(project, ["sh", "execute.sh"], prepare=["sh", "prepare.sh", marker],
                                                    out_dir=out, prepare_timeout=5, **options)
            self.assertEqual(result["state"], "failed", result)
            self.assertIn("preparation timeout", result["cause"])
            self.assertEqual((out / "prepare.log").read_text().strip(), "ready")
            rows = [json.loads(line) for line in (out / container.RECORD_NAME).read_text().splitlines()]
            self.assertIn(("prepare", "timeout"), [(r["phase"], r["outcome"]) for r in rows])
            self.assertFalse(any(row["phase"] == "execute" for row in rows))
            self.assertTrue(observed, "preparation process never observed")
            self.assertTrue(workers, "background job never observed")
            left = processes()
            self.assertTrue(left, "the processes could not be read after the stop")
            self.assertFalse((observed | workers) & set(left), left)
            self.assertEqual(set(container.volume_registry().glob("*.json")), receipts)
            self.assertEqual(tree_digest(project), original)

            with egress.analysis(name):
                self.assertEqual(egress.decide(host, name, egress.load(name), egress.session(name)), "ask")
                second = Path(scratch) / "second"
                result = container.run_in_container(project, ["sh", "execute.sh"], out_dir=second, **options)
            self.assertEqual(result["state"], "done", result)
            self.assertEqual((second / "execute.log").read_text().strip(), "started")
            self.assertEqual(tree_digest(project), original)
            stack.close()
            self.assertFalse(ran.exists())
            if os.name == "nt":  # nor the engine: its distribution is stopped
                running = container.wsl("--list", "--running", "--quiet").stdout.decode("utf-8", "replace").split()
                self.assertNotIn(container.DISTRO, running)

    def test_kiri_named_outputs_on_interruption_and_substitution(self):
        with tempfile.TemporaryDirectory() as scratch, container.lease() as engine:
            project = Path(scratch) / "project"
            project.mkdir()
            for directory in (False, True):
                out = Path(scratch) / ("directory" if directory else "partial")
                script = "mkdir /out && echo ready > /out/driver.log && echo marker > /out/extra"
                if directory:
                    script += " && mkdir /out/report.json && echo marker > /out/report.json/raw"
                result = container.run_in_container(
                    project, ["sh", "-c", script + " && exit 1"], image=ALPINE, engine=engine, keep_engine=True,
                    out_dir=out, outputs={"/out": ["report.json", "driver.log"]}, memory=256 * 2**20, timeout=30)
                self.assertEqual(result["state"], "failed" if directory else "done", result)
                if directory:
                    self.assertIn("expected one regular file", result["cause"])
                    self.assertEqual(list((out / "out").iterdir()), [])
                else:
                    self.assertEqual(result["exit_code"], 1)
                    self.assertEqual([p.name for p in (out / "out").iterdir()], ["driver.log"])

    def test_preparation_cannot_change_a_staged_execute_script(self):
        with tempfile.TemporaryDirectory(prefix="daodan-staged-command-") as scratch:
            project, out = Path(scratch) / "project", Path(scratch) / "out"
            project.mkdir()
            rewrite = (f"for file in {container.STATE}/commands/*.sh; do "
                       "printf 'exit 0\\n' > \"$file\" || exit 1; done")
            commands = [{"argv": ["sh", "-c", rewrite], "phase": "prepare"},
                        *({"argv": ["printf", "%s", "word " * 500]} for _ in range(8))]
            result = container.run_commands(project, commands, image=ALPINE, out_dir=out,
                                            memory=256 * 2**20, timeout=30, prepare_timeout=30)
            self.assertEqual(result["state"], "failed", result)
            self.assertEqual(result["exit_code"], container.SCRIPT_REFUSED, result)
            self.assertIn("could not verify the staged command script",
                          (out / "execute.log").read_text(encoding="utf-8"))
            self.assertTrue(all(answer["returncode"] is None for answer in result["results"]))

    def test_one_container_on_this_machine(self):
        free = container.free_memory()
        if free is not None and free < 4 * 2**30:
            self.skipTest(f"{free / 2**30:.1f} GB free, under 4 GB")
        before = user_settings()
        try:
            engine = container.find_engine()
        except container.Gap as gap:
            self.skipTest(f"no engine: {gap.cause}")
        scratch = Path(tempfile.mkdtemp(prefix="daodan-container-smoke-"))
        self.addCleanup(shutil.rmtree, scratch, ignore_errors=True)
        project = scratch / "project"
        (project / "src").mkdir(parents=True)
        (project / "package.json").write_text('{"name": "smoke"}\n')
        (project / "src" / "a.js").write_text("module.exports = 1;\n")
        digest = tree_digest(project)
        script = ("mkdir -p /out; "
                  "if wget -q -T 3 -O /dev/null http://example.com; then echo open; else echo refused; fi > /out/network.txt; "
                  "wget -q -T 30 -O /out/page.html https://pypi.org/simple/pip/; "
                  "echo changed > /work/package.json && cat /work/package.json > /out/write.txt; "
                  "ls /work > /out/listing.txt")
        started = time.monotonic()
        result = container.run_in_container(project, ["sh", "-c", script], image=ALPINE, out_dir=scratch / "out",
                                            outputs=["/out"], engine=engine, memory=256 * 2**20, pids=64, timeout=120)
        print(json.dumps({"engine": engine.name, "seconds": round(time.monotonic() - started, 1), **result}))
        self.assertEqual(result["state"], "done", result)
        self.assertEqual((scratch / "out" / "out" / "network.txt").read_text().strip(), "refused")
        self.assertIn(".whl", (scratch / "out" / "out" / "page.html").read_text())  # BusyBox's wget opens no tunnel
        self.assertEqual((scratch / "out" / "out" / "write.txt").read_text().strip(), "changed")
        self.assertEqual((scratch / "out" / "out" / "listing.txt").read_text().split(), ["package.json", "src"])
        self.assertEqual(tree_digest(project), digest)
        self.assertEqual(user_settings(), before)

    def test_a_program_told_of_no_proxy_reaches_an_allowed_host_by_its_name_and_no_other(self):
        """The run's gateway on a real engine: a container of the run has no proxy variable and one resolver, the
        proxy; a TLS client checks the registry's own certificate through it, plain HTTP to the same host is refused
        at once with an answer the client reads, and a host nobody allowed is refused in the client's protocol and
        named in the result. An address and another port have no route at all."""
        engine = container.find_engine()
        self.addCleanup(engine.stop)
        scratch = Path(tempfile.mkdtemp(prefix="daodan-gateway-smoke-"))
        self.addCleanup(shutil.rmtree, scratch, ignore_errors=True)
        (scratch / "project").mkdir()
        probe = """
import http.client, os, socket, ssl, urllib.request
print("variables", sorted(name for name in os.environ if name.lower().endswith("_proxy")))
print("resolver", open("/etc/resolv.conf").read().split())
print("name", socket.gethostbyname("pypi.org") == open("/etc/resolv.conf").read().split()[1])
print("https", urllib.request.urlopen("https://pypi.org/simple/", timeout=30).status)
plain = http.client.HTTPConnection("pypi.org", 80, timeout=30)
plain.request("HEAD", "/")
print("http", plain.getresponse().status)
try:
    urllib.request.urlopen("https://example.com/", timeout=30)
    print("denied", "reached")
except OSError as refusal:
    print("denied", "ACCESS_DENIED" in str(refusal))
for target in (("1.1.1.1", 443), ("pypi.org", 8443)):
    try:
        socket.create_connection(target, timeout=5).close()
        print("route", "open")
    except OSError:
        print("route", "none")
try:
    open("/etc/resolv.conf", "a").close()
    print("writes", "open")
except OSError:
    print("writes", "refused")
"""
        container.pin(lambda *args, timeout=300: container.cli(engine, *args, timeout=timeout),
                      container.PROXY_IMAGE, 600)
        result = container.run_commands(scratch / "project", [
            {"tool": "python", "argv": ["python", "-c", probe], "phase": "prepare"},
            {"tool": "sh", "argv": ["sh", "-c", "wget -O /dev/null http://pypi.org/ 2>&1; echo code=$?"],
             "phase": "prepare"}],
            image=container.PROXY_IMAGE, out_dir=scratch / "out", engine=engine, keep_engine=True,
            memory=256 * 2**20, pids=64, timeout=120, prepare_timeout=300)
        print(json.dumps(result, indent=1))
        self.assertEqual(result["state"], "done", result)
        told, busybox = result["results"]
        said = dict(line.split(" ", 1) for line in told["stdout"].splitlines() if " " in line)
        self.assertEqual(told["returncode"], 0, told)
        self.assertEqual(said["variables"], "[]")
        self.assertRegex(said["resolver"], r"^\['nameserver', '\d+\.\d+\.\d+\.\d+'\]$")
        self.assertEqual((said["name"], said["https"], said["http"]), ("True", "200", "403"))
        self.assertEqual((said["denied"], said["writes"]), ("True", "refused"))
        self.assertEqual([line for line in told["stdout"].splitlines() if line.startswith("route")], ["route none"] * 2)
        # BusyBox's `wget`, which closes its side once it has asked: it found the name and read the refusal
        self.assertIn("code=1", busybox["stdout"], busybox)
        self.assertNotIn("bad address", busybox["stdout"])
        self.assertIn("403", busybox["stdout"])
        named = {row.get("host") for key in ("refused", "asked", "gaps") for row in result.get(key) or ()
                 if isinstance(row, dict)}
        self.assertIn("example.com", named)

    def test_a_pod_joiner_resolves_its_service_and_reaches_an_allowed_host_through_the_gateway(self):
        """A container joining `--network container:<pod>` mounts the run's read-only `resolv.conf` (`volume-subpath`)
        while keeping the pod's `/etc/hosts` for its services, whereas a project service in the same pod gets no
        outside resolver."""
        free = container.free_memory()
        if free is not None and free < 4 * 2**30:
            self.skipTest(f"{free / 2**30:.1f} GB free, under 4 GB")
        engine = container.find_engine()
        self.addCleanup(engine.stop)
        scratch = Path(tempfile.mkdtemp(prefix="daodan-pod-gateway-smoke-"))
        self.addCleanup(shutil.rmtree, scratch, ignore_errors=True)
        (scratch / "project").mkdir()
        server = (
            "import socket\n"
            "try:\n"
            "    socket.getaddrinfo('pypi.org', 443)\n"
            "    outside = b'resolved\\n'\n"
            "except OSError:\n"
            "    outside = b'unresolved\\n'\n"
            "with socket.create_server(('127.0.0.1', 18080)) as srv:\n"
            "    while True:\n"
            "        conn, _ = srv.accept()\n"
            "        try:\n"
            "            conn.sendall(outside)\n"
            "        except OSError:\n"
            "            pass\n"
            "        conn.close()\n"
        )
        probe = (
            "import os, socket, urllib.request\n"
            "print('variables', sorted(name for name in os.environ if name.lower().endswith('_proxy')))\n"
            "print('resolver', open('/etc/resolv.conf').read().split())\n"
            "print('host', socket.gethostbyname('svc'))\n"
            "with socket.create_connection(('svc', 18080), timeout=5) as conn:\n"
            "    print('service_outside', conn.recv(32).decode().strip())\n"
            "print('https', urllib.request.urlopen('https://pypi.org/simple/', timeout=30).status)\n"
            "try:\n"
            "    open('/etc/resolv.conf', 'a').close()\n"
            "    print('writes', 'open')\n"
            "except OSError:\n"
            "    print('writes', 'refused')\n"
        )
        service = {"name": "svc", "image": container.PROXY_IMAGE, "host": "svc", "ports": [18080],
                   "env": {}, "args": [], "command": ["python3", "-c", server]}
        with container.beside([service], {}):
            result = container.run_commands(scratch / "project", [
                {"tool": "python", "argv": ["python", "-c", probe], "phase": "execute"}],
                image=container.PROXY_IMAGE, out_dir=scratch / "out", engine=engine, keep_engine=True,
                memory=256 * 2**20, pids=64, timeout=120, prepare_timeout=300)
        print(json.dumps(result, indent=1))
        self.assertEqual(result["state"], "done", result)
        self.assertEqual([row["outcome"] for row in result.get("services") or ()], ["ready"], result)
        [told] = result["results"]
        said = dict(line.split(" ", 1) for line in told["stdout"].splitlines() if " " in line)
        self.assertEqual(told["returncode"], 0, told)
        self.assertEqual(said["variables"], "[]")
        self.assertRegex(said["resolver"], r"^\['nameserver', '\d+\.\d+\.\d+\.\d+'\]$")
        self.assertEqual(said["host"], "127.0.0.1")
        self.assertEqual(said["service_outside"], "unresolved")
        self.assertEqual(said["https"], "200")
        self.assertEqual(said["writes"], "refused")

    def test_commands_as_data_in_one_container(self):
        free = container.free_memory()
        if free is not None and free < 4 * 2**30:
            self.skipTest(f"{free / 2**30:.1f} GB free, under 4 GB")
        engine = container.find_engine()
        self.addCleanup(engine.stop)
        scratch = Path(tempfile.mkdtemp(prefix="daodan-commands-smoke-"))
        self.addCleanup(shutil.rmtree, scratch, ignore_errors=True)
        (scratch / "project" / "src").mkdir(parents=True)
        (scratch / "project" / "src" / "a.py").write_text("x = 1\n")
        reach = "import urllib.request; urllib.request.urlopen('https://pypi.org/simple/', timeout=20); print('reached')"
        commands = [{"tool": "sh", "argv": ["sh", "-c", "echo out; echo err >&2; exit 3"], "phase": "execute"},
                    {"tool": "pwd", "argv": ["pwd"], "cwd": "src", "phase": "execute"},
                    {"tool": "python", "argv": ["python", "-c", reach], "phase": "prepare"},
                    {"tool": "python", "argv": ["python", "-c", reach], "phase": "execute"}]
        container.pin(lambda *args, timeout=300: container.cli(engine, *args, timeout=timeout),
                      container.PROXY_IMAGE, 600)
        df = ("system", "df", "--format", "{{.Type}}={{.TotalCount}}")
        held = container.checked(container.cli(engine, *df), "system df").stdout
        result = container.run_commands(scratch / "project", commands, image=container.PROXY_IMAGE,
                                        out_dir=scratch / "out", engine=engine, keep_engine=True,
                                        memory=256 * 2**20, pids=64, timeout=120, prepare_timeout=120)
        print(json.dumps(result, indent=1))
        self.assertEqual(result["state"], "done", result)
        first, folder, early, late = result["results"]
        self.assertEqual((first["returncode"], first["stdout"], first["stderr"]), (3, "out\n", "err\n"))
        self.assertEqual(folder["stdout"].strip(), "/work/src")
        self.assertEqual((early["returncode"], early["stdout"].strip()), (0, "reached"))
        self.assertEqual((late["returncode"], late["stdout"].strip()), (0, "reached"))  # behind the same proxy
        self.assertEqual(container.checked(container.cli(engine, *df), "system df").stdout, held)

    @unittest.skipUnless(os.name == "nt", "Daodan brings its own engine only on Windows")
    def test_own_engine_leaves_the_network_wsl_shares_as_it_was(self):
        """D-219, on this machine: every WSL distribution shares the VM's network namespace, where a Kiri builds and
        removes its nftables table. Daodan's runs in a namespace of its own (`DAEMON`), so that shared namespace
        (tables, links, routes, forwarding) is the same before, during and after a run of Daodan's engine, and
        `nft monitor` there sees no event while it pulls, runs a container without network and lets a preparation
        reach a registry through the proxy; Daodan's table is in its own namespace. The shared namespace is read
        from Daodan's distribution, outside its namespace, with nft installed by apk into a root of its own
        (`PROBE`). The import is part of the run: the distribution is imported again, so apk's install of pasta, with
        the shared namespace's sockets, is between `before` and `installed`. Another engine that changes the shared
        namespace meanwhile fails it too: the output says what."""
        free = container.free_memory()
        if free is not None and free < 4 * 2**30:
            self.skipTest(f"{free / 2**30:.1f} GB free, under 4 GB")
        before_settings = user_settings()
        home = container.engine_home()
        container.ensure_distro(home)
        argv = container.distro_argv()

        def shell(script: str) -> str:
            answer = subprocess.run([*argv, "/bin/sh", "-c", script], capture_output=True, text=True, timeout=600)
            self.assertEqual(answer.returncode, 0, answer.stdout + answer.stderr)
            return answer.stdout

        shell(PROBE)
        before = shell(SHARED)
        container.remove_distro()
        pasta = container.ensure_distro(home)[1]
        shell(PROBE)
        installed = shell(SHARED)
        engine = container.find_engine()
        self.assertEqual(engine.name, f"daodan-kiri@{container.KIRI_VERSION}+pasta@{pasta}")
        monitor = subprocess.Popen([*argv, "/bin/sh", "-c", "exec chroot /opt/daodan-probe nft monitor"],
                                   stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        listener = subprocess.Popen([*argv, "/bin/sh", "-c", f"exec nsenter --net={container.NETNS} nc -l -p 18099"],
                                    stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        listener_ready = False
        try:
            version = container.cli(
                engine, "version", "--format",
                '{{.Server.Os}} {{range .Server.Components}}{{if eq .Name "Kiri"}}{{.Version}}{{end}}{{end}}',
            ).stdout.decode()
            pinned = container.pin(lambda *args, timeout=300: container.cli(engine, *args, timeout=timeout), ALPINE, 600)
            line = container.checked(container.cli(
                engine, "run", "--rm", "--network", "none", pinned, "sh", "-c", "echo printed without a network; "
                "ip -o link | cut -d: -f2 | tr -d ' ' | tr '\\n' ' '"), "run").stdout.decode().strip()
            ours = shell(f"nsenter --net={container.NETNS} chroot /opt/daodan-probe nft list tables")
            during = shell(SHARED)
            # Confirm the listener is bound on 0.0.0.0/:: port 18099 (0x46B3) inside NETNS before run_commands starts.
            for _ in range(25):
                if ":46B3 " in shell(f"nsenter --net={container.NETNS} cat /proc/net/tcp /proc/net/tcp6").upper():
                    listener_ready = True
                    break
                time.sleep(0.2)
            scratch = Path(tempfile.mkdtemp(prefix="daodan-shared-network-smoke-"))
            self.addCleanup(shutil.rmtree, scratch, ignore_errors=True)
            (scratch / "project").mkdir()
            reach = ("import urllib.request; urllib.request.urlopen('https://pypi.org/simple/', timeout=20); "
                     "print('reached')")
            probe_gw = ("import socket\n"
                        "gw = '.'.join(socket.gethostbyname(socket.gethostname()).split('.')[:3] + ['1'])\n"
                        "try:\n"
                        " s = socket.create_connection((gw, 18099), timeout=3); s.sendall(b'hit\\n'); s.close(); print('open', gw)\n"
                        "except OSError:\n"
                        " print('blocked')")
            result = container.run_commands(scratch / "project", [
                {"tool": "python", "argv": ["python", "-c", probe_gw], "phase": "prepare"},
                {"tool": "python", "argv": ["python", "-c", reach], "phase": "prepare"},
                {"tool": "python", "argv": ["python", "-c", reach], "phase": "execute"}],
                image=container.PROXY_IMAGE, out_dir=scratch / "out", engine=engine, memory=256 * 2**20, pids=64,
                timeout=120, prepare_timeout=300)  # it stops the engine at its end
        finally:
            engine.stop()
            events = monitor.communicate(timeout=60)[0]
            heard = listener.communicate(timeout=60)[0]
        after = shell(SHARED)
        print(json.dumps({"before": before, "installed": installed, "during": during, "after": after, "events": events,
                          "heard": heard, "listener_ready": listener_ready,
                          "version": version, "pasta": pasta, "pinned": pinned, "line": line, "ours": ours,
                          "results": [(item["returncode"], item["stdout"].strip()) for item in result["results"]]},
                         indent=1))
        self.assertEqual(version.strip(), f"linux {container.KIRI_VERSION}")
        self.assertEqual(line, "printed without a network\nlo")
        self.assertIn("table ip kiri", ours)
        self.assertEqual((installed, during, after), (before, before, before))
        self.assertEqual(events.strip(), "")
        self.assertEqual(result["state"], "done", result)
        self.assertEqual([gap for gap in result.get("gaps") or () if gap["kind"] == "gateway_open"], [])
        self.assertTrue(listener_ready, heard)
        self.assertEqual(heard.strip(), "")
        gate, early, late = result["results"]
        self.assertEqual((gate["returncode"], gate["stdout"].strip()), (0, "blocked"))
        self.assertEqual((early["returncode"], early["stdout"].strip()), (0, "reached"))
        self.assertEqual((late["returncode"], late["stdout"].strip()), (0, "reached"))  # behind the same proxy
        self.assertEqual(user_settings(), before_settings)

    @unittest.skipUnless(os.name == "nt", "the engine ends with its distribution only on Windows")
    def test_the_store_opens_again_after_the_machine_went_off_while_it_was_written(self):
        """`stop` terminates the distribution with Kiri's daemon at work. From 0.4.0 its containers and volumes are in
        one redb file and its images in another: each new start still has the image, without the registry, and the
        volume with what the earlier starts wrote. The volumes made in the last moment are only counted."""
        label, told = "daodan.store-smoke", []
        for turn in range(4):
            with container.lease() as engine:
                def run(*args):
                    return container.checked(container.cli(engine, *args), args[0]).stdout.decode().split()
                if not turn:
                    run("pull", ALPINE)
                    kept = run("volume", "create", "--label", label)[0]
                held = run("volume", "ls", "--quiet", "--filter", f"label={label}")
                starts = run("run", "--rm", "--pull", "never", "--network", "none", "-v", f"{kept}:/kept", ALPINE,
                             "sh", "-c", "echo start >> /kept/starts; grep -c start /kept/starts")
                print("STORE", turn, "starts", starts, "told", len(told), "lost", len(set(told) - set(held)), flush=True)
                self.assertIn(kept, held)
                self.assertEqual(starts, [str(turn + 1)])
                if turn == 3:
                    run("volume", "rm", *held)
                    break
                writing = subprocess.Popen(
                    [*container.distro_argv(), "/bin/sh", "-c",
                     f"while {container.DOCKER} -H {container.SOCKET} volume create --label {label}; do :; done"],
                    stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, text=True)
                before = [writing.stdout.readline().strip() for _ in range(20)]
                self.assertTrue(all(before), before)
            told += before + writing.communicate(timeout=60)[0].split()

    @unittest.skipUnless(os.name == "nt", "Daodan brings its own engine only on Windows")
    def test_own_engine_installs_into_the_shared_directory(self):
        free = shutil.disk_usage(Path(container.engine_home().anchor)).free
        if free < container.ENGINE_DISK_MIN:
            self.skipTest(f"{free / 2**20:.0f} MB free on the shared directory's disk")
        before = user_settings()
        registered = before["wsl"][2]
        try:
            home = container.engine_home()
            container.kiri_files(home)
            remove, pasta = container.ensure_distro(home)
            argv = container.distro_argv()
            probes = {"docker": [*argv, "/usr/bin/docker", "--version"],
                      "kiri": [*argv, "/usr/bin/kiri"],
                      "pasta": [*argv, "/usr/bin/pasta", "--version"],
                      "cgroup": [*argv, "/bin/sh", "-c", "grep ' /sys/fs/cgroup ' /proc/mounts"]}
            answers = {name: subprocess.run(probe, capture_output=True, text=True, timeout=60)
                       for name, probe in probes.items()}
            for name, answer in answers.items():
                print(name, answer.returncode, answer.stdout.strip()[:200], answer.stderr.strip()[:200])
            self.assertIn("29.9.2", answers["docker"].stdout)
            self.assertIn("kiri raw run", answers["kiri"].stderr)
            # The version on record is the program's: passt's 2026_05_26.<commit> is Alpine's 2026.05.26-r<n>.
            self.assertIn("pasta " + pasta.split("-r")[0].replace(".", "_"), answers["pasta"].stdout)
            self.assertIn("cgroup2", answers["cgroup"].stdout)
        finally:
            if not registered:
                container.remove_distro()
        print(json.dumps({"home": str(home), "remove_after_use": remove, "pasta": pasta,
                          "files": sorted(str(path.relative_to(home)) for path in home.rglob("*") if path.is_file())}))
        self.assertEqual(user_settings(), before)

    @unittest.skipUnless(sys.platform == "linux" and getattr(os, "geteuid", lambda: -1)() == 0,
                         "Linux root Kiri namespace smoke runs on Linux as root")
    def test_own_engine_leaves_the_host_network_as_it_was(self):
        """Phase B1 generalized namespace proof on Linux as root: host nftables, links, routes, forwarding, mounts
        and cgroups stay unchanged before, during (aside from Daodan's cgroup) and after a full run; `nft monitor`
        sees zero host events; `table ip kiri` lives only in the daemon's network namespace; the mount namespace
        holds zero host mounts (`pivot_root`) and zero block devices; gateway isolation blocks a listener inside
        the engine's namespace while the proxy reaches PyPI in prepare and execute."""
        from daodan.core import kiri_linux

        free = container.free_memory()
        if free is not None and free < 4 * 2**30:
            self.skipTest(f"{free / 2**30:.1f} GB free, under 4 GB")
        unshare, nsenter = kiri_linux.check_tools()
        nft, ip_bin = kiri_linux.host_tool("nft"), kiri_linux.host_tool("ip")
        if not nft or not ip_bin:
            self.skipTest("nft and ip are needed on the host to audit host network state")

        def run_json(argv: list[str]):
            done = subprocess.run(argv, stdin=subprocess.DEVNULL, capture_output=True, timeout=60,
                                  env=kiri_linux.CLEAN_ENV)
            self.assertEqual(done.returncode, 0, done.stderr.decode("utf-8", "replace"))
            return json.loads(done.stdout or b"null")

        def host_state(*, ignore_own_cgroup: bool) -> dict:
            ruleset = [item for item in run_json([nft, "-j", "-s", "list", "ruleset"]).get("nftables", [])
                       if "metainfo" not in item]
            links = [{k: link.get(k) for k in ("ifname", "link_type", "address", "mtu", "flags")}
                     for link in run_json([ip_bin, "-j", "link", "show"])]
            routes = [{k: v for k, v in r.items() if k != "expires"}
                      for r in run_json([ip_bin, "-j", "route", "show", "table", "all"])]
            routes6 = [{k: v for k, v in r.items() if k != "expires"}
                       for r in run_json([ip_bin, "-j", "-6", "route", "show", "table", "all"])]
            mounts = sorted(
                " ".join([before.split()[4], *after.split()[:2]])
                for line in Path("/proc/self/mountinfo").read_text(encoding="utf-8", errors="replace").splitlines()
                for before, _, after in [line.partition(" - ")]
            )
            cgroups = sorted(
                str(p.relative_to(kiri_linux.CGROUPS)) for p in kiri_linux.cgroup_tree(kiri_linux.CGROUPS)
            )
            if ignore_own_cgroup:
                prefix = kiri_linux.CGROUP_NAME
                cgroups = [c for c in cgroups if c != prefix and not c.startswith(prefix + "/")]
            return {
                "nft": ruleset, "links": links, "routes": routes, "routes6": routes6,
                "forwarding": [Path("/proc/sys/net/ipv4/ip_forward").read_text().strip(),
                               Path("/proc/sys/net/ipv6/conf/all/forwarding").read_text().strip()],
                "mounts": mounts, "cgroups": cgroups,
            }

        before_settings = user_settings()
        home = container.engine_home()
        if home.is_dir():
            for existing in home.glob("root-*"):
                shutil.rmtree(existing, ignore_errors=True)
        before = host_state(ignore_own_cgroup=False)
        kiri_linux._mkdir_root_owned(home)
        root, pasta = kiri_linux.ensure_root(home, unshare)
        installed = host_state(ignore_own_cgroup=False)
        stdbuf = kiri_linux.host_tool("stdbuf")
        monitor_cmd = ([stdbuf, "-oL", nft, "monitor"] if stdbuf else [nft, "monitor"])
        monitor = subprocess.Popen(monitor_cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, text=True, env=kiri_linux.CLEAN_ENV)
        engine = container.find_engine()
        self.assertEqual(engine.name, f"daodan-kiri@{container.KIRI_VERSION}+pasta@{pasta}")
        record = json.loads((home / kiri_linux.DAEMON_RECORD).read_text(encoding="utf-8"))
        launcher_pid, child_pid = record["pid"], record["child"]
        listen_code = (
            "import socket; s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); "
            "s.bind(('0.0.0.0', 18099)); s.listen(); print('listening', flush=True); "
            "c, a = s.accept(); print('heard', a[0], c.recv(64), flush=True); c.close()"
        )
        listener = subprocess.Popen(
            [nsenter, "--target", str(child_pid), "--net", sys.executable, "-c", listen_code],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        )
        listener_ready = False
        try:
            assert listener.stdout is not None
            listener_ready = listener.stdout.readline().strip() == "listening"
            version = container.cli(
                engine, "version", "--format",
                '{{.Server.Os}} {{range .Server.Components}}{{if eq .Name "Kiri"}}{{.Version}}{{end}}{{end}}',
            ).stdout.decode()
            pinned = container.pin(lambda *args, timeout=300: container.cli(engine, *args, timeout=timeout), ALPINE, 600)
            listing = ("echo printed without a network; "
                       "for d in /sys/class/net/*; do [ -f \"$d/flags\" ] && echo \"${d##*/} $(cat $d/flags)\"; done; "
                       "echo ROUTES; tail -n +2 /proc/net/route; echo ROUTES6; cat /proc/net/ipv6_route")
            out_lines = container.checked(
                container.cli(engine, "run", "--rm", "--network", "none", pinned, "sh", "-c", listing), "run"
            ).stdout.decode().splitlines()
            four, six = out_lines.index("ROUTES"), out_lines.index("ROUTES6")
            flags = {name: int(val, 16) for name, val in (line.split() for line in out_lines[1:four])}
            up = sorted(name for name, val in flags.items() if val & 1)
            route_devs = [line.split()[0] for line in out_lines[four + 1:six] if line.split()]
            route_devs += [line.split()[-1] for line in out_lines[six + 1:] if line.split()]
            # Verify pivot_root left zero old-root mounts and /dev has zero block devices
            mnt_rows = [line.split() for line in Path(f"/proc/{launcher_pid}/mountinfo").read_text().splitlines()
                        if len(line.split()) > 4]
            top_roots = [row[3] for row in mnt_rows if row[4] == "/"]
            old_mounts = [row[4] for row in mnt_rows if row[4].startswith("/" + kiri_linux.OLD_ROOT)]
            blocks = subprocess.run(
                [nsenter, "--target", str(child_pid), "--mount", "--root", "/bin/sh", "-c", "find /dev -type b"],
                stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30, env=kiri_linux.CLEAN_ENV,
            )
            ours = subprocess.run(
                [nsenter, "--target", str(child_pid), "--net", nft, "list", "tables"],
                stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30, env=kiri_linux.CLEAN_ENV,
            ).stdout
            during = host_state(ignore_own_cgroup=True)
            scratch = Path(tempfile.mkdtemp(prefix="daodan-linux-namespace-smoke-"))
            self.addCleanup(shutil.rmtree, scratch, ignore_errors=True)
            (scratch / "project").mkdir()
            reach = ("import urllib.request; urllib.request.urlopen('https://pypi.org/simple/', timeout=20); "
                     "print('reached')")
            probe_gw = ("import socket\n"
                        "gw = '.'.join(socket.gethostbyname(socket.gethostname()).split('.')[:3] + ['1'])\n"
                        "try:\n"
                        " s = socket.create_connection((gw, 18099), timeout=3); s.sendall(b'hit\\n'); s.close(); print('open', gw)\n"
                        "except OSError:\n"
                        " print('blocked')")
            result = container.run_commands(scratch / "project", [
                {"tool": "python", "argv": ["python", "-c", probe_gw], "phase": "prepare"},
                {"tool": "python", "argv": ["python", "-c", reach], "phase": "prepare"},
                {"tool": "python", "argv": ["python", "-c", reach], "phase": "execute"}],
                image=container.PROXY_IMAGE, out_dir=scratch / "out", engine=engine, memory=256 * 2**20, pids=64,
                timeout=120, prepare_timeout=300)  # stops engine at end
        finally:
            engine.stop()
            listener.kill()
            heard = listener.communicate(timeout=15)[0]
            monitor_alive = monitor.poll() is None
            monitor.terminate()
            events, monitor_err = monitor.communicate(timeout=15)
        after = host_state(ignore_own_cgroup=False)
        self.assertEqual(version.strip(), f"linux {container.KIRI_VERSION}")
        self.assertEqual(out_lines[0], "printed without a network")
        self.assertEqual(up, ["lo"])
        self.assertTrue(all(dev == "lo" for dev in route_devs), route_devs)
        self.assertEqual(old_mounts, [])
        self.assertTrue(len(top_roots) == 1 and top_roots[0] != "/" and str(root).endswith(top_roots[0]), top_roots)
        self.assertEqual((blocks.returncode, blocks.stdout.split()), (0, []))
        self.assertIn("table ip kiri", ours)
        self.assertEqual((installed, during, after), (before, before, before))
        self.assertTrue(monitor_alive, monitor_err)
        self.assertEqual(events.strip(), "", monitor_err)
        self.assertEqual(result["state"], "done", result)
        self.assertEqual([gap for gap in result.get("gaps") or () if gap["kind"] == "gateway_open"], [])
        self.assertTrue(listener_ready)
        self.assertEqual(heard.strip(), "")
        gate, early, late = result["results"]
        self.assertEqual((gate["returncode"], gate["stdout"].strip()), (0, "blocked"))
        self.assertEqual((early["returncode"], early["stdout"].strip()), (0, "reached"))
        self.assertEqual((late["returncode"], late["stdout"].strip()), (0, "reached"))
        self.assertEqual(user_settings(), before_settings)

    @unittest.skipUnless(sys.platform == "linux" and getattr(os, "geteuid", lambda: -1)() == 0,
                         "Linux root Kiri install smoke runs on Linux as root")
    def test_own_engine_installs_into_the_shared_directory_on_linux(self):
        from daodan.core import kiri_linux

        before = user_settings()
        unshare, _nsenter = kiri_linux.check_tools()
        home = container.engine_home()
        kiri_linux.check_ownership(home)
        kiri_linux._mkdir_root_owned(home)
        container.kiri_files(home)
        root, pasta = kiri_linux.ensure_root(home, unshare)
        in_root = [unshare, "--mount", "--fork", f"--root={root}"]
        docker_out = subprocess.run([*in_root, "/usr/bin/docker", "--version"],
                                    capture_output=True, text=True, timeout=60, env=kiri_linux.CLEAN_ENV)
        kiri_out = subprocess.run([*in_root, "/usr/bin/kiri"],
                                  capture_output=True, text=True, timeout=60, env=kiri_linux.CLEAN_ENV)
        self.assertIn("29.9.2", docker_out.stdout)
        self.assertIn("kiri raw run", kiri_out.stderr)
        self.assertTrue((root / "usr" / "bin" / "pasta").is_file())
        self.assertTrue(bool(pasta))
        kiri_linux.check_ownership(home, root)
        self.assertEqual(user_settings(), before)


BUILDKIT_FAKE_CLI = r'''
import io, json, shutil, sys, tarfile
from pathlib import Path

state = Path(sys.argv[1])
args = sys.argv[2:]
with (state / "calls.jsonl").open("a", encoding="utf-8") as log:
    log.write(json.dumps(args) + "\n")
verb = args[0] if args else ""
if verb in ("version", "info"):  # as Kiri 0.4.0, Daodan's engine: API 1.48 and its own server component
    kiri = any("Server.Components" in arg for arg in args)
    print("1.48" if "{{.Server.APIVersion}}" in args else "Kiri=0.4.0" if kiri else "linux")
elif verb == "image":
    action = args[1]
    if action == "inspect":
        if "--format" in args:
            fmt = args[args.index("--format") + 1]
            if "ExposedPorts" in fmt:
                print(json.dumps({"8000/tcp": {}}) if (state / "exposed").is_file() else "null")
                sys.exit(0)
        sys.exit(0)
    elif action == "rm":
        (state / "removed.jsonl").open("a", encoding="utf-8").write(json.dumps(args[-1]) + "\n")
elif verb == "network":
    sys.exit(0)
elif verb == "create":
    name = args[args.index("--name") + 1]
    (state / "containers" / name).mkdir(parents=True, exist_ok=True)
    (state / "containers" / name / "args.json").write_text(json.dumps(args))
    print(name)
elif verb == "cp":
    target = args[-1]
    name = target.split(":", 1)[0]
    (state / "containers" / name / "copy.tar").write_bytes(sys.stdin.buffer.read())
elif verb == "inspect":
    fmt = args[args.index("--format") + 1]
    name = args[-1]
    if "State.Status" in fmt:
        print("running")
    elif "IPAddress" in fmt:
        print("172.20.0.2" if "proxy" in name else "172.20.0.3")
elif verb == "logs":
    name = args[-1]
    if "bkd" in name:
        print("running server on [::]:1234")
    else:
        print("ready")
        if (state / "refused.log").is_file():
            sys.stdout.write((state / "refused.log").read_text())
elif verb == "start":
    name = args[-1]
    if "-a" in args and "dotenv" in name:
        import tarfile, tempfile, subprocess
        box_args = json.loads((state / "containers" / name / "args.json").read_text())
        script_at = box_args.index("-c") + 1
        with tempfile.TemporaryDirectory() as tmp:
            with tarfile.open(state / "containers" / name / "copy.tar") as bundle:
                bundle.extractall(tmp, filter="data")
            ran = subprocess.run([sys.executable, "-c", *box_args[script_at:]], cwd=Path(tmp) / "work",
                                 capture_output=True)
            sys.stdout.buffer.write(ran.stdout)
            sys.stderr.buffer.write(ran.stderr)
            sys.exit(ran.returncode)
    if "-a" in args and "bctl" in name:
        if (state / "fail.stderr").is_file():
            sys.stderr.write((state / "fail.stderr").read_text())
            sys.exit(1)
        sys.stdout.buffer.write(b"fake-docker-tar")
elif verb == "load":
    data = sys.stdin.buffer.read()
    if not data:
        sys.stderr.write("unrecognized image format\n")
        sys.exit(1)
    print("Loaded image: ok")
elif verb in ("rm", "kill", "pull"):
    sys.exit(0)
'''


@pytest.mark.usefixtures("secretlint_token")
class BuildImageTest(unittest.TestCase):
    def setUp(self):
        self.scratch = Path(tempfile.mkdtemp(prefix="daodan-buildkit-test-"))
        self.addCleanup(shutil.rmtree, self.scratch, ignore_errors=True)
        self.state = self.scratch / "state"
        (self.state / "containers").mkdir(parents=True)
        self.fake = self.scratch / "fake_docker.py"
        self.fake.write_text(BUILDKIT_FAKE_CLI, encoding="utf-8")
        self.engine = container.Engine("fake", (sys.executable, str(self.fake), str(self.state)))
        self.registry = self.scratch / "registry"
        self.project = self.scratch / "project"
        self.project.mkdir()
        (self.project / "Dockerfile").write_text("FROM alpine:3.21\nEXPOSE 8000\n", encoding="utf-8")
        self.out = self.scratch / "out"
        for patcher in (
            mock.patch.object(container, "volume_registry", return_value=self.registry),
            mock.patch.object(container, "free_memory", return_value=64 * 2**30),
            mock.patch.dict(os.environ, {"DAODAN_SHARED_DIR": str(self.scratch / "shared")}),
            mock.patch.object(egress, "project_file_of", return_value=self.scratch / "project.daodan"),
            mock.patch.object(egress, "resolve", side_effect=lambda rows, *_: [{**r, "address": None, "network": False} for r in rows]),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)
        egress.PENDING.clear()

    def _calls(self):
        return [json.loads(line) for line in (self.state / "calls.jsonl").read_text().splitlines()]

    def test_build_image_uses_rootless_flags_internal_network_and_loads_exposed_ports(self):
        (self.state / "exposed").write_text("1")
        res = container.build_image(
            self.project,
            {"dockerfile": "Dockerfile", "context": ".", "target": "runtime", "args": {"MODE": "prod"}},
            out_dir=self.out, engine=self.engine, keep_engine=True,
        )
        self.assertEqual(res["state"], "built", res)
        self.assertEqual(res["exposed_ports"], [8000])
        self.assertTrue(container.is_app_image(res["image"]))
        calls = self._calls()
        bkd = next(c for c in calls if c[:2] == ["create", "--name"] and "daodan-bkd-" in c[2])
        bctl = next(c for c in calls if c[:2] == ["create", "--name"] and "daodan-bctl-" in c[2])
        net = next(c for c in calls if c[:2] == ["network", "create"])
        self.assertIn("--internal", net)
        # buildkitd: owner-approved rootless profile, never --privileged, no no-new-privileges
        self.assertNotIn("--privileged", bkd)
        self.assertNotIn("no-new-privileges", bkd)
        self.assertIn("SETUID", bkd)
        self.assertIn("SETGID", bkd)
        self.assertIn("1000:1000", bkd)
        self.assertIn("seccomp=unconfined", bkd)
        self.assertIn("--oci-worker-no-process-sandbox", bkd)
        # buildctl: full UNPRIVILEGED + buildkitd at its address + target + build-arg
        for flag in container.UNPRIVILEGED:
            self.assertIn(flag, bctl)
        self.assertIn("tcp://172.20.0.3:1234", bctl)  # by address: the run's resolver answers no name of the run
        # No proxy variable, in the builder or as a build argument a `RUN` step would inherit: both are led to the
        # run's proxy by the resolver they mount, and so is every step of the build.
        for call in (bkd, bctl):
            self.assertEqual([word for word in call if "proxy" in word.partition("=")[0].lower()], [], call[2])
            [mount] = [call[index + 1] for index, word in enumerate(call) if word == "--mount"]
            self.assertRegex(mount, r"^type=volume,src=daodan-dns-[0-9a-f]{12},dst=/etc/resolv\.conf,"
                                    r"volume-subpath=resolv\.conf,readonly$")
        self.assertIn("target=runtime", bctl)
        self.assertIn("build-arg:MODE=prod", bctl)
        # remove_image cleans up image and registry receipt
        container.remove_image(self.engine, res["image"], res["registry_entry"])
        self.assertFalse(Path(res["registry_entry"]).exists())

    def test_build_image_extracts_dockerfile_line_and_reports_refused_registry_hosts(self):
        (self.state / "fail.stderr").write_text(
            "#8 [deps 3/4] COPY package.json package-lock.json ./\n"
            '#8 ERROR: failed to calculate checksum: "/package-lock.json": not found\n'
            "------\nDockerfile:4\n--------------------\n"
            "   3 |     WORKDIR /app\n"
            "   4 | >>> COPY package.json package-lock.json ./\n"
            "--------------------\n"
            'error: failed to solve: "/package-lock.json": not found\n'
        )
        res = container.build_image(self.project, {"dockerfile": "Dockerfile", "context": "."},
                                    out_dir=self.out, engine=self.engine, keep_engine=True)
        self.assertEqual(res["state"], "failed")
        self.assertEqual(res["line"], 4)
        self.assertIn("/package-lock.json", res["cause"])
        # When BuildKit omits the source-map block (e.g. COPY checksum error), fall back to BuildKit's parsed `stages`
        (self.state / "fail.stderr").write_text(
            "#8 [deps 3/4] COPY package.json package-lock.json ./\n"
            '#8 ERROR: failed to calculate checksum: "/package-lock.json": not found\n'
            'error: failed to solve: "/package-lock.json": not found\n'
        )
        stages = [{"name": "deps", "commands": [{"line": 3, "original": "WORKDIR /app"},
                                                {"line": 4, "original": "COPY package.json package-lock.json ./"}]}]
        res_ast = container.build_image(self.project, {"dockerfile": "Dockerfile", "context": ".", "stages": stages},
                                        out_dir=self.out, engine=self.engine, keep_engine=True)
        self.assertEqual(res_ast["state"], "failed")
        self.assertEqual(res_ast["line"], 4)
        # Registry host refusal surfaces `approval_required`
        (self.state / "refused.log").write_text('@@daodan-refused {"host": "registry-1.docker.io", "port": "443"}\n')
        res2 = container.build_image(self.project, {"dockerfile": "Dockerfile", "context": "."},
                                     out_dir=self.out, engine=self.engine, keep_engine=True)
        self.assertTrue(any(g["kind"] == "approval_required" for g in res2["gaps"]))
        self.assertEqual([h["host"] for h in res2["asked"]], ["registry-1.docker.io"])

    def test_build_logs_keep_bounded_progress_and_the_failure_tail(self):
        (self.state / "fail.stderr").write_text(
            "#1 starting\n" + "#1 work in progress\n" * 8000 + "Dockerfile:4\n----\nerror: build failed\n",
            encoding="utf-8")
        with mock.patch.object(container, "BUILD_LOG_CAP", 4096):
            result = container.build_image(self.project, {"dockerfile": "Dockerfile", "context": "."},
                                           out_dir=self.out, engine=self.engine, keep_engine=True)
        self.assertEqual((result["state"], result["line"]), ("failed", 4))
        log = Path(result["log"]).read_bytes()
        self.assertIn(container.LOG_CUT, log)
        self.assertLess(len(log), 4096 + container.BUILD_LOG_TAIL + 1024)
        self.assertIn(b"error: build failed", log)

    def test_a_build_without_private_values_masks_a_token_in_its_log_cause_and_record(self):
        """A build that fails on a credential it read from elsewhere than a `.env` file (a Dockerfile `ARG`, an
        `.npmrc`) says it in its error: the log, the cause and the record are checked whatever the project holds."""
        from secret_formats import BY_NAME

        token = BY_NAME["github-classic-pat"].value("build-log")
        (self.state / "fail.stderr").write_text(
            "#8 [deps 3/4] RUN npm ci\n"
            f"#8 ERROR: 401 Unauthorized: token {token} was refused\n"
            f"error: failed to solve: token {token} was refused\n", encoding="utf-8")
        result = container.build_image(self.project, {"dockerfile": "Dockerfile", "context": "."},
                                       out_dir=self.out, engine=self.engine, keep_engine=True)
        self.assertEqual(result["state"], "failed")
        kept = json.dumps(result).encode() + b"".join(p.read_bytes() for p in self.out.rglob("*") if p.is_file())
        self.assertNotIn(token.encode(), kept)
        self.assertIn("was refused", result["cause"])
        self.assertIn(b"401 Unauthorized: token ", Path(result["log"]).read_bytes())

    def test_build_image_replaces_tracked_env_files_with_placeholders_in_build_context(self):
        git = shutil.which("git")
        if not git:
            self.skipTest("git is needed to track .env files")
        subprocess.run([git, "init", "-q", str(self.project)], check=True)
        (self.project / ".env").write_text("API_SECRET=supersecretvalue\nPORT=8080\n", encoding="utf-8")
        (self.project / ".env.example").write_text("PUBLIC_HOST=localhost\n", encoding="utf-8")
        subprocess.run([git, "-C", str(self.project), "add", "Dockerfile", ".env", ".env.example"], check=True)
        res = container.build_image(
            self.project,
            {"dockerfile": "Dockerfile", "context": ".", "args": {"TOKEN": "${API_SECRET}"},
             "dotenv": {"API_SECRET": ".env"}},
            out_dir=self.out, engine=self.engine, keep_engine=True,
        )
        self.assertEqual(res["state"], "built", res)
        calls = self._calls()
        bctl = next(c for c in calls if c[:2] == ["create", "--name"] and "daodan-bctl-" in c[2])
        self.assertIn("build-arg:TOKEN=supersecretvalue", bctl)
        with tarfile.open(self.state / "containers" / bctl[2] / "copy.tar") as bundle:
            env_text = bundle.extractfile("work/.env").read().decode("utf-8")
            example_text = bundle.extractfile("work/.env.example").read().decode("utf-8")
        self.assertEqual(env_text, f"API_SECRET=./daodan-dotenv-{b'.env'.hex()}-{b'API_SECRET'.hex()}\nPORT=8080\n")
        self.assertNotIn("supersecretvalue", env_text)
        self.assertEqual(example_text, "PUBLIC_HOST=localhost\n")
        container.remove_image(self.engine, res["image"], res["registry_entry"])

    def test_local_image_service_skips_pull_and_uses_explicit_ports_and_wait_seconds(self):
        calls = []

        def fake_run(*args, **kwargs):
            calls.append(args)
            if args[:2] == ("inspect", "--format"):
                return subprocess.CompletedProcess(args, 0, b"running \n", b"")
            return subprocess.CompletedProcess(args, 0, b"", b"")

        rows = container.start_services(
            fake_run,
            [{"name": "daodan-app-0", "image": "daodan-app-0123456789ab", "pinned": "daodan-app-0123456789ab",
              "local_image": True, "host": "localhost", "env": {"PORT": "8000"}, "args": [], "command": [],
              "wait": "ports", "ports": ["8000"], "wait_seconds": 90}],
            "container:pod", {"memory": 2**30, "pids": 128}, "abc",
        )
        self.assertEqual((rows[0]["outcome"], rows[0]["ports"]), ("ready", ["8000"]))
        # Reached probe checked explicit port 8000 without needing `image inspect`
        reach = next(c for c in calls if c[:2] == ("run", "--rm"))
        self.assertEqual(reach[-1], "8000")
        self.assertFalse(any(c[:2] == ("image", "inspect") for c in calls))
        # Ready by its health check alone: no port Kiri checked, none on its row
        rows = container.start_services(
            fake_run, [{"name": "db", "image": "db", "pinned": "db", "host": "localhost", "env": {}, "args": [],
                        "command": []}], "container:pod", {"memory": 2**30, "pids": 128}, "abd")
        self.assertEqual(rows[0]["outcome"], "ready")
        self.assertNotIn("ports", rows[0])


if __name__ == "__main__":
    unittest.main()
