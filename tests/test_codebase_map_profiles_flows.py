"""Profile-scoped flow variants, divergence anchoring, .daodan round-trip, and order-invariant views (`T2.F.4`)."""
from __future__ import annotations

import json
import subprocess
from contextlib import closing
from pathlib import Path

import pytest

from daodan.core import (
    app as launcher,
    app_view,
    flows,
    mcp_service,
    premap,
    profile_flows,
    project_file,
    project_rows,
    visual,
)
from daodan.core.premap import profiles as premap_profiles


def _git_commit(project: Path) -> None:
    for cmd in (
        ["git", "init", "-q"],
        ["git", "add", "-A"],
        ["git", "-c", "user.name=test", "-c", "user.email=test@example.com", "commit", "-qm", "fixture"],
    ):
        subprocess.run(cmd, cwd=project, check=True, capture_output=True)


def _write_files(root: Path, mapping: dict[str, str]) -> None:
    for rel, content in mapping.items():
        target = root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")


def _build_bank_of_anthos_style_run(tmp_path: Path, *, extra_client: str = "") -> tuple[Path, Path, Path, dict[str, int]]:
    """Build a minimal multi-service repository mirroring `map-model.md`, «Following a flow across groups»
    (Kubernetes standard vs monolith)."""
    project = tmp_path / "bank-style"
    project.mkdir()

    std_config = "\n".join([
        "apiVersion: v1",
        "kind: ConfigMap",
        "metadata:",
        "  name: service-api-config",
        "data:",
        '  TRANSACTIONS_API_ADDR: "ledgerwriter:8080"',
        '  BALANCES_API_ADDR: "balancereader:8080"',
        '  HISTORY_API_ADDR: "transactionhistory:8080"',
        "---",
        "apiVersion: apps/v1",
        "kind: Deployment",
        "metadata:",
        "  name: frontend",
        "---",
        "apiVersion: apps/v1",
        "kind: Deployment",
        "metadata:",
        "  name: ledgerwriter",
        "---",
        "apiVersion: apps/v1",
        "kind: Deployment",
        "metadata:",
        "  name: balancereader",
        "",
    ])
    mono_config = "\n".join([
        "apiVersion: v1",
        "kind: ConfigMap",
        "metadata:",
        "  name: service-api-config",
        "data:",
        '  TRANSACTIONS_API_ADDR: "ledgermonolith-service.c.[PROJECT_ID].internal:8080"',
        '  BALANCES_API_ADDR: "ledgermonolith-service.c.[PROJECT_ID].internal:8080"',
        '  HISTORY_API_ADDR: "ledgermonolith-service.c.[PROJECT_ID].internal:8080"',
        "---",
        "apiVersion: apps/v1",
        "kind: Deployment",
        "metadata:",
        "  name: ledgermonolith",
        "",
    ])

    files = {
        "kubernetes-manifests/config.yaml": std_config,
        "src/ledgermonolith/config.yaml": mono_config,
        "src/frontend/frontend.py": (
            "import os\n"
            'TX_ADDR = os.environ.get("TRANSACTIONS_API_ADDR")\n'
            'BAL_ADDR = os.environ.get("BALANCES_API_ADDR")\n'
            "\n"
            "def payment(amount):\n"
            '    return http.post("/transactions", amount)\n' + extra_client
        ),
        "src/ledger/ledgerwriter/ledgerwriter.py": (
            "import os\n"
            'BAL_ADDR = os.environ.get("BALANCES_API_ADDR")\n'
            "\n"
            '@route("POST", "/transactions")\n'
            "def add_transaction(tx):\n"
            '    bal = http.get("/balances/123")\n'
            "    return bal\n"
        ),
        "src/ledger/balancereader/balancereader.py": (
            '@route("GET", "/balances/{account_id}")\n'
            "def get_balance(account_id):\n"
            "    return 100\n"
        ),
        "src/ledgermonolith/ledgermonolith.py": (
            "def read_local_cache(account_id):\n"
            "    return 100\n"
            "\n"
            '@route("POST", "/transactions")\n'
            "def add_transaction(tx):\n"
            "    return read_local_cache(tx)\n"
            "\n"
            '@route("GET", "/balances/{account_id}")\n'
            "def get_balance(account_id):\n"
            "    return read_local_cache(account_id)\n"
        ),
        "codebase-modules.json": json.dumps({
            "schema": "daodan/declared-modules/v1",
            "modules": [
                {"name": "frontend", "kind": "component", "location": "internal",
                 "responsibility": "Web frontend", "members": ["src/frontend/frontend.py"],
                 "evidence": ["src/frontend/frontend.py"]},
                {"name": "ledgerwriter", "kind": "component", "location": "internal",
                 "responsibility": "Writes transactions",
                 "members": ["src/ledger/ledgerwriter/ledgerwriter.py"],
                 "evidence": ["src/ledger/ledgerwriter/ledgerwriter.py"]},
                {"name": "balancereader", "kind": "component", "location": "internal",
                 "responsibility": "Reads balances",
                 "members": ["src/ledger/balancereader/balancereader.py"],
                 "evidence": ["src/ledger/balancereader/balancereader.py"]},
                {"name": "ledgermonolith", "kind": "component", "location": "internal",
                 "responsibility": "Monolithic ledger with local cache",
                 "members": ["src/ledgermonolith/ledgermonolith.py"],
                 "evidence": ["src/ledgermonolith/ledgermonolith.py"]},
            ],
        }),
    }
    _write_files(project, files)
    _git_commit(project)

    service = mcp_service.MapService(project)
    service.create_run(".", "r1", engine=False)
    run_dir = service.root / "runs" / "r1"
    manifest = run_dir / "snapshot" / "manifest.sqlite"

    # Run premap reader for multi-directory ConfigMap profiles (no container needed for reader-rank source).
    premap.write(manifest, sources=[premap_profiles.FILES_READER])

    rules = {
        "schema": flows.RULES_SCHEMA,
        "rules": [
            {"link": "ingresso", "written": "http.post", "in": ["src/frontend"], "entry": "azione"},
            {"link": "rotta", "written": "http.post", "route": {"service": "ledger", "method": "POST", "path": "arg0"}},
            {"link": "rotta", "written": "http.get", "route": {"service": "ledger", "method": "GET", "path": "arg0"}},
            {"link": "offre", "written": "route", "decorates": True,
             "route": {"service": "ledger", "method": "arg0", "path": "arg1"}},
        ],
    }
    manifest.with_name("flow-rules.json").write_text(json.dumps(rules), encoding="utf-8")

    lines = {
        "std_tx": 6,
        "std_bal": 7,
        "mono_tx": 6,
        "mono_bal": 7,
        "frontend_call": 6,
    }
    return project, run_dir, manifest, lines


