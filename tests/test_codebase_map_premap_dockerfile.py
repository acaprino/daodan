"""BuildKit's reading of each Dockerfile, the declaration of a build that only its Dockerfile writes.

The answers under fixtures/premap/dockerfile are the helper's (`premap/dockerfile_stages.go`, built with the BuildKit
and the Go its `go.mod` pins; a smoke test runs it again and compares) on two real Dockerfiles kept beside them:
robot-shop's dispatch (instana/robot-shop 55292e21, Apache-2.0) and OpenTelemetry Demo's currency (open-telemetry/opentelemetry-demo b825c7c2, Apache-2.0),
the latter with Compose's OPENTELEMETRY_CPP_VERSION (1.28.0, its `.env`) and without it.
"""
import json
import os
import tarfile
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]

from daodan.core import premap  # noqa: E402
from daodan.core import container, container_runner, engine_tools, preparation, service_registry  # noqa: E402
from daodan.core.preparation import go_modules  # noqa: E402
from daodan.core.premap import command_nodes, compose, dockerfile  # noqa: E402

FIXTURES = ROOT / "tests/fixtures/premap/dockerfile"


def context(*files, root=FIXTURES):
    return SimpleNamespace(inventory=SimpleNamespace(files=sorted(files), text=lambda rel: ""), stated={}, root=root)


def command(rel, args="{}"):
    return {"tool": "daodan-dockerfile", "argv": ["daodan-dockerfile", rel, args], "cwd": ".", "env": {},
            "phase": "execute"}


def test_each_dockerfile_is_read_with_its_folder_as_the_build_context():
    """`docker build -f <file> <folder>` reads a file Linguist calls a Dockerfile (`Dockerfile`, `Containerfile`,
    `*.Dockerfile`) and sends its folder as the context; `Dockerfile.dev`, a name Linguist does not list, is not
    read."""
    assert dockerfile.commands(context("dispatch/Dockerfile", "dispatch/main.go", "Dockerfile", "web/x.Dockerfile",
                                       "api/Containerfile", "Dockerfile.dev")
                               ) == [command("Dockerfile"), command("api/Containerfile"), command("dispatch/Dockerfile"),
                                     command("web/x.Dockerfile")]
    assert dockerfile.commands(context("main.go")) is None


def test_a_compose_file_s_builds_are_read_with_the_context_and_arguments_compose_gives():
    """OpenTelemetry Demo's compose.yaml builds currency from ./ with src/currency/Dockerfile and
    OPENTELEMETRY_CPP_VERSION from `.env`: Compose itself resolves that (`config --format json`), then BuildKit
    reads the Dockerfile with that argument. A Dockerfile Compose builds is not read again with its own folder as
    the context; one Compose cannot read is a gap naming the service."""
    files = ("compose.yaml", ".env", "src/currency/Dockerfile", "src/ad/Dockerfile", "dispatch/Dockerfile")
    commands = dockerfile.commands(context(*files))
    assert commands[0]["argv"][:3] == ["sh", "-c", "cd . && exec daodan-dockerfile --compose compose.yaml"]
    assert [c["argv"][1] for c in commands[1:]] == ["dispatch/Dockerfile", "src/ad/Dockerfile",
                                                    "src/currency/Dockerfile"]
    answers = [{"returncode": 0, "stdout": (FIXTURES / "otel-demo-compose.json").read_text(encoding="utf-8"),
                "stderr": ""},
               *({"returncode": 0, "stdout": (FIXTURES / "robot-shop-dispatch.json").read_text(encoding="utf-8"),
                  "stderr": ""} for _ in commands[1:])]
    out = dockerfile.read(context(*files), commands, answers)
    builds = {(b["dockerfile"], b["context"]): b for b in out["facts"]["docker_builds"]}
    assert sorted(builds) == [("dispatch/Dockerfile", "dispatch"), ("src/currency/Dockerfile", ".")]
    currency = builds[("src/currency/Dockerfile", ".")]
    assert currency["args"] == {"OPENTELEMETRY_CPP_VERSION": "1.28.0"}
    assert currency["declared_in"] == "compose.yaml#services.currency.build"
    assert [s["name"] for s in currency["stages"]] == ["base", "builder", "release"]
    # Its root .dockerignore, as BuildKit reads it: `.github`, `internal`, `src/*/README.md`, `src/*/Dockerfile`,
    # `src/*/*/Dockerfile` (recorded on Modal, 16 November 2026, with the folders and files they name).
    assert currency["dockerignore"] == ".dockerignore" and currency["excluded"] == [
        ".github/", "internal/", "src/currency/Dockerfile", "src/currency/README.md", "src/currency/genproto/Dockerfile"]
    missing = [g for g in out["gaps"] if g["path"] == "src/ad/Dockerfile"]
    assert missing and missing[0]["kind"] == "model_failed" and "compose.yaml#services.ad" in missing[0]["detail"]


@pytest.mark.parametrize("build_context, build_file, owner", [
    (".", "src/currency/Dockerfile", "src/currency/Dockerfile"),
    ("service", "src/currency/Dockerfile", None),
    (".", "Dockerfile", None),
])
def test_compose_build_cites_the_base_when_the_override_only_changes_environment(build_context, build_file, owner):
    files = {"compose.yaml": "services:\n  currency:\n    build: .\n",
             "compose.override.yaml": "services:\n  currency:\n    environment: [LOG_LEVEL=debug]\n",
             build_file: "FROM scratch\n"}
    inventory = SimpleNamespace(files=sorted(files), text=files.get)
    ctx = SimpleNamespace(inventory=inventory, stated={})
    argv = ["docker-compose", "-f", "compose.yaml", "-f", "compose.override.yaml", "config", "--format", "json"]
    listing, missing = compose._command_listing(ctx, "compose.yaml", argv, {"currency": {}})
    assert not missing
    ctx.stated["command_files"] = [listing]
    answer = json.loads((FIXTURES / "otel-demo-compose.json").read_text(encoding="utf-8"))
    answer["builds"][0].update(context=build_context, dockerfile=build_file)
    result = {"returncode": 0, "stdout": json.dumps(answer), "stderr": ""}
    [compose_command, _] = dockerfile.commands(ctx)
    [build_listing] = dockerfile.read(ctx, [compose_command], [result])["facts"]["command_files"]
    listing["nodes"].extend(build_listing["nodes"])
    up, build = command_nodes.listings(ctx.stated, files.get)["compose.yaml"]["nodes"]
    assert command_nodes.declaration(up) == "compose.override.yaml:2"
    assert command_nodes.declaration(build) == "compose.yaml:3"
    assert up.get("owner_file") == build.get("owner_file") == owner


