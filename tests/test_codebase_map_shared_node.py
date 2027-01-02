"""Three normal Node consumers under a fake engine. No command in an analyzed project is executed."""
from pathlib import Path
import subprocess
import sys
import tarfile

import pytest

from daodan.core import container
from daodan.core import egress
from daodan.core.dynamic import javascript
from daodan.core.indexers import typescript
from daodan.core import node_preparation
from daodan.core import container_runner
from daodan.core import preparation
from daodan.core import snapshot


@pytest.fixture(autouse=True)
def approve_requested_node_hosts_for_fake_engine(tmp_path):
    project = str((tmp_path / "project").resolve())
    asked, _ = egress.preflight(project, preparation.toolchains([], required=["node"])["hosts"])
    for row in asked:
        egress.respond(row["host"], project, "once")


@pytest.fixture
def engine(tmp_path, monkeypatch):
    states, phases, written, arrived = {}, [], set(), {}
    fake = container.Engine("fake", ("fake",))
    monkeypatch.setattr(container, "find_engine", lambda: fake)
    monkeypatch.setattr(container, "free_memory", lambda: 16 * 2**30)
    monkeypatch.setattr(container, "volume_registry", lambda: tmp_path / "registry")
    def start_proxy(engine_, _box, network, *rest):
        """As the proxy's start ends (`container.name_resolver`): a volume of the run in course is the resolver of its
        network. The run removes it at its end: the seed keeps its own two volumes, not this one."""
        volume = f"daodan-dns-{network[-12:]}"
        container.hold("names", volume)
        container.cli(engine_, "volume", "create", volume)
        monkeypatch.setitem(container.RESOLVERS, network, volume)
    monkeypatch.setattr(container, "start_proxy", start_proxy)
    def cli(_engine, *args, **options):
        if args[:2] == ("volume", "create"):
            states[args[2]] = set()
        elif args[:2] == ("volume", "rm"):
            states.pop(args[2], None)
        elif args[:2] == ("volume", "inspect") and args[2] not in states:
            return subprocess.CompletedProcess(args, 1, b"", b"not found")
        elif args[0] == "version":  # Kiri 0.3.0, Daodan's engine: its networks keep the host off them
            kiri = any("Server.Components" in arg for arg in args)
            return subprocess.CompletedProcess(args, 0, b"Kiri=0.3.0\n" if kiri else b"1.47\n", b"")
        return subprocess.CompletedProcess(args, 0, b"", b"")
    monkeypatch.setattr(container, "cli", cli)
    def phase(_engine, name, *, out_dir, volumes, copy, command, network, **opts):
        row = {"phase": name, "outcome": "exited", "exit_code": 0, "outputs": [],
               "log": str(out_dir / f"{name}.log")}
        Path(row["log"]).write_text("", encoding="utf-8")
        phases.append((name, list(volumes), command))
        if name == "tools":  # root, on the state volume alone: Node's recipe, never the project (`T3.A.6b`)
            assert copy is None and len(volumes) == 1 and volumes[0].endswith(":/daodan/state")
            assert opts["flags"][:2] == ("--cap-drop", "ALL") and "--user" not in opts["flags"]
            assert any("node.tar.gz" in line for line in command[-1].splitlines())
            return row
        work = states[volumes[0].split(":")[0]]
        # As Docker does: what is copied in before the start reaches a volume only while that volume is empty.
        state = volumes[1].split(":")[0]
        if copy is not None and state not in written:
            with tarfile.open(copy) as bundle:
                arrived[state] = {path for path in bundle.getnames() if path.startswith("daodan/state/")}
        written.update(volume.split(":")[0] for volume in volumes[:2])
        if name == "own":  # the copy, given to 65532 by Daodan's chown alone
            assert network == "none" and command[:2] == ["chown", "-R"] and command[3] == "/work"
            if copy is not None:  # the seed's: the checkout and Node's tools, no consumer's helper
                with tarfile.open(copy) as bundle:
                    assert "work/package-lock.json" in bundle.getnames()
                    assert all("recorder" not in path and "scip-typescript" not in path for path in bundle.getnames())
        elif name == "node-restore":
            assert network.startswith("daodan-net-") and copy is None
            assert opts["flags"] == container.RESTORE  # as 65532, with no capability
            assert "node.tar.gz" not in command[-1]  # Node installed before, as root
            work.add("node_modules/restored")
        elif name == "node-generate":  # the lifecycle scripts, behind the restore's proxy, as 65532 (`T3.A.6d`, `T1.F.3`)
            assert network.startswith("daodan-net-") and copy is None and opts["flags"] == container.RESTORE
            _, mount = container.resolver(network)  # told of no proxy: its names are asked to its network's
            assert "volume-subpath=resolv.conf" in mount and mount.endswith(",readonly")
            assert not any("_proxy" in key.lower() for key in opts["env"])
            assert work == {"node_modules/restored"} and "npm rebuild" in command[-1]
        elif name == "clone-node":
            assert network == "none" and all(v.endswith(":ro") for v in volumes[2:])
            with tarfile.open(copy) as bundle:
                assert not any(path.startswith("work/") for path in bundle.getnames())
            work.update(states[volumes[2].split(":")[0]])
        elif name == "prepare":
            assert work == {"node_modules/restored"}  # no earlier consumer's writes
            assert "npm ci " not in " ".join(command)
            assert "daodan/state/in/node.tar.gz" in arrived.get(state, ())  # its own tools install from it
            work.add("consumer-write")
        elif name == "execute":
            assert network.startswith("daodan-net-") and work == {"node_modules/restored", "consumer-write"}
            if "/daodan/out/results" in opts.get("outputs", ()):
                for number in ("0", "1"):
                    path = out_dir / "results" / number
                    path.mkdir(parents=True)
                    (path / "code").write_text("0")
        return row
    monkeypatch.setattr(container, "phase", phase)
    archive = tmp_path / "node.archive"
    archive.write_bytes(b"pinned fixture without executable code")
    monkeypatch.setattr(preparation, "fetched", lambda *args: archive)
    return fake, states, phases