def test_multiple_profile_edges_never_mask_a_missing_route(tmp_path):
    extra = '\ndef missing(value):\n    return http.post("/no-handler", value)\n'
    _, _, manifest, _ = _build_bank_of_anthos_style_run(tmp_path, extra_client=extra)
    links = flows.cached_links(manifest, flows.load_rules(manifest.with_name("flow-rules.json")))
    assert len([e for e in links["edges"] if e.get("route")]) == 4
    assert (links["routes"]["called"], links["routes"]["linked"]) == (3, 2)
    missing, = [gap for gap in links["gaps"] if "/no-handler" in gap["reason"]]
    assert missing["kind"] == "unmatched_route" and missing["remedy"]
    assert missing["key"][-1] == "/no-handler"


@pytest.mark.usefixtures("secretlint_token")
def test_payment_to_contact_diverges_between_standard_and_monolith_profiles(tmp_path):
    """Acceptance test (`map-model.md`, «Following a flow across groups»): same commit, Kubernetes standard vs
    monolith profiles diverge cleanly."""
    project, run_dir, manifest, lines = _build_bank_of_anthos_style_run(tmp_path)

    # 1. Premap recorded both profiles with exact ConfigMap line numbers.
    recorded = json.loads(premap.path(manifest).read_text(encoding="utf-8"))
    by_prof = {row["profile"]: row for row in recorded["profiles"]}
    assert set(by_prof) == {"kubernetes-manifests", "ledgermonolith"}
    assert by_prof["kubernetes-manifests"]["config"]["config_lines"]["service-api-config.TRANSACTIONS_API_ADDR"] == (
        f"kubernetes-manifests/config.yaml:{lines['std_tx']}"
    )
    assert by_prof["ledgermonolith"]["config"]["config_lines"]["service-api-config.TRANSACTIONS_API_ADDR"] == (
        f"src/ledgermonolith/config.yaml:{lines['mono_tx']}"
    )

    # 2. Envelope validates cleanly and exposes profiles, variants, and divergences with `declared` grade.
    envelope = visual.build_envelope(run_dir)
    visual.validate_envelope(envelope)
    assert [p["profile"] for p in envelope["profiles"]] == ["kubernetes-manifests", "ledgermonolith"]

    payment_flow = next(fl for fl in envelope["flows"] if fl["entry"] == "symbol:src/frontend/frontend.py::payment")
    assert [v["profile"] for v in payment_flow["variants"]] == ["kubernetes-manifests", "ledgermonolith"]

    # Standard Kubernetes profile: frontend -> ledgerwriter -> balancereader (never ledgermonolith).
    std_flow = app_view.flow(envelope, payment_flow["ref"], profile="kubernetes-manifests")
    assert std_flow["profile"] == "kubernetes-manifests"
    assert [(s["relation"]["source"], s["relation"]["target"]) for s in std_flow["steps"]] == [
        ("symbol:src/frontend/frontend.py::payment", "symbol:src/ledger/ledgerwriter/ledgerwriter.py::add_transaction"),
        ("symbol:src/ledger/ledgerwriter/ledgerwriter.py::add_transaction",
         "symbol:src/ledger/balancereader/balancereader.py::get_balance"),
    ]
    assert all(s["relation"]["confidence"] == "declared" for s in std_flow["steps"])
    assert all(s["profile"] == "kubernetes-manifests" for s in std_flow["steps"])
    assert std_flow["steps"][0]["proof"] == [
        {"path": "src/frontend/frontend.py", "line": lines["frontend_call"]},
        {"path": "kubernetes-manifests/config.yaml", "line": lines["std_tx"]},
    ]
    assert std_flow["steps"][1]["proof"][1] == {"path": "kubernetes-manifests/config.yaml", "line": lines["std_bal"]}

    # Monolithic profile: frontend -> ledgermonolith -> read_local_cache (never ledgerwriter/balancereader).
    mono_flow = app_view.flow(envelope, payment_flow["ref"], profile="ledgermonolith")
    assert mono_flow["profile"] == "ledgermonolith"
    assert [(s["relation"]["source"], s["relation"]["target"]) for s in mono_flow["steps"]] == [
        ("symbol:src/frontend/frontend.py::payment", "symbol:src/ledgermonolith/ledgermonolith.py::add_transaction"),
        ("symbol:src/ledgermonolith/ledgermonolith.py::add_transaction",
         "symbol:src/ledgermonolith/ledgermonolith.py::read_local_cache"),
    ]
    assert mono_flow["steps"][0]["relation"]["confidence"] == "declared"
    assert mono_flow["steps"][0]["profile"] == "ledgermonolith"
    assert mono_flow["steps"][0]["proof"] == [
        {"path": "src/frontend/frontend.py", "line": lines["frontend_call"]},
        {"path": "src/ledgermonolith/config.yaml", "line": lines["mono_tx"]},
    ]
    # Direct intra-service call to local cache has no profile restriction (common to any path reaching it).
    assert "profile" not in mono_flow["steps"][1]

    # All-profiles flow exposes divergence pointing to BOTH code and config sites without promoting grade.
    all_flow = app_view.flow(envelope, payment_flow["ref"])
    assert len(all_flow["divergences"]) == 1
    div = all_flow["divergences"][0]
    assert div["node"] == "symbol:src/frontend/frontend.py::payment"
    assert div["site"] == f"src/frontend/frontend.py:{lines['frontend_call']}"
    branches = {b["profile"]: b for b in div["branches"]}
    assert branches["kubernetes-manifests"]["config_site"] == f"kubernetes-manifests/config.yaml:{lines['std_tx']}"
    assert branches["ledgermonolith"]["config_site"] == f"src/ledgermonolith/config.yaml:{lines['mono_tx']}"
    assert all(b["grade"] == "declared" for b in branches.values())

    # Graph view shows all profiles by default, and filters cleanly when `profile` is selected.
    view_all = app_view.view(envelope)
    assert view_all["profiles"] == ["kubernetes-manifests", "ledgermonolith"]
    declared_edges = [e for e in view_all["edges"] if e["status"] == "declared"]
    assert {(e["source"], e["target"], e.get("profile")) for e in declared_edges} == {
        ("component:frontend", "component:ledgerwriter", "kubernetes-manifests"),
        ("component:ledgerwriter", "component:balancereader", "kubernetes-manifests"),
        ("component:frontend", "component:ledgermonolith", "ledgermonolith"),
        ("component:ledgerwriter", "component:ledgermonolith", "ledgermonolith"),
    }

    view_std = app_view.view(envelope, profile="kubernetes-manifests")
    assert {(e["source"], e["target"], e["status"]) for e in view_std["edges"]} == {
        ("component:frontend", "component:ledgerwriter", "declared"),
        ("component:ledgerwriter", "component:balancereader", "declared"),
    }

    view_mono = app_view.view(envelope, profile="ledgermonolith")
    assert ("component:frontend", "component:ledgermonolith", "declared") in {
        (e["source"], e["target"], e["status"]) for e in view_mono["edges"]
    }
    assert all(e["target"] != "component:ledgerwriter" for e in view_mono["edges"])

    # App HTTP handler honors `profile` query parameter on `/api/app/graph` and `/api/app/flow`.
    app = launcher.App(tmp_path / "app-work", environment={})
    app.service = mcp_service.MapService(project)
    app.context = {"run_id": "r1", "path": str(project)}
    api_graph = app.graph({"profile": "kubernetes-manifests"})
    api_flow = app.flow({"id": payment_flow["ref"], "profile": "ledgermonolith"})
    assert api_graph["profile"] == "kubernetes-manifests"
    assert all(e.get("profile") in (None, "kubernetes-manifests") for e in api_graph["edges"])
    assert api_flow["profile"] == "ledgermonolith"
    assert api_flow["steps"][0]["relation"]["target"] == "symbol:src/ledgermonolith/ledgermonolith.py::add_transaction"