def test_what_a_build_s_dockerignore_leaves_out_is_read_by_buildkit_s_own_matcher():
    """BuildKit's own rules (its dockerui frontend; patternmatcher v0.6.1, as BuildKit v0.34.2 pins it): the
    Dockerfile's own ignore file, `<Dockerfile>.dockerignore`, before the context's .dockerignore (here `*`, which
    would leave out everything); a folder that matches is left out whole unless an exception lies inside it
    (`docs`, with `!docs/keep.md`); `*.log` matches at the context's root only. Recorded on Modal, 16 November
    2026, from tools/: Dockerfile, .dockerignore, Dockerfile.dockerignore, docs/{a,keep}.md, x.log, sub/y.log,
    build/out.bin, src/main.c."""
    files = ("tools/Dockerfile", "tools/.dockerignore", "tools/Dockerfile.dockerignore")
    commands = dockerfile.commands(context(*files))
    answers = [{"returncode": 0, "stdout": (FIXTURES / "dockerignore-exceptions.json").read_text(encoding="utf-8"),
                "stderr": ""}]
    [build] = dockerfile.read(context(*files), commands, answers)["facts"]["docker_builds"]
    assert (build["dockerfile"], build["context"]) == ("tools/Dockerfile", "tools")
    assert build["dockerignore"] == "tools/Dockerfile.dockerignore"
    assert build["excluded"] == ["build/", "docs/a.md", "x.log"]
    # A Dockerfile without an ignore file has neither field.
    answers = [{"returncode": 0, "stdout": (FIXTURES / "robot-shop-dispatch.json").read_text(encoding="utf-8"),
                "stderr": ""}]
    [build] = dockerfile.read(context("dispatch/Dockerfile"), dockerfile.commands(context("dispatch/Dockerfile")),
                              answers)["facts"]["docker_builds"]
    assert "dockerignore" not in build and "excluded" not in build


def test_a_compose_file_compose_does_not_read_says_its_error_and_the_variables_it_found_unset():
    """OpenTelemetry Demo's compose.yaml without its `.env` file. Compose stops on a volume its blank
    HOST_FILESYSTEM leaves `:/hostfs:ro`, after warning of each
    variable it interpolates blank; the warnings come after the error."""
    files = ("compose.yaml", "src/currency/Dockerfile")
    commands = dockerfile.commands(context(*files))
    warning = 'time="2026-11-16T17:19:59Z" level=warning msg="The \\"{}\\" variable is not set. Defaulting to a ' \
              'blank string."'
    stderr = "\n".join(["invalid spec: :/hostfs:ro: empty section between colons",
                        *(warning.format(name) for name in ("CURRENCY_DOCKERFILE", "OPENTELEMETRY_CPP_VERSION",
                                                            "ENVOY_ADMIN_PORT", "ENVOY_ADMIN_PORT"))])
    answers = [{"returncode": 1, "stdout": "", "stderr": stderr},
               {"returncode": 0, "stdout": (FIXTURES / "otel-demo-currency-no-args.json").read_text(encoding="utf-8"),
                "stderr": ""}]
    out = dockerfile.read(context(*files), commands, answers)
    [gap] = [g for g in out["gaps"] if g["path"] == "compose.yaml"]
    assert gap == {"kind": "model_failed", "path": "compose.yaml", "detail": (
        "buildkit: docker compose config: invalid spec: :/hostfs:ro: empty section between colons; not set, so "
        "blank: CURRENCY_DOCKERFILE, ENVOY_ADMIN_PORT, OPENTELEMETRY_CPP_VERSION. Check the tracked .env file "
        "or set defaults in Compose.")}
    # The Dockerfile is then read as `docker build` of its folder reads it.
    assert [(b["dockerfile"], b["context"]) for b in out["facts"]["docker_builds"]] == [
        ("src/currency/Dockerfile", "src/currency")]


def placeholder(file, name):
    """`compose_env.placeholder` for a tracked .env file's variable, as Compose interpolates it."""
    return f"./daodan-dotenv-{file.encode().hex()}-{name.encode().hex()}"


def test_a_build_s_values_from_a_tracked_env_file_are_named_never_given():
    """OpenTelemetry Demo's currency: the helper runs Compose with the tracked .env's values the pre-map's container
    keeps (`container.DOTENV_VALUES`), and once without interpolating, which says what names a variable. It reads the
    Dockerfile CURRENCY_DOCKERFILE gives, a tracked path, and says the variable; an argument, and the words BuildKit
    expanded with it, keep `${NAME}`: no value reaches the fact. A value that names no file of the checkout is a gap
    naming the variable, as is a placeholder in Compose's own error (`compose._named`)."""
    files = ("compose.yaml", "src/currency/Dockerfile")
    commands = dockerfile.commands(context(*files))
    answer = {"builds": [{"service": "currency", "dockerfile": "src/currency/Dockerfile", "context": ".",
                          "args": {"OPENTELEMETRY_CPP_VERSION": "${OPENTELEMETRY_CPP_VERSION}"}, "target": "",
                          "dotenv": {"CURRENCY_DOCKERFILE": ".env", "OPENTELEMETRY_CPP_VERSION": ".env"},
                          "stages": [{"name": "builder", "base": "alpine:3.24.3", "base_stage": None, "line": 1,
                                      "commands": [{"kind": "RUN", "line": 2, "original": "RUN git clone v${V}",
                                                    "cmd": ["git clone --branch v${OPENTELEMETRY_CPP_VERSION} x"],
                                                    "shell": True}]}]}],
              "errors": [{"service": "ad", "dockerfile": "${AD_DOCKERFILE}",
                          "error": "AD_DOCKERFILE of .env gives no file or folder of the checkout"}]}
    out = dockerfile.read(context(*files), commands, [{"returncode": 0, "stdout": json.dumps(answer), "stderr": ""}])
    [build] = out["facts"]["docker_builds"]
    assert build["args"] == {"OPENTELEMETRY_CPP_VERSION": "${OPENTELEMETRY_CPP_VERSION}"}
    assert build["dotenv"] == {"CURRENCY_DOCKERFILE": ".env", "OPENTELEMETRY_CPP_VERSION": ".env"}
    assert out["gaps"] == [{"kind": "model_failed", "path": "${AD_DOCKERFILE}", "detail": (
        "buildkit: compose.yaml#services.ad.build: AD_DOCKERFILE of .env gives no file or folder of the checkout")}]
    port = placeholder(".env", "VALKEY_PORT")
    failed = dockerfile.read(context(*files), commands, [{"returncode": 1, "stdout": "",
                                                          "stderr": f"invalid proto: {port}"}])
    assert failed["gaps"][0]["detail"] == "buildkit: docker compose config: invalid proto: ${VALKEY_PORT}"


def test_apt_in_buildkit_run_is_an_offer_only_at_the_build_context():
    answer = json.loads((FIXTURES / "robot-shop-dispatch.json").read_bytes())
    answer["stages"][0]["commands"] = [
        {"kind": "RUN", "line": 2, "shell": True, "cmd": ["apt-get update && apt-get install -y cmake"]},
        {"kind": "RUN", "line": 3, "shell": False, "cmd": ["apt-get", "install", "libpq-dev"]},
        {"kind": "RUN", "line": 4, "shell": True, "cmd": ["apt-get install $PACKAGES"]},
        {"kind": "RUN", "line": 5, "shell": True, "cmd": ["if test -f flag; then apt install other; fi"]},
        {"kind": "CMD", "line": 6, "shell": True, "cmd": ["apt install unrelated"]},
    ]
    path = "service/Dockerfile"
    facts = dockerfile.read(context(path), [command(path)], [{"returncode": 0, "stdout": json.dumps(answer)}])["facts"]
    assert [(row["root"], row["declared_in"], row["argv"]) for row in facts.get("prepares", [])] == [
        ("service", f"{path}#L2", ["apt-get", "install", "cmake"]),
        ("service", f"{path}#L3", ["apt-get", "install", "libpq-dev"])]
    assert len(facts["ci_steps"]) == 2
    for step in facts["ci_steps"]:
        assert step["optional"] and step["cwd"] == "service"
        assert "project" not in step and "run" not in step and "tests" not in step
    assert all(row["optional"] for row in facts["prepares"])