def test_tsc_index_and_observer_share_one_restore_and_isolate_every_consumer(tmp_path, monkeypatch, engine):
    fake, volumes, phases = engine
    project = tmp_path / "project"
    project.mkdir()
    (project / "package.json").write_text('{"name":"app","scripts":{"test":"vitest"}}', encoding="utf-8")
    lock = project / "package-lock.json"
    lock.write_text('{"lockfileVersion":3}', encoding="utf-8")
    manifest = tmp_path / "snapshot" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    tsc = [{"tool": "tsc", "argv": ["tsc", "--showConfig"], "cwd": ".", "phase": "execute"}]
    plan = {"roots": ["."], "runs": [{"runner": "vitest", "root": ".", "declared_in": "package.json#scripts.test"}]}
    with node_preparation.analysis():
        container_runner.runner(manifest, fake)(tsc)
        # The indexer runs in a subprocess. Only its private session handle crosses the process boundary.
        with monkeypatch.context() as child:
            child.setenv(node_preparation.CHILD_ENV, node_preparation.child_environment()[node_preparation.CHILD_ENV])
            child.setattr(node_preparation, "SESSION", type(node_preparation.SESSION)("child", default=None))
            typescript.index(project, tmp_path / "index", roots={"."}, engine=fake)
        javascript.observe(project, plan, tmp_path / "observe", fake)
        assert [name for name, _, _ in phases].count("node-restore") == 1
        assert [name for name, _, _ in phases].count("node-generate") == 1
        assert len({mounts[0] for name, mounts, _ in phases if name == "clone-node"}) == 3
        assert len(volumes) == 2
        lock.write_text('{"lockfileVersion":3,"packages":{"":{}}}', encoding="utf-8")
        container_runner.runner(manifest, fake)(tsc)
        assert [name for name, _, _ in phases].count("node-restore") == 2
        assert len(volumes) == 4
        container_runner.runner(manifest, fake)(tsc, toolchains=[{"tool": "node", "version": "20.19.0"}])
        assert [name for name, _, _ in phases].count("node-restore") == 3
    assert volumes == {}