@pytest.mark.usefixtures("secretlint_token")
def test_profile_variants_and_edges_round_trip_through_project_file(tmp_path):
    """`.daodan` SQLite persists `edges.profile` and `variants.profile`, enforces integrity, and round-trips cleanly."""
    _project, run_dir, manifest, lines = _build_bank_of_anthos_style_run(tmp_path)
    envelope = visual.build_envelope(run_dir, symbols=False)
    hashes = project_rows.inventory(manifest)
    rows = project_rows.from_envelope(envelope, hashes)

    db_path = tmp_path / "project.daodan"
    project_file.create(
        db_path,
        name="bank-style",
        source=project_rows.source(manifest),
        analysis={"daodan_version": "test", "config": {}},
        rows=project_rows.assign(rows, {}),
        author="daodan",
    )

    with closing(project_file.open_project(db_path, write=True)) as db:
        # SQLite variants & edges carry exact profile columns and pass `project_file.check`.
        project_file.check(db, project_file.head(db))
        variant_profiles = sorted(
            row[0] for row in db.execute("SELECT profile FROM variants WHERE profile IS NOT NULL")
        )
        assert "kubernetes-manifests" in variant_profiles
        assert "ledgermonolith" in variant_profiles
        common_edges = db.execute("SELECT COUNT(*) FROM edges WHERE profile IS NULL").fetchone()[0]
        profile_edges = db.execute("SELECT COUNT(*) FROM edges WHERE profile IS NOT NULL").fetchone()[0]
        assert common_edges > 0 and profile_edges > 0

        rebuilt = project_rows.to_envelope(db)
        visual.validate_envelope(rebuilt)

        # Re-analysis on identical rows reconciles cleanly with zero conflicts.
        rev2 = project_file.analyse(
            db,
            rows=project_rows.from_envelope(envelope, hashes),
            hashes=hashes,
            source=project_rows.source(manifest),
            analysis={"daodan_version": "test", "config": {}},
            author="daodan",
            summary="reanalyse",
        )
        assert rev2 == 2
        assert project_file.conflicts(db, rev2) == []

    payment_flow = next(fl for fl in rebuilt["flows"] if fl["entry"] == "symbol:src/frontend/frontend.py::payment")
    assert [v["profile"] for v in payment_flow["variants"]] == ["kubernetes-manifests", "ledgermonolith"]
    std_flow = app_view.flow(rebuilt, payment_flow["ref"], profile="kubernetes-manifests")
    mono_flow = app_view.flow(rebuilt, payment_flow["ref"], profile="ledgermonolith")
    assert std_flow["steps"][0]["relation"]["confidence"] == "declared"
    assert std_flow["steps"][0]["proof"][1] == {"path": "kubernetes-manifests/config.yaml", "line": lines["std_tx"]}
    assert mono_flow["steps"][0]["relation"]["confidence"] == "declared"
    assert mono_flow["steps"][0]["proof"][1] == {"path": "src/ledgermonolith/config.yaml", "line": lines["mono_tx"]}
    assert "profile" not in mono_flow["steps"][1]