def test_buildkit_s_stages_of_a_dockerfile_are_its_build_fact():
    answer = (FIXTURES / "robot-shop-dispatch.json").read_text(encoding="utf-8")
    out = dockerfile.read(context("dispatch/Dockerfile", "dispatch/main.go"), [command("dispatch/Dockerfile")],
                          [{"returncode": 0, "stdout": answer, "stderr": ""}])
    [build] = out["facts"]["docker_builds"]
    assert build == {"dockerfile": "dispatch/Dockerfile", "context": "dispatch", "args": {},
                     "stages": json.loads(answer)["stages"]}
    [stage] = build["stages"]
    assert out["facts"]["packages"] == [{"ecosystem": "docker", "name": "golang",
                                         "declared_in": f"dispatch/Dockerfile#L{stage['line']}"}]
    assert stage["base"] == "golang:1.17" and [(c["kind"], c["line"]) for c in stage["commands"]] == [
        ("WORKDIR", 3), ("COPY", 5), ("RUN", 7), ("RUN", 8), ("CMD", 10)]
    assert not out.get("gaps")


def test_a_build_argument_without_a_value_stays_unset_and_a_given_one_is_expanded():
    """currency's `ARG OPENTELEMETRY_CPP_VERSION` has no default: Compose gives 1.28.0; without it BuildKit leaves
    it unset. A stage FROM an earlier one names it; the base before the first FROM keeps its digest."""
    given, unset = (json.loads((FIXTURES / name).read_text(encoding="utf-8"))["stages"]
                    for name in ("otel-demo-currency.json", "otel-demo-currency-no-args.json"))
    assert [(s["name"], s["base_stage"]) for s in given] == [("base", None), ("builder", 0), ("release", 0)]
    assert given[0]["base"].endswith("@sha256:be2656061b536c1883c4034790e21d0a09c5aaaf51968b89368a3c0371ea2c9a")
    [arg] = [c for c in given[1]["commands"] if c["kind"] == "ARG"]
    assert arg["args"] == [{"OPENTELEMETRY_CPP_VERSION": "1.28.0"}]
    [arg] = [c for c in unset[1]["commands"] if c["kind"] == "ARG"]
    assert arg["args"] == [{"OPENTELEMETRY_CPP_VERSION": None}] and arg["line"] == 26


def test_a_dockerfile_no_one_builds_is_no_start_where_its_folder_lacks_a_source_it_copies(tmp_path):
    """robot-shop's dispatch copies `*.go`: with them in its folder it is a start; without them `docker build` of
    the folder would stop at the COPY, so it is a gap naming the line and the source, and the fact stays. A source the
    inventory does not record, a picture, is found on disk."""
    answer = (FIXTURES / "robot-shop-dispatch.json").read_text(encoding="utf-8")
    run = [{"returncode": 0, "stdout": answer, "stderr": ""}]
    held = dockerfile.read(context("dispatch/Dockerfile", "dispatch/main.go"), [command("dispatch/Dockerfile")], run)
    assert [start["declared_in"] for start in held["facts"]["starts"]] == ["dispatch/Dockerfile"]
    lacking = dockerfile.read(context("dispatch/Dockerfile", "main.go", root=tmp_path), [command("dispatch/Dockerfile")], run)
    assert "starts" not in lacking["facts"] and lacking["facts"]["docker_builds"][0]["context"] == "dispatch"
    [gap] = lacking["gaps"]
    assert gap["kind"] == "image_build_unstated" and gap["path"] == "dispatch/Dockerfile"
    assert "line 5 copies *.go, which dispatch does not hold" in gap["detail"]
    picture = json.dumps({"stages": [{"name": "", "base": "nginx:1.29", "base_stage": None, "line": 1, "commands": [
        {"kind": "COPY", "line": 2, "sources": ["logo.png"], "dest": "/usr/share/nginx/html/"}]}]})
    (tmp_path / "web").mkdir()
    (tmp_path / "web/logo.png").write_bytes(b"\x89PNG")
    shown = dockerfile.read(context("web/Dockerfile", root=tmp_path), [command("web/Dockerfile")],
                            [{"returncode": 0, "stdout": picture, "stderr": ""}])
    assert [start["declared_in"] for start in shown["facts"]["starts"]] == ["web/Dockerfile"] and not shown.get("gaps")


def test_a_dockerignore_that_leaves_out_most_of_a_large_checkout_is_read_in_a_moment():
    """`*` and `!*.csproj`: BuildKit's matcher then lists each file it leaves out (`excluded`), here 20,000 of 20,000;
    what the context holds is still found at once (a lookup for each folder above a path), and the copy of the kept
    project file is a start."""
    files = [f"src/m{n // 100}/f{n}.cs" for n in range(20_000)]
    stages = [{"name": "", "base": "mcr.microsoft.com/dotnet/sdk:10.0", "base_stage": None, "line": 1, "commands": [
        {"kind": "COPY", "line": 2, "sources": ["app.csproj"], "dest": "."}]}]
    answer = {"stages": stages, "dockerignore": ".dockerignore", "excluded": files}
    started = time.perf_counter()
    out = dockerfile.read(context("Dockerfile", ".dockerignore", "app.csproj", *files), [command("Dockerfile")],
                          [{"returncode": 0, "stdout": json.dumps(answer), "stderr": ""}])
    assert time.perf_counter() - started < 2
    assert [start["declared_in"] for start in out["facts"]["starts"]] == ["Dockerfile"]


def test_a_dockerfile_buildkit_does_not_read_is_a_gap_naming_it():
    out = dockerfile.read(context("dispatch/Dockerfile"), [command("dispatch/Dockerfile")],
                          [{"returncode": 1, "stdout": "", "stderr": "dockerfile parse error on line 3: unknown "
                                                                     "instruction: FORM\n"}])
    assert out == {"facts": {}, "gaps": [{"kind": "model_failed", "path": "dispatch/Dockerfile",
                                          "detail": "buildkit: dockerfile parse error on line 3: unknown "
                                                    "instruction: FORM"}]}


def test_the_helper_is_built_in_the_container_with_buildkit_at_its_pin():
    spec = container_runner.TOOLS["daodan-dockerfile"]
    assert (None, None, "dockerfile_stages.go") in spec["files"]
    assert (*premap.compose.DOWNLOAD, "docker-compose") in spec["files"]  # Compose's own reading of its files
    lock = (container_runner.BUILD_SCRIPTS / "go.mod").read_text(encoding="utf-8").splitlines()
    assert f"\tgithub.com/moby/buildkit {dockerfile.VERSION}" in lock
    assert f"\tgithub.com/docker/buildx {dockerfile.BUILDX}" in lock
    asked = next(line.split()[1] for line in lock if line.startswith("go "))  # `GOTOOLCHAIN=local`: Daodan's Go builds it
    assert preparation._release(asked) <= preparation._release(preparation.NEEDS["go"]["version"])
    assert dockerfile in premap.SOURCES and "docker_builds" in premap.IDENTITY