def test_partial_restore_is_reported_once_per_attempt_and_retried(tmp_path, monkeypatch, engine):
    fake, volumes, phases = engine
    project = tmp_path / "project"
    project.mkdir()
    (project / "package.json").write_text('{"name":"app"}')
    (project / "package-lock.json").write_text('{"lockfileVersion":3,"packages":{"":{"name":"app"}}}')
    manifest = tmp_path / "snapshot" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    tsc = [{"tool": "tsc", "argv": ["tsc", "--showConfig"], "cwd": ".", "phase": "execute"}]
    original = container.phase
    def partial(_engine, name, **kwargs):
        row = original(_engine, name, **kwargs)
        if name == "node-restore" and [p[0] for p in phases].count(name) == 1:
            Path(row["log"]).write_text("DAODAN-RESTORE-FAILED npm .\nERR source offline\nDAODAN-RESTORE-END\n")
        return row
    monkeypatch.setattr(container, "phase", partial)
    with node_preparation.analysis():
        run = container_runner.runner(manifest, fake)
        first, = run(tsc)
        second, = run(tsc)
        third, = run(tsc)
        assert any(g["kind"] == "restore_failed" for g in first["gaps"])
        assert not second.get("gaps") and not third.get("gaps")
        assert [name for name, _, _ in phases].count("node-restore") == 2
    assert not volumes


def test_kiri_remains_alive_until_the_parent_ends_the_analysis(monkeypatch):
    stopped = []
    owned = container.Engine("kiri-test", ("wsl", "engine"), lambda: stopped.append(True))
    monkeypatch.setattr(container, "distro_argv", lambda: ("wsl",))
    with node_preparation.analysis():
        borrowed = node_preparation.windows_engine(lambda: owned)
        borrowed.stop()
        assert not stopped
        with monkeypatch.context() as child:
            child.setenv(node_preparation.CHILD_ENV, node_preparation.child_environment()[node_preparation.CHILD_ENV])
            child.setattr(node_preparation, "SESSION", type(node_preparation.SESSION)("child", default=None))
            child.setattr(node_preparation, "OWNED_ENGINE", type(node_preparation.OWNED_ENGINE)("child_engine", default=None))
            remote = node_preparation.windows_engine(lambda: pytest.fail("trying to reacquire the parent's daemon"))
            assert remote.name == owned.name
            assert remote.argv == ("wsl", "/usr/bin/docker", "-H", container.SOCKET)
            remote.stop()
        assert not stopped
    assert stopped == [True]


def test_failed_node_seed_is_removed_before_the_consumer_can_start(tmp_path, monkeypatch, engine):
    fake, volumes, phases = engine
    project = tmp_path / "project"
    project.mkdir()
    (project / "package.json").write_text('{"name":"app"}')
    (project / "package-lock.json").write_text('{"lockfileVersion":3,"packages":{"":{"name":"app"}}}')
    manifest = tmp_path / "snapshot" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    original = container.phase
    def fail(_engine, name, **kwargs):
        row = original(_engine, name, **kwargs)
        assert name in ("own", "tools", "node-restore")
        return {**row, "exit_code": 1 if name == "node-restore" else 0}
    monkeypatch.setattr(container, "phase", fail)
    with node_preparation.analysis(), pytest.raises(container.Gap, match="Node dependency preparation failed"):
        container_runner.runner(manifest, fake)([{"tool": "tsc", "argv": ["tsc", "--showConfig"], "cwd": "."}])
    assert not volumes
    assert [p[0] for p in phases] == ["own", "tools", "node-restore"]