def test_compose_exclusive_unit_scopes_edges_to_active_profile(tmp_path):
    """In a full-stack Compose tool, edges touching a unit active only in `--profile seed` carry `profile='seed'`."""
    project = tmp_path / "compose-app"
    project.mkdir()
    _write_files(project, {
        "docker-compose.yml": (
            "services:\n"
            "  db:\n"
            "    image: postgres:16\n"
            "  web:\n"
            "    build: ./web\n"
            "  seed:\n"
            "    build: ./seed\n"
            "    profiles: [seed]\n"
        ),
        "web/app.py": (
            "def list_users():\n"
            '    return db.read("users")\n'
        ),
        "seed/loader.py": (
            "def run_seed():\n"
            '    return db.write("users")\n'
        ),
        "codebase-modules.json": json.dumps({
            "schema": "daodan/declared-modules/v1",
            "modules": [
                {"name": "web", "kind": "component", "location": "internal",
                 "responsibility": "Web app", "members": ["web/app.py"], "evidence": ["web/app.py"]},
                {"name": "seed", "kind": "component", "location": "internal",
                 "responsibility": "One-shot seeder", "members": ["seed/loader.py"], "evidence": ["seed/loader.py"]},
            ],
        }),
    })
    _git_commit(project)

    service = mcp_service.MapService(project)
    service.create_run(".", "r1", engine=False)
    run_dir = service.root / "runs" / "r1"
    manifest = run_dir / "snapshot" / "manifest.sqlite"

    def stub_compose_runner(cmds):
        out = []
        for cmd in cmds:
            if cmd["tool"] == "compose":
                argv = cmd["argv"]
                if "--profile" in argv and argv[argv.index("--profile") + 1] == "seed":
                    payload = {"services": {"db": {"image": "postgres:16"}, "web": {"build": {"context": "./web"}},
                                            "seed": {"build": {"context": "./seed"}, "profiles": ["seed"]}}}
                else:
                    payload = {"services": {"db": {"image": "postgres:16"}, "web": {"build": {"context": "./web"}}}}
                out.append({"returncode": 0, "stdout": json.dumps(payload), "stderr": "", "root": str(project)})
            else:
                out.append({"returncode": 1, "stdout": "", "stderr": "stub", "root": str(project)})
        return out

    visual.settle(run_dir)  # materialize stack.json so premap.write uses the same chosen sources
    premap.write(manifest, runner=stub_compose_runner)

    rules = {
        "schema": flows.RULES_SCHEMA,
        "rules": [
            {"link": "ingresso", "written": "db.write", "in": ["seed"], "entry": "cli"},
            {"link": "ingresso", "written": "db.read", "in": ["web"], "entry": "rotta"},
            {"link": "scrive", "written": "db.write", "store": "db", "key": "arg0"},
            {"link": "legge", "written": "db.read", "store": "db", "key": "arg0"},
        ],
    }
    manifest.with_name("flow-rules.json").write_text(json.dumps(rules), encoding="utf-8")

    envelope = visual.build_envelope(run_dir)
    visual.validate_envelope(envelope)
    view_default = app_view.view(envelope, profile="default")
    view_seed = app_view.view(envelope, profile="seed")
    view_all = app_view.view(envelope)

    assert view_default["edges"] == []
    assert any(e["source"] == "component:web" and e["target"] == "component:seed" and e.get("profile") == "seed"
               for e in view_seed["edges"])
    assert any(e.get("profile") == "seed" for e in view_all["edges"])