def test_the_helper_s_build_reaches_no_host_its_modules_are_carried_in():
    """The owner's rule of 28 November 2026: what is Daodan's, Daodan downloads once and carries in; the container
    downloads only what the project asks. The helper's build opens no registry and names no host: it reads the
    modules Daodan carried (`go_modules.archive`) and Go checks them against the `go.sum` beside the source."""
    spec = container_runner.TOOLS["daodan-dockerfile"]
    first, files, hosts, _gaps, _tools = container_runner.plan("daodan-dockerfile", [])
    assert not spec.get("registries") and hosts == () and first["phase"] == "execute"
    assert {(None, None, "go.mod"), (None, None, "go.sum"),
            (container_runner._modules, None, go_modules.NAME)} <= set(files)
    script = first["argv"][2]
    assert f"GOPROXY=file://{container_runner.MODULES} go build" in script and "GOFLAGS=-mod=readonly" in script
    assert "go get" not in script and "go mod init" not in script
    for name in ("dockerfile_stages.go", "go.mod", "go.sum"):
        assert container_runner.fetched(None, None, name) == container_runner.BUILD_SCRIPTS / name


@pytest.mark.skipif(os.environ.get("DAODAN_PREMAP_SMOKE") != "1",
                    reason="set DAODAN_PREMAP_SMOKE=1 to run the helper and its Go test in a real container")
def test_smoke_the_helper_s_go_test_passes_and_its_answers_are_the_fixtures(tmp_path):
    """In one container, where the helper is built and never on the host: its own Go test, offline with the modules
    the build verified, then its answers on the Dockerfiles kept beside the fixtures, which must be those fixtures."""
    from daodan.core import snapshot
    project = tmp_path / "proj"
    for source, rel in (("robot-shop-dispatch.Dockerfile", "dispatch/Dockerfile"),
                        ("otel-demo-currency.Dockerfile", "src/currency/Dockerfile")):
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text((FIXTURES / source).read_text(encoding="utf-8"), encoding="utf-8")
    (project / ".env").write_text("ENV_TEST_KEY=helper-only\n", encoding="utf-8")
    (project / "Dockerfile").write_text("FROM scratch\nARG NOTE\nENV TEXT=$NOTE\n", encoding="utf-8")
    (project / "compose.yaml").write_text(
        'services:\n'
        '  app:\n    build:\n      context: .\n      args: ["NOTE=prefix=${ENV_TEST_KEY}"]\n'
        '  other:\n    build:\n      context: .\n      args: ["${ENV_TEST_KEY}=private"]\n',
        encoding="utf-8")
    manifest = tmp_path / "out" / "manifest.sqlite"
    snapshot.read_project(project, manifest)
    test = (container_runner.BUILD_SCRIPTS / "dockerfile_stages_test.go").read_text(encoding="utf-8")
    script = (f"test -s {container_runner.STATE}/dotenv-values.json && "
              f"cp {container_runner.IN}/dockerfile_stages_test.go {container_runner.STATE}/dockerfile/main_test.go"
              f" && cd {container_runner.STATE}/dockerfile && export CGO_ENABLED=0 GOFLAGS=-mod=readonly GOPROXY=off"
              " GOTOOLCHAIN=local && go vet . && go test .")
    cases = [("dispatch/Dockerfile", {}, "robot-shop-dispatch.json"),
             ("src/currency/Dockerfile", {"OPENTELEMETRY_CPP_VERSION": "1.28.0"}, "otel-demo-currency.json"),
             ("src/currency/Dockerfile", {}, "otel-demo-currency-no-args.json")]
    tested, composed, *answers = container_runner.runner(manifest, engine=container.find_engine())([
        {"tool": "daodan-dockerfile", "argv": ["sh", "-c", script], "cwd": ".", "env": {}, "phase": "execute",
         "inputs": {"dockerfile_stages_test.go": test}},
        *dockerfile.commands(context("compose.yaml")),
        *(command(rel, json.dumps(args)) for rel, args, _ in cases)])
    assert tested["returncode"] == 0, tested
    assert composed["returncode"] == 0, composed["stderr"]
    assert "helper-only" not in composed["stdout"]
    model = json.loads(composed["stdout"])
    [build] = model["builds"]
    assert build["service"] == "app" and build["args"] == {"NOTE": "prefix=${ENV_TEST_KEY}"}
    assert build["dotenv"] == {"ENV_TEST_KEY": ".env"}
    assert [error["service"] for error in model["errors"]] == ["other"]
    for (rel, _, fixture), answer in zip(cases, answers):
        assert answer["returncode"] == 0, answer
        assert json.loads(answer["stdout"])["stages"] == json.loads(
            (FIXTURES / fixture).read_text(encoding="utf-8"))["stages"], (fixture, answer["stdout"])


def test_go_sum_names_the_files_of_the_module_proxy():
    lock = ("github.com/Azure/go-ansiterm v0.0.0-20250102033503-faa5f7b0171c h1:udKWzYgxTojEKWjV8V+WSxDXJ4NFATAsZjh8iIbsQIg=\n"
            "github.com/Azure/go-ansiterm v0.0.0-20250102033503-faa5f7b0171c/go.mod h1:xomTg63KZ2rFqZQzSB4Vz2SUXa1BpHTVz9L5PTmOC4E=\n"
            "\n"
            "github.com/docker/cli v29.9.3+incompatible h1:x=\n")
    assert go_modules.files(lock) == [
        "github.com/!azure/go-ansiterm/@v/v0.0.0-20250102033503-faa5f7b0171c.zip",
        "github.com/!azure/go-ansiterm/@v/v0.0.0-20250102033503-faa5f7b0171c.mod",
        "github.com/docker/cli/@v/v29.9.3+incompatible.zip"]
    own = (container_runner.BUILD_SCRIPTS / "go.sum").read_text(encoding="utf-8")
    named = go_modules.files(own)
    assert len(named) == len(set(named)) == len(own.splitlines())
    assert {f"github.com/moby/buildkit/@v/{dockerfile.VERSION}.zip",
            f"github.com/docker/buildx/@v/{dockerfile.BUILDX}.zip"} <= set(named)


def test_the_modules_are_downloaded_once_on_the_host_into_one_archive(tmp_path, monkeypatch):
    lock = tmp_path / "go.sum"
    lock.write_text("example.com/Kept v1.2.3 h1:a=\nexample.com/Kept v1.2.3/go.mod h1:b=\n", encoding="utf-8")
    asked = []

    def download(url, target, **_options):
        asked.append(url)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(url.encode("utf-8"))
        return target

    monkeypatch.setattr(engine_tools, "shared_engine_dir", lambda name: tmp_path / "shared" / name)
    monkeypatch.setattr(engine_tools, "download", download)
    made = go_modules.archive(lock)
    names = ["example.com/!kept/@v/v1.2.3.zip", "example.com/!kept/@v/v1.2.3.mod"]
    assert sorted(asked) == sorted(f"{go_modules.PROXY}/{name}" for name in names)
    with tarfile.open(made) as bundle:
        assert bundle.getnames() == names
        assert bundle.extractfile(names[1]).read() == f"{go_modules.PROXY}/{names[1]}".encode("utf-8")
    assert [path.name for path in made.parent.iterdir()] == [go_modules.NAME]  # nothing but the archive stays
    assert go_modules.archive(lock) == made and len(asked) == 2  # once: the second analysis downloads nothing

    def cut(url, target, **_options):
        raise OSError("connection reset")

    monkeypatch.setattr(engine_tools, "download", cut)
    lock.write_text("example.com/other v0.1.0 h1:c=\n", encoding="utf-8")
    with pytest.raises(container.Gap, match="could not be downloaded from https://proxy.golang.org"):
        go_modules.archive(lock)
    assert not list((tmp_path / "shared").rglob("*.tar"))[1:]  # the first archive alone