def _refusing(monkeypatch, lines):
    """The proxies started, each with the project it serves; the first, the seed's, says `lines` in its log."""
    started, cli, start = [], container.cli, container.start_proxy
    monkeypatch.setattr(container, "start_proxy", lambda *args: started.append(args) or start(*args))
    monkeypatch.setattr(container, "cli", lambda engine, *args, **options: subprocess.CompletedProcess(
        args, 0, "".join(f"{egress.MARK}{line}\n" for line in lines).encode(), b"")
        if args[:1] == ("logs",) and started and args[1] == started[0][1] else cli(engine, *args, **options))
    return started


def _node_project(tmp_path):
    project = tmp_path / "project"
    project.mkdir()
    (project / "package.json").write_text('{"name":"app"}')
    (project / "package-lock.json").write_text('{"lockfileVersion":3,"packages":{"":{"name":"app"}}}')
    manifest = tmp_path / "snapshot" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    return project, manifest


def test_the_seed_s_proxy_serves_its_project_and_its_refusals_are_requests_and_host_denied_gaps(tmp_path, monkeypatch,
                                                                                               engine):
    fake, volumes, phases = engine
    project, manifest = _node_project(tmp_path)
    key = str(project.resolve())
    monkeypatch.setattr(egress, "project_file_of", lambda project: tmp_path / "project.daodan")  # the project's lists
    egress.respond("blocked.example.com", key, "block")
    started = _refusing(monkeypatch, ['{"host": "10.0.0.7", "port": "443"}',
                                      '{"host": "blocked.example.com", "port": "443"}'])
    with node_preparation.analysis():
        first, = container_runner.runner(manifest, fake)([{"tool": "tsc", "argv": ["tsc", "--showConfig"], "cwd": "."}])
    assert [phase for phase, _, _ in phases][:3] == ["own", "tools", "node-restore"] and started
    assert all(args[4] == key for args in started)  # the seed's proxy and the consumer's serve the project (`project`)
    assert [(g["host"], g["port"]) for g in first["gaps"] if g["kind"] == "host_denied"] == [
        ("blocked.example.com", "443")]
    assert not any(g["kind"] == "approval_required" for g in first["gaps"])  # the restore succeeded: its result stands
    assert [row["host"] for row in egress.pending(key)] == ["10.0.0.7"]


def test_a_seed_that_failed_asking_for_a_host_says_approval_required(tmp_path, monkeypatch, engine):
    fake, volumes, phases = engine
    project, manifest = _node_project(tmp_path)
    _refusing(monkeypatch, ['{"host": "10.0.0.7", "port": "443"}'])
    original = container.phase
    monkeypatch.setattr(container, "phase", lambda _engine, name, **kwargs: {**original(_engine, name, **kwargs),
                                                                             "exit_code": int(name == "node-restore")})
    with node_preparation.analysis(), pytest.raises(container.Gap) as raised:
        container_runner.runner(manifest, fake)([{"tool": "tsc", "argv": ["tsc", "--showConfig"], "cwd": "."}])
    [gap] = [g for g in raised.value.gaps if g["kind"] == "approval_required"]
    assert gap["hosts"] == ["10.0.0.7"] and gap["detail"].startswith("the step failed and asked for hosts")
    assert raised.value.remedy == "see node-restore.log"  # a gap of its own, not words in the remedy
    assert [row["host"] for row in egress.pending(str(project.resolve()))] == ["10.0.0.7"]
    assert not volumes


TSC = [{"tool": "tsc", "argv": ["tsc", "--showConfig"], "cwd": "."}]


def _restores(phases) -> int:
    return [name for name, _, _ in phases].count("node-restore")


def _first_restore(monkeypatch, phases, log: str = "", **row) -> None:
    """The first restore ends as `row` says and prints `log`; every other phase as the fixture plays it."""
    original = container.phase

    def phase(_engine, name, **kwargs):
        done = original(_engine, name, **kwargs)
        if name == "node-restore" and _restores(phases) == 1:
            Path(done["log"]).write_text(log, encoding="utf-8")
            done.update(row)
        return done
    monkeypatch.setattr(container, "phase", phase)