@pytest.mark.parametrize("mode", ["highlight", "hide"])
@pytest.mark.usefixtures("secretlint_token")
def test_profile_view_is_order_invariant_under_open_and_nature_filter(tmp_path, mode):
    """Acceptance criteria (`map-model.md`, «Depth: opening and closing»): reversing groups/natures
    yields identical view, grades, and evidence."""
    _project, run_dir, _manifest, _lines = _build_bank_of_anthos_style_run(tmp_path)
    envelope = visual.build_envelope(run_dir)

    for prof in (None, "kubernetes-manifests", "ledgermonolith"):
        first = app_view.view(
            envelope,
            groups=("component:frontend", "component:ledgerwriter"),
            natures=["codice", "fisico"],
            mode=mode,
            profile=prof,
        )
        second = app_view.view(
            envelope,
            groups=("component:ledgerwriter", "component:frontend"),
            natures=["fisico", "codice"],
            mode=mode,
            profile=prof,
        )
        assert first == second

    with pytest.raises(ValueError, match="profile"):
        app_view.view(envelope, profile="  ")
    with pytest.raises(ValueError, match="profile"):
        app_view.flow(envelope, envelope["flows"][0]["ref"], profile="")


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("ledgerwriter:8080", "ledgerwriter"),
        ("ledgermonolith-service.c.[PROJECT_ID].internal:8080", "ledgermonolith-service"),
        ("http://balancereader:8080/balances", "balancereader"),
        ("https://user@api-svc.prod.local:443/v1?x=1", "api-svc"),
        ("", None),
        ("has space:8080", None),
        ("[::1]:8080", None),
    ],
    ids=["host-port", "k8s-placeholder", "http-url", "userinfo-https", "empty", "whitespace", "ipv6-bracket"],
)
def test_host_label_parsing_handles_addresses_and_templates(raw, expected):
    assert profile_flows.host_label(raw) == expected