def test_dockerfile_and_compose_emit_image_starts_with_ports_siblings_and_masked_dotenv():
    """`T3.B.25`: standalone Dockerfiles emit `starts` from the `ports` BuildKit expands for `EXPOSE`;
    Compose files emit `starts` even without any CI step, keeping sibling non-build services and `${NAME}` placeholders
    without adding unstarted services to `facts["services"]`."""
    from daodan.core.premap import compose as compose_src

    # 1. Standalone Dockerfiles with the `ports` of `dockerfile_stages.go`, one of them `EXPOSE ${VAR}`
    answer = {"stages": [{"name": "run", "base": "python:3.12-slim", "base_stage": None, "line": 1,
                          "commands": [{"kind": "EXPOSE", "line": 3, "end_line": 3, "original": "EXPOSE 53/udp 8080/tcp",
                                        "ports": ["53/udp", "8080/tcp"]}]}]}
    out = dockerfile.read(context("api/Dockerfile"), [command("api/Dockerfile")],
                          [{"returncode": 0, "stdout": json.dumps(answer), "stderr": ""}])
    assert out["facts"]["starts"] == [{
        "root": "api", "mode": "image", "runner": "docker", "argv": None,
        "declared_in": "api/Dockerfile", "port": 8080, "needs_build": False,
        "image": {"dockerfile": "api/Dockerfile", "context": "api", "args": {}},
    }]
    currency = json.loads((FIXTURES / "otel-demo-currency.json").read_text(encoding="utf-8"))["stages"]
    assert dockerfile._exposed_port(currency) == 7001

    # 2. Unstarted Compose file (no CI step in `stated`)
    ctx = context("docker-compose.yml", "Dockerfile")
    cmds = compose_src.commands(ctx)
    assert [cmd["argv"] for cmd in cmds] == [
        ["docker-compose", "-f", "docker-compose.yml", "config", "--format", "json"],
        ["docker-compose", "-f", "docker-compose.yml", "config", *compose_src.SERVICE_NAMES],
    ]
    secret_ph = placeholder(".env", "DB_PASS")
    cfg = {"services": {
        "api": {"build": {"context": "/work", "dockerfile": "Dockerfile", "target": "runtime",
                          "args": {"TOKEN": secret_ph}},
                "ports": [{"target": 8000, "published": "8000", "protocol": "tcp"}],
                "environment": {"DATABASE_URL": f"postgres://u:{secret_ph}@db:5432/app"},
                "depends_on": {"db": {"condition": "service_started"}, "cache": {"condition": "service_started"}}},
        "worker": {"build": {"context": "/work", "dockerfile": "Dockerfile"}, "command": ["python", "worker.py"]},
        "db": {"image": "postgres:16", "environment": {"POSTGRES_PASSWORD": secret_ph}},
        "cache": {"image": "redis:7"},
    }}
    c_out = compose_src.read(ctx, cmds, [{"returncode": 0, "stdout": json.dumps(cfg), "stderr": "", "root": "/work"}])
    assert "services" not in c_out["facts"]  # unstarted Compose never pollutes CI `services`
    by_decl = {s["declared_in"]: s for s in c_out["facts"]["starts"]}
    assert sorted(by_decl) == ["docker-compose.yml#services.api", "docker-compose.yml#services.worker"]
    api = by_decl["docker-compose.yml#services.api"]
    assert api["root"] == "." and api["mode"] == "image" and api["port"] == 8000 and api["argv"] is None
    assert api["image"]["target"] == "runtime" and api["image"]["args"] == {"TOKEN": "${DB_PASS}"}
    assert api["image"]["env"] == {"DATABASE_URL": "postgres://u:${DB_PASS}@db:5432/app"}
    assert api["image"]["dotenv"] == {"DB_PASS": ".env"}
    assert [s["name"] for s in api["image"]["services"]] == ["db", "cache"]
    assert all(s["host"] == s["name"] and s["wait"] == "ports" for s in api["image"]["services"])
    assert secret_ph not in json.dumps(c_out)
    assert by_decl["docker-compose.yml#services.worker"]["port"] is None

    # 3. `dockerfile.read` does not duplicate a Compose service already stated by `compose`
    ctx_stated = SimpleNamespace(inventory=ctx.inventory, stated={"starts": c_out["facts"]["starts"]})
    df_cmds = dockerfile.commands(ctx_stated)
    compose_ans = {"builds": [{"service": "api", "dockerfile": "Dockerfile", "context": ".", "args": {}, "target": "runtime",
                               "stages": answer["stages"]}], "errors": []}
    df_out = dockerfile.read(ctx_stated, df_cmds, [
        {"returncode": 0, "stdout": json.dumps(compose_ans), "stderr": ""},
        {"returncode": 0, "stdout": json.dumps(answer), "stderr": ""},
    ])
    assert "starts" not in df_out["facts"]


def test_a_ci_step_s_docker_commands_and_a_build_push_action_are_stated_for_buildx_to_read():
    """Mercury's reading of a workflow states each `docker` command a step runs (Compose's aside), past the variables
    it sets and `sudo` (`compose.programs`), and a `docker/build-push-action` step as the `docker buildx build` its
    inputs give; one with a word the shell or the CI computes has `computed`, and so does one in a folder the CI
    computes, with that `folder`. `command -v docker` looks Docker up and runs nothing. Which builds, and what, is
    Buildx's to say."""
    from daodan.core.premap import mercury_ci
    doc = {"jobs": {
        "test": {"steps": [
            {"uses": "actions/checkout@v4"},
            {"run": "docker build --target runtime .\nDOCKER_BUILDKIT=1 docker build --target test .\n"
                    "sudo docker build --target lint .", "working-directory": "app"},
            {"run": "command -v docker || exit 1\nsudo command -pV docker\ndocker compose up -d\ndocker push $IMAGE"},
            {"uses": "docker/build-push-action@v7", "with": {"context": ".", "target": "test",
                                                             "build-args": "A=1\nB=2"}},
            {"uses": "docker/build-push-action@v7", "with": {"tags": "${{ env.TAG }}", "file": "${{ env.F }}"}},
            {"run": "docker build --target test .", "working-directory": "${{ matrix.dir }}"},
        ]}}}
    step = ".github/workflows/t.yml#jobs.test.steps."
    assert mercury_ci._ci_builds(".github/workflows/t.yml", doc) == [
        {"declared_in": step + "1", "cwd": "app", "argv": ["docker", "build", "--target", "runtime", "."]},
        {"declared_in": step + "1", "cwd": "app", "argv": ["docker", "build", "--target", "test", "."]},
        {"declared_in": step + "1", "cwd": "app", "argv": ["docker", "build", "--target", "lint", "."]},
        {"declared_in": step + "2", "cwd": ".", "argv": ["docker", "push", "$IMAGE"], "computed": True},
        {"declared_in": step + "3", "cwd": ".",
         "argv": ["docker", "buildx", "build", "--target", "test", "--build-arg", "A=1", "--build-arg", "B=2", "."]},
        {"declared_in": step + "4", "cwd": ".", "argv": ["docker", "buildx", "build", "--file", "${{ env.F }}", "."],
         "computed": True},
        {"declared_in": step + "5", "cwd": ".", "argv": ["docker", "build", "--target", "test", "."], "computed": True,
         "folder": "${{ matrix.dir }}"}]