def test_a_restore_cut_within_an_analyzer_s_time_leaves_what_it_installed_to_that_analyzer_alone(tmp_path, monkeypatch,
                                                                                               engine):
    """What npm installed before the cut serves this analyzer, whose gap says the cut (`container.phase`); the next
    consumer restores again. Outside an analyzer, in the pre-map or an observation, a cut restore stops the step."""
    fake, _volumes, phases = engine
    _project, manifest = _node_project(tmp_path)
    _first_restore(monkeypatch, phases, outcome="timeout", exit_code=None, cause="node-restore: cut off")
    with node_preparation.analysis():
        token = container.STAGE_TIME.set(container.StageTime(600))
        try:
            container_runner.runner(manifest, fake)(TSC)
            assert [name for name, _, _ in phases][-1] == "execute"
            assert "node-generate" not in [name for name, _, _ in phases]  # no script runs over half an install
            container_runner.runner(manifest, fake)(TSC)
        finally:
            container.STAGE_TIME.reset(token)
        assert _restores(phases) == 2
    phases.clear()
    with node_preparation.analysis(), pytest.raises(container.Gap, match="node-restore: cut off"):
        container_runner.runner(manifest, fake)(TSC)


def test_a_seed_whose_phase_had_no_time_to_start_is_a_gap_that_names_no_log(tmp_path, monkeypatch, engine):
    """The analyzer's time ended before the copy got its owner: that phase never ran, so it has no log to name."""
    fake, volumes, _phases = engine
    _project, manifest = _node_project(tmp_path)
    original, spent = container.phase, "own: not started, the 600 s of the analyzer are spent"
    monkeypatch.setattr(container, "phase", lambda engine, name, **options: {
        "phase": name, "outcome": "failed", "exit_code": None, "cause": spent} if name == "own" else original(
            engine, name, **options))
    with node_preparation.analysis(), pytest.raises(container.Gap) as raised:
        container_runner.runner(manifest, fake)(TSC)
    assert (raised.value.cause, raised.value.remedy) == (spent, "analyze again") and not volumes


@pytest.mark.parametrize("log", [container.WITHHELD, "added 3 packages\n" + container.WITHHELD,
                                 "added 3 packages\n" + container.LOG_CUT.decode()])
def test_a_restore_whose_log_cannot_be_read_whole_is_not_shared(log, tmp_path, monkeypatch, engine):
    """Its log would say a package that failed: withheld for a value it holds, or cut at Daodan's limit, it proves no
    whole install, so no other consumer takes it as one."""
    fake, _volumes, phases = engine
    _project, manifest = _node_project(tmp_path)
    _first_restore(monkeypatch, phases, log=log)
    with node_preparation.analysis():
        container_runner.runner(manifest, fake)(TSC)
        container_runner.runner(manifest, fake)(TSC)
        assert _restores(phases) == 2
        container_runner.runner(manifest, fake)(TSC)
        assert _restores(phases) == 2  # the second one's log was whole: it is shared


def test_a_restore_that_asked_for_a_host_nobody_answered_is_not_shared_and_reaches_the_analyzer(tmp_path, monkeypatch,
                                                                                                engine):
    """The restore ended well without that host (an optional package): the step's result stands, and the analyzer
    hears of the request (`container.beside`), which keeps its language partial."""
    fake, _volumes, phases = engine
    _project, manifest = _node_project(tmp_path)
    _refusing(monkeypatch, ['{"host": "10.0.0.7", "port": "443"}'])
    with node_preparation.analysis(), container.beside([], {}) as said:
        container_runner.runner(manifest, fake)(TSC)
        [gap] = said.unapproved(())
        assert (gap["kind"], gap["hosts"]) == ("approval_required", ["10.0.0.7"])
        assert said.unapproved([{"kind": "approval_required"}]) == []  # said once
        container_runner.runner(manifest, fake)(TSC)
        assert _restores(phases) == 2