def test_a_profiles_deployment_ties_artifacts_and_workloads_to_the_module_that_builds_their_image():
    modules = [{"id": "m-front", "files": ["src/frontend/Dockerfile", "src/frontend/app.py"]},
               {"id": "m-api", "files": ["src/api/main.go", "src/api/go.mod"]},
               {"id": "m-docs", "files": ["docs/index.md"]}]
    ref_of = {"m-front": "module:frontend", "m-api": "module:api"}
    row = {"profile": "dev", "tool": "skaffold", "declared_in": "skaffold.yaml", "units": ["frontend", "api", "db"],
           "config": {
               "images": {"frontend": ["us-docker.pkg.dev/p/r/frontend:v1@sha256:abc"], "api": ["api"],
                          "db": ["postgres:16"]},
               "ports": {"frontend": [8080], "db": [5432]},
               "service_ports": {"frontend": [{"port": 80, "target": "8080"}]},
               "service_targets": {"frontend": ["frontend"], "db": ["db"]},
               "artifacts": [{"image": "frontend", "context": "src/frontend", "dockerfile": "src/frontend/Dockerfile"},
                             {"image": "api", "context": "src/api", "dockerfile": "src/api/Dockerfile"},
                             {"image": "docs", "context": "docs", "dockerfile": "docs/Dockerfile"},
                             {"image": "jib", "context": "."}]}}
    assert profile_flows.image_name("us-docker.pkg.dev/p/r/frontend:v1@sha256:abc") == "frontend"
    assert profile_flows.image_name("localhost:5000/api") == "api"
    got = profile_flows.deployment(row, modules, ref_of)
    assert got["artifacts"] == [
        {"image": "frontend", "context": "src/frontend", "dockerfile": "src/frontend/Dockerfile",
         "module": "module:frontend"},
        {"image": "api", "context": "src/api", "dockerfile": "src/api/Dockerfile", "module": "module:api"},
        {"image": "docs", "context": "docs", "dockerfile": "docs/Dockerfile"},  # its module has no ref
        {"image": "jib", "context": "."}]  # the whole project builds it: no one module
    assert got["workloads"] == [
        {"name": "api", "images": ["api"], "ports": [], "module": "module:api"},
        {"name": "db", "images": ["postgres:16"], "ports": [5432]},
        {"name": "frontend", "images": ["us-docker.pkg.dev/p/r/frontend:v1@sha256:abc"], "ports": [8080],
         "module": "module:frontend"}]
    assert got["services"] == [{"name": "db", "ports": [], "targets": ["db"]},
                               {"name": "frontend", "ports": [{"port": 80, "target": "8080"}],
                                "targets": ["frontend"]}]
    assert profile_flows.deployment({"config": {}}, modules, ref_of) == {}
    envelope = {"profiles": [{"profile": "dev", "tool": "skaffold", "declared_in": "skaffold.yaml", "units": ["api"],
                              **got},
                             {"profile": "dev", "tool": "kubernetes", "declared_in": "k8s", "units": ["api"]},
                             {"profile": "prod", "tool": "helm", "declared_in": "Chart.yaml", **got}]}
    assert app_view._deployments(envelope, "dev") == [{"tool": "skaffold", "declared_in": "skaffold.yaml", **got}]
    assert app_view._deployments(envelope, "staging") == []