def test_a_ci_build_with_a_word_the_shell_computes_is_read_as_written_only_where_buildkit_reads_none_of_it():
    """Buildx places each word of a `computed` command: a computed tag changes nothing BuildKit reads, and the build is
    read as written (a start, its Dockerfile not read alone with its own folder); a computed argument, a word Buildx
    fails on, or a folder the CI computes is a `model_partial` gap naming the step, and a Dockerfile Buildx found is
    not read alone either; one Buildx reads as no build (`docker push $IMAGE`) is nothing."""
    step = ".github/workflows/t.yml#jobs.image.steps."
    ctx = SimpleNamespace(inventory=SimpleNamespace(files=["Dockerfile", "api/Dockerfile", "docker/Dockerfile",
                                                           "package.json"]), stated={"ci_builds": [
        {"declared_in": step + "1", "cwd": ".", "argv": ["docker", "build", "-t", "app:$GITHUB_SHA", "-f",
                                                         "docker/Dockerfile", "."], "computed": True},
        {"declared_in": step + "2", "cwd": ".", "argv": ["docker", "build", "--build-arg", "V=$V", "api"],
         "computed": True},
        {"declared_in": step + "3", "cwd": ".", "argv": ["docker", "buildx", "build", "--file", "${{ env.F }}", "."],
         "computed": True},
        {"declared_in": step + "4", "cwd": ".", "argv": ["docker", "build", "."], "computed": True,
         "folder": "${{ matrix.dir }}"},
        {"declared_in": step + "5", "cwd": ".", "argv": ["docker", "push", "$IMAGE"], "computed": True}]})
    commands = dockerfile.commands(ctx)
    assert [c["argv"][1] for c in commands] == [*["--cli"] * 5, "Dockerfile", "api/Dockerfile", "docker/Dockerfile"]
    assert commands[3]["folder"] == "${{ matrix.dir }}"
    copies = [{"name": "", "base": "node:24", "base_stage": None, "line": 1, "commands": [
        {"kind": "COPY", "line": 2, "sources": ["package.json"], "dest": "."},
        {"kind": "EXPOSE", "line": 3, "ports": ["3000"]}]}]
    plain = [{"name": "", "base": "alpine:3.24", "base_stage": None, "line": 1, "commands": []}]

    def built(dockerfile, context, args=None, stages=plain):
        return {"returncode": 0, "stdout": json.dumps({"dockerfile": dockerfile, "context": context, "target": "",
                                                       "args": args or {}, "stages": stages}), "stderr": ""}
    out = dockerfile.read(ctx, commands, [
        built("docker/Dockerfile", ".", stages=copies), built("api/Dockerfile", "api", {"V": "$V"}),
        {"returncode": 1, "stdout": "", "stderr": "/work/${{ env.F }} is no file or folder of the checkout\n"},
        built("Dockerfile", "."), {"returncode": 0, "stdout": "{}\n", "stderr": ""},
        *({"returncode": 0, "stdout": json.dumps({"stages": stages}), "stderr": ""} for stages in (
            plain, plain, copies))])
    assert [(gap["kind"], gap["path"]) for gap in out["gaps"]] == [("model_partial", step + n) for n in "234"]
    assert out["gaps"][0]["detail"] == ("buildkit: `docker build --build-arg 'V=$V' api` builds with a word the shell "
                                        "or the CI computes: what it builds is not written, and Daodan does not read it")
    assert "runs in `${{ matrix.dir }}`, a folder the CI computes or outside the checkout" in out["gaps"][2]["detail"]
    assert [(b["dockerfile"], b["context"], b.get("declared_in")) for b in out["facts"]["docker_builds"]] == [
        ("docker/Dockerfile", ".", step + "1"), ("Dockerfile", ".", None)]
    assert [(start["declared_in"], start["root"], start["port"]) for start in out["facts"]["starts"]] == [
        (step + "1", ".", 3000), ("Dockerfile", ".", None)]


def test_the_image_a_ci_step_builds_is_a_start_with_the_step_s_context_and_arguments():
    """A CI build that names no stage is the image the CI makes: a start from Buildx's reading, its context and
    arguments the step's, once where two steps build it; the Dockerfile is not read again alone."""
    step = ".github/workflows/t.yml#jobs.image.steps."
    ctx = SimpleNamespace(inventory=SimpleNamespace(files=["Dockerfile", "package.json"]), stated={"ci_builds": [
        {"declared_in": step + n, "cwd": ".", "argv": ["docker", "build", "-t", "app", "--build-arg", "MODE=prod", "."]}
        for n in "12"]})
    stages = [{"name": "", "base": "node:24", "base_stage": None, "line": 1, "commands": [
        {"kind": "COPY", "line": 2, "sources": ["package.json"], "dest": "."},
        {"kind": "EXPOSE", "line": 3, "ports": ["3000"]}]}]
    answer = {"dockerfile": "Dockerfile", "context": ".", "target": "", "args": {"MODE": "prod"}, "stages": stages}
    out = dockerfile.read(ctx, dockerfile.commands(ctx), [
        *({"returncode": 0, "stdout": json.dumps(answer), "stderr": ""} for _ in "12"),
        {"returncode": 0, "stdout": json.dumps({"stages": stages}), "stderr": ""}])
    assert out["facts"]["starts"] == [{
        "root": ".", "mode": "image", "runner": "docker", "argv": None, "declared_in": step + "1", "port": 3000,
        "needs_build": False, "image": {"dockerfile": "Dockerfile", "context": ".", "args": {"MODE": "prod"}}}]
    assert [b["declared_in"] for b in out["facts"]["docker_builds"]] == [step + "1"] and not out.get("gaps")