def test_a_host_allowed_after_the_restore_stopped_waiting_is_a_gap_and_the_next_restore_opens_it(tmp_path, monkeypatch,
                                                                                                 engine):
    fake, _volumes, phases = engine
    _project, manifest = _node_project(tmp_path)
    settled, start = [], container.start_proxy

    class Asked:
        def __init__(self, *_args):
            pass

        def start(self):
            pass

        def end(self):
            pass

        def waiting(self):
            return False

        def settle(self):  # the first is the restore's: the person allowed its host once npm had given up
            settled.append(self)
            return [], len(settled) == 1

    monkeypatch.setattr(container, "start_proxy", lambda *args, ask=False: start(*args))
    monkeypatch.setattr(container, "Asked", Asked)
    monkeypatch.setattr(egress, "answerable", lambda project=None: True)
    with node_preparation.analysis():
        first, = container_runner.runner(manifest, fake)(TSC)
        second, = container_runner.runner(manifest, fake)(TSC)
        assert [gap["detail"] for gap in first["gaps"] if gap["kind"] == "execution_not_repeated"] == [
            "a host was approved after the restore had stopped waiting for it; analyze again"]
        assert not [gap for gap in second.get("gaps") or () if gap["kind"] == "execution_not_repeated"]
        assert _restores(phases) == 2


def test_a_step_without_a_container_is_a_gap_with_its_cause_and_starts_nothing(tmp_path, monkeypatch):
    project = tmp_path / "project"
    project.mkdir()
    (project / "package.json").write_text('{"name":"app"}')
    (project / "package-lock.json").write_text('{"lockfileVersion":3,"packages":{"":{"name":"app"}}}')
    manifest = tmp_path / "snapshot" / "manifest.sqlite"
    snapshot.read_project(project, manifest)

    def no_engine():
        raise container.Gap("no engine can run here", "start one")

    def started(*args, **options):
        raise AssertionError("a phase started with no engine")

    monkeypatch.setattr(container, "find_engine", no_engine)
    monkeypatch.setattr(container, "free_memory", lambda: 16 * 2**30)
    monkeypatch.setattr(container, "volume_registry", lambda: tmp_path / "registry")
    monkeypatch.setattr(container, "phase", started)
    with node_preparation.analysis(), pytest.raises(container.Gap) as raised:
        container_runner.runner(manifest)([{"tool": "tsc", "argv": ["tsc", "--showConfig"], "cwd": "."}])
    assert (raised.value.cause, raised.value.remedy) == ("no engine can run here", "start one")
    assert not (tmp_path / "registry").exists()  # no volume was recorded: nothing was created, nothing to remove


def test_seed_requires_host_bridge_isolation(tmp_path, monkeypatch, engine):
    fake, _volumes, phases = engine
    project, manifest = _node_project(tmp_path)
    original_cli = container.cli
    networks = []

    def older_cli(eng, *args, **options):
        if args[:2] == ("network", "create"):
            networks.append(args)
        if args[:1] == ("version",):
            if any("Server.Components" in arg for arg in args):
                return subprocess.CompletedProcess(args, 1, b"", b"no Components")
            return subprocess.CompletedProcess(args, 0, b"1.47\n", b"")
        return original_cli(eng, *args, **options)

    monkeypatch.setattr(container, "cli", older_cli)
    with node_preparation.analysis(), pytest.raises(container.Gap) as raised:
        container_runner.runner(manifest, fake)([{"tool": "tsc", "argv": ["tsc", "--showConfig"], "cwd": "."}])
    opened = [gap for gap in raised.value.gaps if gap["kind"] == "gateway_open"]
    assert len(opened) == 1 and opened[0]["api"] == "1.47"
    assert not networks and not phases