def test_a_stage_a_ci_step_builds_by_name_is_a_tests_entry_of_buildkit():
    """Each `ci_builds` command is read by Buildx's `build` command (`--cli`) in the step's folder: a build with
    `--target` is a `tests` entry, runner `buildkit`, with the build; its Dockerfile a `docker_builds` fact unless
    already one; a command that is no build is nothing; one Buildx does not read is a gap naming the step."""
    step = ".github/workflows/t.yml#jobs.test.steps.1"
    ctx = SimpleNamespace(inventory=SimpleNamespace(files=["app/Dockerfile"]), stated={"ci_builds": [
        {"declared_in": step, "cwd": "app", "argv": ["docker", "build", "--target", "test", "."]},
        {"declared_in": step, "cwd": "app", "argv": ["docker", "push", "x"]},
        {"declared_in": "release.yml#jobs.r.steps.0", "cwd": ".", "argv": ["docker", "build", "--target", "test",
                                                                           "app"]},
        {"declared_in": step, "cwd": "app", "argv": ["docker", "build", "-"]}]})
    commands = dockerfile.commands(ctx)
    assert [c["argv"] for c in commands] == [
        ["daodan-dockerfile", "--cli", "docker", "build", "--target", "test", "."],
        ["daodan-dockerfile", "--cli", "docker", "push", "x"],
        ["daodan-dockerfile", "--cli", "docker", "build", "--target", "test", "app"],
        ["daodan-dockerfile", "--cli", "docker", "build", "-"],
        ["daodan-dockerfile", "app/Dockerfile", "{}"]]
    assert commands[0]["cwd"] == "app" and commands[0]["declared_in"] == step
    stages = [{"name": "base", "base": "alpine:3.24", "base_stage": None, "line": 1, "commands": []},
              {"name": "test", "base": "base", "base_stage": 0, "line": 2, "commands": []}]
    answers = [{"returncode": 0, "stdout": json.dumps({"dockerfile": "Dockerfile", "context": ".", "target": "test",
                                                       "args": {}, "stages": stages}), "stderr": ""},
               {"returncode": 0, "stdout": "{}\n", "stderr": ""},
               # another workflow builds the same stage from the checkout's root: one entry, the first step's
               {"returncode": 0, "stdout": json.dumps({"dockerfile": "app/Dockerfile", "context": "app", "target": "test",
                                                       "args": {}, "stages": stages}), "stderr": ""},
               {"returncode": 1, "stdout": "", "stderr": "/work/app/- is no file or folder of the checkout\n"},
               {"returncode": 0, "stdout": json.dumps({"stages": stages}), "stderr": ""}]
    out = dockerfile.read(ctx, commands, answers)
    assert out["facts"]["tests"] == [{"root": "app", "runner": "buildkit", "declared_in": step, "source": "ci",
                                      "image": {"dockerfile": "app/Dockerfile", "context": "app", "args": {},
                                                "target": "test"}}]
    assert [(b["dockerfile"], b["context"], b["declared_in"]) for b in out["facts"]["docker_builds"]] == [
        ("app/Dockerfile", "app", step)]
    assert out["facts"]["packages"] == [{"ecosystem": "docker", "name": "alpine", "declared_in": "app/Dockerfile#L1"}]
    [gap] = out["gaps"]
    assert gap["kind"] == "model_failed" and gap["path"] == step and "docker build -" in gap["detail"]


def test_a_dockerfile_a_ci_step_builds_from_another_folder_is_not_one_nobody_builds():
    """`docker build -f docker/Dockerfile .` builds from the checkout's root: that is the build, and its start, and the
    Dockerfile is not read again with its own folder as the context, which lacks the package.json it copies."""
    step = ".github/workflows/t.yml#jobs.image.steps.1"
    ctx = SimpleNamespace(inventory=SimpleNamespace(files=["docker/Dockerfile", "package.json"]), stated={
        "ci_builds": [{"declared_in": step, "cwd": ".", "argv": ["docker", "build", "-f", "docker/Dockerfile", "."]}]})
    commands = dockerfile.commands(ctx)
    stages = [{"name": "", "base": "node:24", "base_stage": None, "line": 1, "commands": [
        {"kind": "COPY", "line": 2, "sources": ["package.json"], "dest": "."}]}]
    out = dockerfile.read(ctx, commands, [
        {"returncode": 0, "stdout": json.dumps({"dockerfile": "docker/Dockerfile", "context": ".", "target": "",
                                                "args": {}, "stages": stages}), "stderr": ""},
        {"returncode": 0, "stdout": json.dumps({"stages": stages}), "stderr": ""}])
    assert [(b["dockerfile"], b["context"], b["declared_in"]) for b in out["facts"]["docker_builds"]] == [
        ("docker/Dockerfile", ".", step)]
    assert not out.get("gaps") and [(start["root"], start["declared_in"], start["image"]["dockerfile"])
                                    for start in out["facts"]["starts"]] == [(".", step, "docker/Dockerfile")]


def test_a_build_only_a_profile_or_a_secondary_file_declares_is_compose_s_and_no_start_of_its_own():
    """The helper reads every profile's services: `debug`'s build is a fact, and no start, as in `compose`; the build
    of the service a secondary file adds is a fact too. Neither Dockerfile is then read alone."""
    files = ["compose.yaml", "compose.e2e.yaml", "Dockerfile", "tools/Dockerfile", "e2e/Dockerfile"]
    node = {"name": "e2e", "call": ["docker", "compose", "-f", "compose.yaml", "-f", "compose.e2e.yaml", "up", "e2e"]}
    ctx = SimpleNamespace(inventory=SimpleNamespace(files=files, text=lambda rel: ""),
                          stated={"command_files": [{"path": "compose.e2e.yaml", "nodes": [node]}]})
    commands = dockerfile.commands(ctx)
    assert [c["argv"][2].rpartition("--compose ")[2] for c in commands[:2]] == [
        "compose.yaml", "compose.yaml compose.e2e.yaml"]

    def build(service, folder, **more):
        return {"service": service, "dockerfile": f"{folder}/Dockerfile", "context": folder, "args": {}, "target": "",
                "stages": [], **more}
    answers = [{"returncode": 0, "stdout": json.dumps({"builds": builds, "errors": []}), "stderr": ""} for builds in (
        [build("web", "."), build("debug", "tools", profiles=["debug"])], [build("web", "."), build("e2e", "e2e")])]
    answers += [{"returncode": 0, "stdout": json.dumps({"stages": []}), "stderr": ""} for _ in commands[2:]]
    out = dockerfile.read(ctx, commands, answers)
    assert sorted((b["dockerfile"], b["declared_in"]) for b in out["facts"]["docker_builds"]) == [
        ("Dockerfile", "compose.yaml#services.web.build"), ("e2e/Dockerfile", "compose.e2e.yaml#services.e2e.build"),
        ("tools/Dockerfile", "compose.yaml#services.debug.build")]
    assert [start["declared_in"] for start in out["facts"]["starts"]] == ["compose.yaml#services.web"]


def test_the_dynamic_step_builds_each_stage_the_ci_builds_by_name_and_says_how_it_ended(monkeypatch, tmp_path):
    """`runner.stage_tests` builds each `buildkit` entry with BuildKit (`container.build_image`), the image then
    removed: `passed` where it built, `failed` with the instruction's line and a `tests_failed` gap, `not_started`
    where an approval was asked for."""
    from contextlib import contextmanager
    from daodan.core import container
    from daodan.core.dynamic import runner
    answers = iter([{"state": "built", "image": "daodan-app-1", "registry_entry": None, "gaps": []},
                    {"state": "failed", "line": 9, "cause": "RUN ./test.sh: exit code 1", "gaps": []},
                    {"state": "failed", "asked": ["pypi.org"], "gaps": [{"kind": "egress_approval"}]}])
    built, removed = [], []

    @contextmanager
    def lease(engine=None):
        yield "engine"
    monkeypatch.setattr(container, "lease", lease)
    monkeypatch.setattr(container, "build_image", lambda project, spec, **options: built.append(spec) or next(answers))
    monkeypatch.setattr(container, "remove_image", lambda engine, tag, entry=None: removed.append(tag))
    entry = {"root": ".", "runner": "buildkit", "declared_in": "w.yml#jobs.t.steps.1",
             "image": {"dockerfile": "Dockerfile", "context": ".", "args": {}, "target": "test"}}
    record = {"tests": [entry, {**entry, "declared_in": "w.yml#jobs.t.steps.2"},
                        {**entry, "declared_in": "w.yml#jobs.t.steps.3"}, {"root": ".", "runner": "pytest"}]}
    seen = runner.stage_tests(tmp_path, record, tmp_path / "out")
    assert len(built) == 3 and removed == ["daodan-app-1"]
    assert [(run["state"], run.get("line")) for run in seen["runs"]] == [("passed", None), ("failed", 9),
                                                                          ("not_started", None)]
    assert [gap["kind"] for gap in seen["gaps"]] == ["tests_failed", "egress_approval"]
    assert seen["gaps"][0]["path"] == "Dockerfile:9" and "w.yml#jobs.t.steps.2" in seen["gaps"][0]["detail"]


def test_only_external_buildkit_stage_bases_are_packages():
    """A base BuildKit cannot name (an argument without a value: the helper's `base` empty, `unmatched` naming it) is
    a gap, and no reader of the stages takes it for an image: the stack's packages are the pre-map's. A base whose tag
    alone lacks its value keeps its repository, and the gap."""
    stages = [{"line": 2, "base": "docker.io/library/node:22", "name": "builder"},
              {"line": 4, "base": "builder", "base_stage": 0}, {"line": 6, "base": "scratch"},
              {"line": 8, "base": ""}, {"line": 10, "base": "", "unmatched": ["REGISTRY"]},
              {"line": 12, "base": "", "unmatched": ["TARGETARCH"]},
              {"line": 14, "base": "python:-slim", "unmatched": ["PY"]}]
    out = dockerfile.read(context("Dockerfile"), [command("Dockerfile")],
                          [{"returncode": 0, "stdout": json.dumps({"stages": stages}), "stderr": ""}])
    assert out["facts"]["packages"] == [{"ecosystem": "docker", "name": "node", "declared_in": "Dockerfile#L2"},
                                        {"ecosystem": "docker", "name": "python", "declared_in": "Dockerfile#L14"}]
    assert [g["kind"] for g in out["gaps"]] == ["model_partial"] * 4 and all(g["remedy"] for g in out["gaps"])
    assert [g["detail"].partition(": ")[2] for g in out["gaps"]] == [
        "", "REGISTRY without a value", "TARGETARCH without a value", "PY without a value"]
    assert service_registry.step1_packages(Path("unused"), out["facts"]) == [("docker", "node", "Dockerfile", 2, None),
                                                                             ("docker", "python", "Dockerfile", 14, None)]


def test_an_image_a_build_only_copies_from_or_mounts_is_declared_with_the_runtime_its_tag_names():
    """BuildKit reads a COPY or a mount `from` as the stage of that name, in any case and also further down, else as an
    image. A number is a stage's position, and a variable there stops the build. A tag that lacks a value names no
    runtime, while one an argument's default fills does."""
    stages = [{"line": 2, "base": "node:24-slim", "name": "web", "commands": [
                  {"kind": "COPY", "line": 3, "from": "ghcr.io/acme/tool:1.4"},
                  {"kind": "RUN", "line": 4, "mounts": [{"type": "cache"}, {"type": "bind", "from": "golang:1.24"}]},
                  {"kind": "COPY", "line": 5, "from": "Later"}, {"kind": "COPY", "line": 6, "from": "0"},
                  {"kind": "COPY", "line": 7, "from": "redis:$TAG"}, {"kind": "COPY", "line": 8, "from": "scratch"},
                  {"kind": "COPY", "line": 9}]},
              {"line": 10, "base": "web", "base_stage": 0, "name": "later", "commands": []},
              {"line": 12, "base": "python:-slim", "unmatched": ["PY"]}]
    out = dockerfile.read(context("api/Dockerfile"), [command("api/Dockerfile")],
                          [{"returncode": 0, "stdout": json.dumps({"stages": stages}), "stderr": ""}])
    assert {(p["name"], p["declared_in"]) for p in out["facts"]["packages"]} == {
        ("node", "api/Dockerfile#L2"), ("ghcr.io/acme/tool", "api/Dockerfile#L3"), ("golang", "api/Dockerfile#L4"),
        ("python", "api/Dockerfile#L12")}
    assert out["facts"]["toolchains"] == [
        {"tool": "node", "declared_in": "api/Dockerfile", "version": "24"},
        {"tool": "go", "declared_in": "api/Dockerfile", "version": "1.24"}]
    builds = {"packages": [], "docker_builds": out["facts"]["docker_builds"]}
    assert {(name, line) for _, name, _, line, _ in service_registry.step1_packages(Path("unused"), builds)} == {
        ("node", 2), ("ghcr.io/acme/tool", 3), ("golang", 4), ("python", 12)}
    assert {(site["host"], site["line"]) for site in service_registry.image_registries(builds, ())} == {
        ("docker.io", 2), ("ghcr.io", 3), ("docker.io", 4), ("docker.io", 12)}


def test_an_image_a_build_only_copies_from_is_no_second_version_of_a_runtime_its_bases_give():
    """The rule of a fast scan (`test_an_image_that_a_build_only_copies_from_is_no_second_version_of_a_runtime`), also where
    another build of the same file gives the base, and where the tag of the base has no value."""
    def stages(base):
        return [{"line": 2, "base": base, "commands": [{"kind": "COPY", "line": 3, "from": "node:16"},
                                                       {"kind": "COPY", "line": 4, "from": "golang:1.24"}]},
                {"line": 6, "base": "python:-slim", "unmatched": ["PY"], "commands": [
                    {"kind": "RUN", "line": 7, "mounts": [{"type": "bind", "from": "python:3.9"}]}]}]
    ctx = context("compose.yaml", "Dockerfile")
    out = dockerfile.read(ctx, dockerfile.commands(ctx)[:1], [
        {"returncode": 0, "stderr": "", "stdout": json.dumps({"builds": [
            {"service": name, "dockerfile": "Dockerfile", "context": ".", "args": {}, "target": "", "stages": stages(base)}
            for name, base in (("tools", "alpine:3.20"), ("web", "node:22.1.0"))]})}])
    assert {(tool["tool"], tool["version"]) for tool in out["facts"]["toolchains"]} == {("node", "22.1.0"), ("go", "1.24")}
    assert {image["name"] for image in out["facts"]["packages"]} == {"alpine", "golang", "node", "python"}


def test_unrendered_template_dockerfile_and_compose_paths_are_skipped():
    """Unrendered Cookiecutter/Jinja template directories (`{{cookiecutter.project_name}}`) are not runnable
    Dockerfiles or Compose files and must produce no build or compose commands."""
    from daodan.core.premap import compose

    files = [
        "fastapi_forge/template/{{cookiecutter.project_name}}/Dockerfile",
        "fastapi_forge/template/{{cookiecutter.project_name}}/docker-compose.yaml",
        "fastapi_forge/template/{{cookiecutter.project_name}}/compose.dev.yaml",
        "fastapi_forge/template/{{cookiecutter.project_name}}/.env.example",
        "templates/{% if docker %}svc{% endif %}/Dockerfile",
        "app/Dockerfile",
    ]
    ctx = SimpleNamespace(inventory=SimpleNamespace(files=files, text=lambda _rel: ""), stated={})
    df_cmds = dockerfile.commands(ctx)
    assert [c["argv"] for c in df_cmds] == [["daodan-dockerfile", "app/Dockerfile", "{}"]]
    assert compose.commands(ctx) is None
