"""The preparation's dependency restores: each package manager's own command, run in Daodan's container.

The answers are in `tests/fixtures/premap/restore/<manager>.json`, recorded once in a real container from the
projects beside them (`tests/fixtures/premap/restore/<manager>/`): `good` restores, `bad` names a package no
registry has.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]

from daodan.core import preparation  # noqa: E402

ANSWERS = Path(__file__).with_name("fixtures") / "premap" / "restore"
LOCK = {"lockfileVersion": 3, "packages": {}}  # a readable npm lock that selects no public release


def recorded(manager):
    stored = json.loads((ANSWERS / f"{manager}.json").read_text(encoding="utf-8"))
    assert stored["line"] == preparation.restore(manager, ["good", "bad"]), "the recorded line is not the current one"
    assert all(stored["versions"].values()), "the recording names no version of what ran it"
    return stored["result"]


def test_gradle_resolves_every_configuration_and_a_package_no_registry_has_is_a_gap():
    gaps = preparation.restore_gaps(recorded("gradle")["stderr"])
    assert [(g["kind"], g["manager"], g["path"]) for g in gaps] == [("restore_failed", "gradle", "bad")]
    assert "org.example.missing:nothing:9.9.9" in gaps[0]["detail"]


def test_maven_goes_offline_and_a_package_no_registry_has_is_a_gap():
    gaps = preparation.restore_gaps(recorded("maven")["stderr"])
    assert [(g["kind"], g["manager"], g["path"]) for g in gaps] == [("restore_failed", "maven", "bad")]
    assert "org.example.missing:nothing" in gaps[0]["detail"]


def test_a_restore_runs_where_the_build_starts_and_its_hosts_are_declared_once():
    files = ["settings.gradle", "app/build.gradle", "lib/build.gradle", "tools/x/build.gradle.kts", "pom.xml",
             "core/pom.xml", "other/pom.xml"]
    assert preparation.restores(files) == {"gradle": ["."], "maven": ["."]}
    assert preparation.restores(["a/pom.xml", "b/pom.xml", "b/c/pom.xml"]) == {"maven": ["a", "b"]}
    assert set(preparation.RESTORES["gradle"]["hosts"]) >= {"plugins.gradle.org", "services.gradle.org"}


def test_the_jvm_restore_covers_the_build_files_the_snapshot_perimeter_walks(tmp_path):
    """A Gradle build with a pom.xml in a folder Git ignores (`vendor/`, fetched by a script): the copy does not hold
    it, so no Maven restore runs there and fails as `restore_failed`."""
    import subprocess
    from daodan.core.preparation import jvm

    git = shutil.which("git")
    if not git:
        pytest.skip("git decides what the copy holds")
    for rel, text in {"settings.gradle": "rootProject.name = 'shop'\n", "app/build.gradle": "plugins { id 'java' }\n",
                      "vendor/lib/pom.xml": "<project/>\n", ".gitignore": "vendor/\n"}.items():
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / rel).write_text(text, encoding="utf-8")
    for args in (["init", "-q"], ["add", "."]):
        subprocess.run([git, "-C", str(tmp_path), *args], check=True, capture_output=True)
    assert jvm.restore_lines(tmp_path) == preparation.restore_line(jvm.RESTORES, "gradle", ["."]) + "\n"


def test_a_wrapper_the_properties_grammar_reads_gives_its_own_build_tool(tmp_path):
    """`distributionUrl https\\://...` (white space as the separator) and `https\\u003a//...` are what Gradle's wrapper
    reads with `java.util.Properties`: the build tool is the wrapper's Gradle, not Daodan's default. An entry the
    grammar does not read (an unclosed `${`, a final `\\`, which `load` reads as text) leaves the others standing."""
    from daodan.core import container
    from daodan.core.preparation import jvm

    url = "https://services.gradle.org/distributions/gradle-7.6-bin.zip"
    (tmp_path / "settings.gradle").write_text("rootProject.name = 'shop'\n", encoding="utf-8")
    wrapper = tmp_path / "gradle/wrapper/gradle-wrapper.properties"
    wrapper.parent.mkdir(parents=True)
    for text in ("distributionUrl https\\://services.gradle.org/distributions/gradle-7.6-bin.zip\n",
                 "distributionUrl=https\\u003a//services.gradle.org/distributions/gradle-7.6-bin.zip\n",
                 "distributionUrl=https\\://services.gradle.org/distributions/gradle-7.6-bin.zip\nmirror=${\nlast=\\"):
        wrapper.write_text(text, encoding="utf-8")
        assert jvm.wanted(tmp_path) == [("gradle", url, None, "gradle/wrapper/gradle-wrapper.properties")]
    for text, said in (("distributionUrl=\\u12\x00\x01", "syntax error: line 1"),  # no Gradle default for them
                       ("distributionUrl=https\\u12://x\n", r"malformed \\uxxxx escape")):
        wrapper.write_text(text, encoding="utf-8")
        with pytest.raises(container.Gap, match=r"gradle wrapper \(gradle/wrapper/gradle-wrapper\.properties\) could "
                                                f"not be read: {said}$"):
            jvm.wanted(tmp_path)
        assert jvm.registries(tmp_path) == jvm.READ_ONLY + jvm.PLUGIN_PORTAL  # the build files say Gradle


def test_a_nested_folder_with_npm_s_own_lockfile_is_a_restore_of_its_own():
    """A root with independent apps below, each with its own manifest and lockfile (no workspaces): every one is
    restored, whichever of npm's two lockfile names it has."""
    for lock in ("package-lock.json", "npm-shrinkwrap.json"):
        files = ["package.json", "package-lock.json", "admin-app/package.json", f"admin-app/{lock}",
                 "scripts/docs/package.json", f"scripts/docs/{lock}"]
        assert preparation.restores(files) == {"npm": [".", "admin-app", "scripts/docs"]}
        assert preparation.node_restores(files) == [("npm", [".", "admin-app", "scripts/docs"], False)]


def test_a_nested_folder_with_a_pnpm_or_yarn_lockfile_is_a_restore_of_its_own_with_that_manager():
    files = ["package.json", "package-lock.json", "web/package.json", "web/pnpm-lock.yaml"]
    assert preparation.restores(files) == {"npm": ["."], "pnpm": ["web"]}
    assert preparation.restores([*files[:3], "web/yarn.lock"]) == {"npm": ["."], "yarn": ["web"]}


def test_a_workspace_member_is_restored_from_the_root_only_beside_a_nested_project_with_a_lockfile():
    manifests = {"package.json": {"name": "root", "workspaces": ["packages/*"]}, "package-lock.json": LOCK,
                 "packages/ui/package.json": {"name": "ui", "dependencies": {"ms": "2.1.3"}},
                 "admin/package.json": {"name": "admin", "dependencies": {"ms": "2.1.3"}}, "admin/package-lock.json": LOCK}
    plan = preparation.node_prepare(list(manifests), lambda rel: json.dumps(manifests[rel]))
    assert plan["restores"] == {"npm": [".", "admin"]} and plan["gaps"] == []


def test_a_member_a_workspace_names_is_restored_by_the_root_only_even_with_a_lockfile_of_its_own():
    """A leftover `package-lock.json` in a member: the folder above names it, so the root installs it."""
    manifests = {"package.json": {"name": "root", "workspaces": ["packages/*"]}, "package-lock.json": LOCK,
                 "packages/ui/package.json": {"name": "ui", "dependencies": {"ms": "2.1.3"}},
                 "packages/ui/package-lock.json": LOCK,
                 "admin/package.json": {"name": "admin", "dependencies": {"ms": "2.1.3"}}, "admin/package-lock.json": LOCK}
    plan = preparation.node_prepare(list(manifests), lambda rel: json.dumps(manifests[rel]))
    assert plan["restores"] == {"npm": [".", "admin"]} and plan["gaps"] == []


def prepared(manifests: dict) -> dict:
    return preparation.node_prepare(list(manifests), lambda rel: manifests[rel] if isinstance(manifests[rel], str)
                                    else json.dumps(manifests[rel]))


UI = {"packages/ui/package.json": {"name": "ui", "dependencies": {"ms": "2.1.3"}}}
PNPM_PACKAGES = "packages:\n  - 'packages/*'\n"


def test_a_workspace_names_its_members_where_the_manager_that_restores_the_root_reads_them():
    """pnpm reads `pnpm-workspace.yaml` and ignores the manifest's `workspaces`; npm and Yarn read `workspaces` and
    ignore the yaml: a declaration the manager does not read installs nothing, so the member is restored on its own."""
    # an npm root and a yaml naming `packages/*`: `npm ci` at the root installs no member
    plan = prepared({"package.json": {"name": "root"}, "package-lock.json": LOCK, "pnpm-workspace.yaml": PNPM_PACKAGES,
                     **UI, "packages/ui/package-lock.json": LOCK})
    assert plan["restores"] == {"npm": [".", "packages/ui"]} and plan["gaps"] == []
    # a pnpm root and `workspaces` in the manifest only
    plan = prepared({"package.json": {"name": "root", "workspaces": ["packages/*"]}, "pnpm-lock.yaml": "",
                     **UI, "packages/ui/pnpm-lock.yaml": ""})
    assert plan["restores"] == {"pnpm": [".", "packages/ui"]} and plan["gaps"] == []
    # each manager with the declaration it reads: the root installs the member
    plan = prepared({"package.json": {"name": "root"}, "pnpm-lock.yaml": "", "pnpm-workspace.yaml": PNPM_PACKAGES,
                     **UI, "packages/ui/pnpm-lock.yaml": ""})
    assert plan["restores"] == {"pnpm": ["."]} and plan["gaps"] == []
    # a member with no lockfile, which no declaration the root's manager reads names, is a gap, not an install
    plan = prepared({"package.json": {"name": "root"}, "package-lock.json": LOCK, "pnpm-workspace.yaml": PNPM_PACKAGES, **UI})
    assert plan["restores"] == {"npm": ["."]}
    assert [(g["kind"], g["manager"], g["path"]) for g in plan["gaps"]] == [("restore_failed", "npm", "packages/ui")]
    # `workspaces` as an object: its `packages` are the patterns
    plan = prepared({"package.json": {"name": "root", "workspaces": {"packages": ["packages/*"]}}, "package-lock.json": LOCK,
                     **UI})
    assert plan["restores"] == {"npm": ["."]} and plan["gaps"] == []


def test_a_workspace_root_an_outer_workspace_installs_names_no_members_of_its_own():
    """`ui` is a member of the root, and `ui` itself declares `examples/*`: the root's install does not read that, so
    `demo`, with a lockfile of its own, is restored on its own, from the outermost folder inward."""
    plan = prepared({"package.json": {"name": "root", "workspaces": ["packages/*"]}, "package-lock.json": LOCK,
                     "packages/ui/package.json": {"name": "ui", "workspaces": ["examples/*"],
                                                  "dependencies": {"ms": "2.1.3"}},
                     "packages/ui/package-lock.json": LOCK,
                     "packages/ui/examples/demo/package.json": {"name": "demo", "dependencies": {"ms": "2.1.3"}},
                     "packages/ui/examples/demo/package-lock.json": LOCK})
    assert plan["restores"] == {"npm": [".", "packages/ui/examples/demo"]} and plan["gaps"] == []
    # the root's own declaration still reaches a member below a folder that is not a member itself
    plan = prepared({"package.json": {"name": "root", "workspaces": ["packages/**"]}, "package-lock.json": LOCK,
                     "packages/ui/package.json": {"name": "ui", "workspaces": ["examples/*"],
                                                  "dependencies": {"ms": "2.1.3"}},
                     "packages/ui/package-lock.json": LOCK,
                     "packages/ui/examples/demo/package.json": {"name": "demo", "dependencies": {"ms": "2.1.3"}},
                     "packages/ui/examples/demo/package-lock.json": LOCK})
    assert plan["restores"] == {"npm": ["."]} and plan["gaps"] == []


def test_a_stated_jdk_with_a_suffix_counts_at_its_number_for_the_one_a_build_asks_for():
    """`21-ea` and `21-open` are JDK 21 to both parsers of a version: the build asks for 21, the project states it."""
    from daodan.core.indexers import jvm
    for version in ("21-ea", "21-open", "21.0.2", "21"):
        stated = [{"tool": "java", "version": version, "declared_in": "build.gradle#x"}]
        assert preparation.jdk_named(21, "languageVersion=21", stated) == (stated[0], None), version
        assert jvm._major(version) == preparation.jdk_major(version) == 21
    assert [jvm._major(v) for v in ("1.8", "8", "1", "v21", "", None)] == [
        preparation.jdk_major(v) for v in ("1.8", "8", "1", "v21", "", None)] == [8, 8, 1, None, None, None]


JETBRAINS_21 = {"tool": "java", "version": "21", "vendor": "JETBRAINS",
                "declared_in": "gradle/gradle-daemon-jvm.properties#toolchainVersion"}
CATALOG = json.loads((ANSWERS.parent / "mise-java-vendors.json").read_text(encoding="utf-8"))["vendors"]


def test_a_jdk_of_a_vendor_is_installed_by_mise_under_the_vendor_s_name_with_the_hosts_it_reaches():
    got = preparation.toolchains([JETBRAINS_21])
    lines = "\n".join(got["lines"])
    assert got["gaps"] == []
    assert " install java@jetbrains-21 " in lines and "DAODAN-MISSING java@jetbrains-21" in lines
    assert {"mise-java.jdx.dev", "cache-redirector.jetbrains.com", "d2xrhe97vsfxuc.cloudfront.net"} <= set(got["hosts"])
    plain = "\n".join(preparation.toolchains([{k: v for k, v in JETBRAINS_21.items() if k != "vendor"}])["lines"])
    assert " install java@21 " in plain and "jetbrains" not in plain  # no vendor: mise's default, as before


def test_every_vendor_the_table_maps_is_one_mise_lists_and_every_host_its_download_reached_is_declared():
    """`tests/fixtures/premap/mise-java-vendors.json`: mise's catalog (mise-java.jdx.dev) and the hosts one JDK 21
    archive of each vendor was fetched through, redirects followed."""
    mapped = {name: row for name, row in preparation.JDK_VENDORS.items() if row["mise"]}
    assert len(mapped) == 11
    for name, row in mapped.items():
        got = preparation.toolchains([{**JETBRAINS_21, "vendor": name}])
        assert row["mise"] in CATALOG, name
        assert set(CATALOG[row["mise"]]["reached"]) <= set(got["hosts"]), name
        assert f" install java@{row['mise']}-21 " in "\n".join(got["lines"]), name


def test_a_vendor_mise_has_no_jdk_of_is_a_gap_naming_the_vendor_and_the_version_and_installs_nothing():
    for vendor in ("APPLE", "ADOPTOPENJDK", "HEWLETT_PACKARD", "vendor matching('Acme')"):
        got = preparation.toolchains([{**JETBRAINS_21, "vendor": vendor}])
        assert (got["files"], got["lines"], got["hosts"]) == ([], [], ()), vendor
        [gap] = got["gaps"]
        assert (gap["kind"], gap["tool"], gap["version"], gap["vendor"]) == ("toolchain_unavailable", "java", "21", vendor)
        assert vendor in gap["detail"] and "21" in gap["detail"]
        assert gap["path"] == JETBRAINS_21["declared_in"]


def test_the_jdk_a_build_names_with_a_vendor_is_asked_for_with_that_vendor_through_the_one_function():
    said = "languageVersion=21, vendor=JetBrains"
    item, gap = preparation.jdk_named(21, said, [], "the build", "JetBrains")  # as Gradle prints it
    assert item == {"tool": "java", "version": "21", "vendor": "JETBRAINS", "declared_in": "the build's error"}
    assert "JetBrains" in gap["detail"] and "21" in gap["detail"]
    other = {"tool": "java", "version": "21", "declared_in": "build.gradle#x"}  # states 21, of no vendor in particular
    assert preparation.jdk_named(21, said, [other], "the build", "JetBrains")[0]["vendor"] == "JETBRAINS"
    stated = {**other, "vendor": "JETBRAINS"}
    assert preparation.jdk_named(21, said, [other, stated], "the build", "JetBrains") == (stated, None)
    for words in (None, "any vendor", "any"):  # Gradle prints `vendor=any vendor` when the build names none
        assert preparation.jdk_named(21, "languageVersion=21", [], "the build", words)[0] == {
            "tool": "java", "version": "21", "declared_in": "the build's error"}, words
    unknown = preparation.jdk_named(21, said, [], "the build", "vendor matching('Acme')")[0]
    assert unknown["vendor"] == "vendor matching('Acme')"  # what Gradle printed: `toolchains` makes it a gap


def test_a_nested_package_no_workspace_names_and_no_lockfile_of_its_own_stays_a_gap_not_an_install():
    """The owner's rule is every project at any depth, but a folder with no lockfile that no workspace names is not
    restored on its own: it may be a publish manifest (js-angular's `projects/ui-kit`) or a test fixture; a Lerna
    package is its root's `lerna bootstrap`'s (below)."""
    manifests = {"package.json": {"name": "root"}, "package-lock.json": LOCK,
                 "landing/package.json": {"name": "landing", "dependencies": {"ms": "2.1.3"}}}
    plan = preparation.node_prepare(list(manifests), lambda rel: json.dumps(manifests[rel]))
    assert plan["restores"] == {"npm": ["."]}
    assert [(g["kind"], g["path"]) for g in plan["gaps"]] == [("restore_failed", "landing")]


def test_every_restore_line_reports_its_failure_and_the_run_goes_on():
    for manager in preparation.RESTORES:
        line = preparation.restore(manager, ["x"])
        assert "DAODAN-RESTORE-FAILED" in line and line.endswith("true"), manager


def test_failure_blocks_keep_their_phase_and_suppress_generation_only_for_the_same_restore():
    log = ("DAODAN-VCS-FAILED pip my app\n  fetch failed  \nDAODAN-VCS-END\n"
           "DAODAN-GENERATE-FAILED npm my app\nskip\nDAODAN-GENERATE-END\n"
           "DAODAN-RESTORE-FAILED npm my app\n  missing\n\n dependency\nDAODAN-RESTORE-END\n"
           "DAODAN-GENERATE-FAILED vite my app\nbuild failed\nDAODAN-GENERATE-END\n"
           "DAODAN-RESTORE-FAILED pip other\nincomplete\nDAODAN-VCS-END\n")
    restore, vcs = preparation.restore_gaps(log)
    assert restore == {"kind": "restore_failed", "manager": "npm", "path": "my app", "detail": "missing | dependency"}
    assert vcs["kind"] == "vcs_not_installed" and vcs["detail"].endswith("fetch failed")
    assert preparation.generation_gaps(log) == [
        {"kind": "generation_failed", "manager": "vite", "path": "my app", "detail": "build failed"}]


def test_nested_record_keeps_a_distinct_generation_failure():
    log = ("DAODAN-RESTORE-FAILED npm root\nx\n"
           "DAODAN-GENERATE-FAILED vite web\ny\nDAODAN-GENERATE-END\n"
           "z\nDAODAN-RESTORE-END\n")
    restore, generation = preparation.failure_gaps(log)
    assert [(g["manager"], g["path"]) for g in restore] == [("npm", "root")]
    assert generation == [{"kind": "generation_failed", "manager": "vite", "path": "web", "detail": "y"}]


def test_npm_installs_without_scripts_and_a_package_no_registry_has_is_a_gap():
    gaps = preparation.restore_gaps(recorded("npm")["stderr"])
    assert [(g["kind"], g["manager"], g["path"]) for g in gaps] == [("restore_failed", "npm", "bad")]
    assert "@example-missing/nothing" in gaps[0]["detail"]


def test_pnpm_installs_from_its_lockfile_and_one_out_of_date_is_a_gap():
    gaps = preparation.restore_gaps(recorded("pnpm")["stderr"])
    assert [(g["kind"], g["manager"], g["path"]) for g in gaps] == [("restore_failed", "pnpm", "bad")]
    assert "OUTDATED_LOCKFILE" in gaps[0]["detail"]


@pytest.mark.skipif(not os.environ.get("MODAL_TASK_ID"), reason="a real pnpm, on Modal (tests/modal_pytest.py)")
@pytest.mark.parametrize("pnpm", [None, "9.15.9", "10.34.9", "11.29.0", "12.23.0"])
def test_pnpm_s_restore_of_a_dependency_with_a_build_script_left_unrun_is_no_gap(tmp_path, monkeypatch, pnpm):
    """hono-open-api-starter: pnpm 11 and later end an install that leaves a dependency's build script unapproved,
    so unrun, with ERR_PNPM_IGNORED_BUILDS (`strictDepBuilds`, pnpm.io/settings/build), the packages installed; the
    `rebuild` that runs the scripts after the install without them says it from pnpm 12. The preparation's restore
    and rebuild (as `node_prepare`'s) turn that setting off, approving no build: each pnpm installs, no gap; without
    the setting, pnpm 12 and later leave a gap (`None`: the pnpm corepack takes when the project names none)."""
    import subprocess
    monkeypatch.setattr(preparation, "LOG", str(tmp_path / "restore.log"))
    node = Path(shutil.which("node")).resolve().parent  # corepack ships beside Node
    env = {**os.environ, "PATH": f"{node}:{os.environ['PATH']}", "COREPACK_ENABLE_DOWNLOAD_PROMPT": "0",
           "COREPACK_HOME": str(tmp_path / "corepack")}
    manifest = {"name": "app", "version": "1.0.0", "dependencies": {"esbuild": "0.25.12"}}  # its postinstall script
    if pnpm:
        manifest["packageManager"] = f"pnpm@{pnpm}"

    def run(line, folder):
        (tmp_path / folder).mkdir()
        (tmp_path / folder / "package.json").write_text(json.dumps(manifest), encoding="utf-8")
        locked = subprocess.run(["sh", "-c", f"cd {folder} && corepack pnpm install --lockfile-only --ignore-scripts"],
                                cwd=tmp_path, env=env, capture_output=True, text=True, timeout=300)
        assert locked.returncode == 0, locked.stdout + locked.stderr
        return subprocess.run(["sh", "-c", line], cwd=tmp_path, env=env, capture_output=True, text=True,
                              timeout=900).stderr

    line = "; ".join([preparation.restore("pnpm", ["app"]),
                      preparation.rebuild("pnpm", ["app"]).replace(f"{preparation.COREPACK_INSTALL}; ", "")])
    said = run(line, "app")
    version = subprocess.run(["sh", "-c", "cd app && corepack pnpm --version"], cwd=tmp_path, env=env,
                             capture_output=True, text=True, timeout=300).stdout.strip()
    assert (preparation.restore_gaps(said), preparation.generation_gaps(said)) == ([], []), (version, said)
    assert (tmp_path / "app" / "node_modules" / "esbuild" / "package.json").is_file()
    if int(version.split(".")[0]) >= 12:  # measured: pnpm 12's rebuild says it without the setting, 11's does not
        said = run(line.replace(" --config.strict-dep-builds=false", "").replace("'app'", "'before'"), "before")
        [gap] = preparation.generation_gaps(said)
        assert gap["path"] == "before" and "ERR_PNPM_IGNORED_BUILDS" in gap["detail"], (version, said)


@pytest.mark.skipif(not os.environ.get("MODAL_TASK_ID"), reason="a real pnpm, on Modal (tests/modal_pytest.py)")
@pytest.mark.parametrize("pnpm", ["11.15.1", "11.28.0"])
def test_pnpm_runs_a_script_on_what_the_restore_installed_without_installing_again(tmp_path, monkeypatch, pnpm):
    """paperless-ngx: from pnpm 11.5.3 to 11.28.0 `pnpm run` installs again when `CI` is not the restore's, because it
    changes a setting the restore recorded (`docs/upstream-gaps.md`). The Node restore an analysis shares runs without
    `CI` (`node_preparation._seed`), the project's commands with it (`runner.run_processes`): `verifyDepsBeforeRun:
    error` makes that second install a failure."""
    import subprocess
    monkeypatch.setattr(preparation, "LOG", str(tmp_path / "restore.log"))
    node = Path(shutil.which("node")).resolve().parent
    env = {**{key: value for key, value in os.environ.items() if key != "CI"},
           "PATH": f"{node}:{os.environ['PATH']}", "COREPACK_ENABLE_DOWNLOAD_PROMPT": "0",
           "COREPACK_HOME": str(tmp_path / "corepack")}
    (tmp_path / "app").mkdir()
    (tmp_path / "app" / "package.json").write_text(json.dumps({
        "name": "app", "version": "1.0.0", "packageManager": f"pnpm@{pnpm}", "scripts": {"start": "echo started"},
        "dependencies": {"is-number": "7.0.0"}}), encoding="utf-8")
    (tmp_path / "app" / "pnpm-workspace.yaml").write_text("verifyDepsBeforeRun: error\n", encoding="utf-8")

    def run(line, **more):
        return subprocess.run(["sh", "-c", line], cwd=tmp_path, env={**env, **more}, capture_output=True, text=True,
                              timeout=300)

    locked = run("cd app && corepack pnpm install --lockfile-only --ignore-scripts")
    assert locked.returncode == 0, locked.stdout + locked.stderr
    assert preparation.restore_gaps(run(preparation.restore("pnpm", ["app"])).stderr) == []
    started = run("cd app && corepack pnpm run start", CI="true")
    assert started.returncode == 0 and "started" in started.stdout, started.stdout + started.stderr


def _package(folder: Path, name: str, scripts: dict) -> str:
    """A package's tarball, as npm packs it (`package/` inside), in `folder`: its file name."""
    import io
    import tarfile
    data = json.dumps({"name": name, "version": "1.0.0", "scripts": scripts}).encode("utf-8")
    with tarfile.open(folder / f"{name}-1.0.0.tgz", "w:gz") as archive:
        info = tarfile.TarInfo("package/package.json")
        info.size = len(data)
        archive.addfile(info, io.BytesIO(data))
    return f"{name}-1.0.0.tgz"


@pytest.mark.skipif(not os.environ.get("MODAL_TASK_ID"), reason="a real npm, on Modal (tests/modal_pytest.py)")
def test_the_lifecycle_scripts_run_with_no_network_and_one_that_downloads_is_a_generation_gap(tmp_path, monkeypatch):
    """`T3.A.6d`: the restore installs without the lifecycle scripts; `npm rebuild` runs them after with no network
    (`unshare -rn`, as `run_in_container`'s `generate` phase runs with `--network none`). A dependency whose build
    script writes a file builds; one whose `postinstall` downloads fails, a `generation_failed` gap with its cause
    (the owner's decision c: Prisma's engines, Playwright's browsers), and its folder stays restored."""
    import subprocess
    monkeypatch.setattr(preparation, "LOG", str(tmp_path / "restore.log"))
    pkgs = tmp_path / "pkgs"
    pkgs.mkdir()
    built = _package(pkgs, "built", {"install": "node -e \"require('fs').writeFileSync('built.txt', 'ok')\""})
    fetches = _package(pkgs, "fetches", {"postinstall": (
        "node -e \"require('https').get('https://registry.npmjs.org/', () => process.exit(0))"
        ".on('error', e => { console.error('npm error download failed: ' + e.code); process.exit(1) })\"")})
    for folder, dependency in (("app", built), ("fetch", fetches)):
        (tmp_path / folder).mkdir()
        (tmp_path / folder / "package.json").write_text(json.dumps(
            {"name": folder, "version": "1.0.0", "dependencies": {dependency.split("-")[0]: f"file:../pkgs/{dependency}"}}),
            encoding="utf-8")
    restored = subprocess.run(["sh", "-c", preparation.restore("npm", ["app", "fetch"])], cwd=tmp_path,
                              capture_output=True, text=True, timeout=300)
    assert preparation.restore_gaps(restored.stderr) == [], restored.stderr
    assert not (tmp_path / "app/node_modules/built/built.txt").exists()  # no script ran in the restore
    offline = subprocess.run(["unshare", "-rn", "sh", "-c", preparation.rebuild("npm", ["app", "fetch"])],
                             cwd=tmp_path, capture_output=True, text=True, timeout=300)
    assert (tmp_path / "app/node_modules/built/built.txt").read_text(encoding="utf-8") == "ok", offline.stderr
    [gap] = preparation.generation_gaps(offline.stderr)
    assert (gap["kind"], gap["manager"], gap["path"]) == ("generation_failed", "npm", "fetch"), gap
    assert "download failed" in gap["detail"], gap
    assert (tmp_path / "fetch/node_modules/fetches/package.json").is_file()


def test_yarn_installs_from_its_lockfile_and_one_out_of_date_is_a_gap():
    gaps = preparation.restore_gaps(recorded("yarn")["stderr"])
    assert [(g["kind"], g["manager"], g["path"]) for g in gaps] == [("restore_failed", "yarn", "bad")]
    assert "lockfile" in gaps[0]["detail"].lower()


def test_lifecycle_scripts_stopped_at_the_limit_are_a_generation_gap_that_names_it(tmp_path, monkeypatch):
    """GNU timeout prints nothing when it stops the scripts: the gap says they were stopped at Daodan's limit."""
    import subprocess
    monkeypatch.setattr(preparation, "LOG", str(tmp_path / "restore.log"))
    monkeypatch.setattr(preparation.base, "LIMIT", 1)
    tools = tmp_path / "tools"
    tools.mkdir()
    (tools / "npm").write_text("#!/bin/sh\nsleep 5\n", encoding="utf-8", newline="\n")
    (tools / "npm").chmod(0o755)
    (tmp_path / "web").mkdir()
    done = subprocess.run(["sh", "-c", preparation.rebuild("npm", ["web"])], cwd=tmp_path, capture_output=True,
                          text=True, timeout=60, env={**os.environ, "PATH": f"{tools}:{os.environ['PATH']}"})
    [gap] = preparation.generation_gaps(done.stderr)
    assert (gap["kind"], gap["manager"], gap["path"]) == ("generation_failed", "npm", "web")
    assert gap["detail"].startswith("stopped after 1 s"), gap


FAKE_COREPACK = """#!/bin/sh
[ "$*" = "yarn --version" ] && { echo "$YARN"; exit 0; }
echo "corepack $*" >> "$CALLS"
"""


def test_yarn_restores_and_rebuilds_with_the_line_of_the_yarn_corepack_runs(tmp_path, monkeypatch):
    """A Yarn 2+ folder needs no `.yarnrc.yml` (its `packageManager` names it): the line follows the Yarn Corepack runs
    there, `--immutable` and `yarn rebuild` from 2, `--frozen-lockfile` and npm's rebuild for 1, which has none."""
    import subprocess
    monkeypatch.setattr(preparation, "LOG", str(tmp_path / "restore.log"))
    tools = tmp_path / "tools"
    (tools / "corepack" / "bin").mkdir(parents=True)
    for path, text in ((tools / "corepack" / "bin" / "corepack", FAKE_COREPACK),
                       (tools / "npm", '#!/bin/sh\necho "npm $*" >> "$CALLS"\n')):
        path.write_text(text, encoding="utf-8", newline="\n")
        path.chmod(0o755)
    (tmp_path / "web").mkdir()
    ran = {}
    for version in ("4.6.0", "1.22.22"):
        calls = tmp_path / f"calls-{version}"
        for line in (preparation.restore("yarn", ["web"]), preparation.rebuild("yarn", ["web"])):
            subprocess.run(["sh", "-c", line.replace(preparation.T, str(tools))], cwd=tmp_path, check=True, timeout=60,
                           env={**os.environ, "PATH": f"{tools}/corepack/bin:{tools}:{os.environ['PATH']}",
                                "CALLS": str(calls), "YARN": version})
        ran[version] = calls.read_text(encoding="utf-8").splitlines()
    assert ran == {"4.6.0": ["corepack yarn install --immutable --mode=skip-build", "corepack yarn rebuild"],
                   "1.22.22": ["corepack yarn install --frozen-lockfile --ignore-scripts", "npm rebuild"]}


FAKE_NPM = """#!/bin/sh
echo "npm $*" >> "$CALLS"
[ -n "${REFUSE:-}" ] && { echo "npm error code EBADENGINE" >&2; exit 1; }
while [ $# -gt 0 ]; do [ "$1" = --prefix ] && prefix=$2; shift; done
mkdir -p "$prefix/bin" && printf '#!/bin/sh\\necho "installed corepack $*" >> "$CALLS"\\n' > "$prefix/bin/corepack"
chmod 755 "$prefix/bin/corepack"
"""


def test_a_lockfile_above_the_limit_of_a_parsed_source_still_chooses_its_manager(tmp_path):
    from daodan.core import source_files
    (tmp_path / "package.json").write_text("{}", encoding="utf-8")
    comment = "# " + "x" * 98 + "\n"
    (tmp_path / "pnpm-lock.yaml").write_text("lockfileVersion: '6.0'\n" + comment * (source_files.MAX_PARSE_BYTES // 100 + 1), encoding="utf-8")
    [line] = preparation.node.prepared_roots(tmp_path, ["."])["lines"]
    assert "corepack install -g pnpm@9 " in line and "pnpm@latest" not in line


def test_a_pnpm_folder_without_a_version_uses_the_newest_pnpm_that_reads_its_lockfile():
    default, last = (f"corepack install -g pnpm@{version} >&2 || echo 'DAODAN-MISSING pnpm@{version}' >&2; " for version in ("latest", "9"))

    def lines(files, old=("pnpm-lock.yaml",), manifest="{}"):
        return preparation.node_prepare(files, lambda rel: manifest if rel.endswith(".json") else (
            "lockfileVersion: '6.0'\n\nimporters:\n  .: {}\n" if rel in old else "lockfileVersion: '9.0'\n"))["lines"]

    [line] = lines(["package.json", "pnpm-lock.yaml"])  # pnpm 10 and later refuse format 6.0
    assert f"{preparation.COREPACK}; {last}{preparation.COREPACK}; for f in '.'; do" in line
    assert line.index(preparation.COREPACK_INSTALL) < line.index(last)  # with the corepack the line installs
    assert default in lines(["package.json", "pnpm-lock.yaml"], old=())[0]
    both = "\n".join(lines(["package.json", "pnpm-lock.yaml", "docs/package.json", "docs/pnpm-lock.yaml"]))
    assert all(f"corepack/pnpm-{own} " in both and f"corepack install -g pnpm@{own} " in both for own in ("9", "latest"))
    for unread in ("lockfileVersion: 5.4\n", "lockfileVersion: '6.1'\n", "lockfileVersion: '13'\n", ": : :\n", ""):
        assert preparation.node.pnpm(".", {".": {}}, {"pnpm-lock.yaml": unread}.get) == {"version": "latest"}  # no measured line
    assert preparation.node.pnpm(".", {".": {}}, {"package.json": "{}"}.get) == {"version": "latest"}
    for others in (lines(["package.json", "pnpm-lock.yaml"], manifest='{"packageManager": "pnpm@8.6.0"}'),
                   lines(["package.json", "pnpm-lock.yaml"], manifest='{"devEngines": {"packageManager": {"name": "pnpm"}}}')):
        assert all("corepack install -g" not in line for line in others)
    texts = {"package.json": '{"packageManager": "pnpm@8.6.0"}', "web/package.json": "{}",
             "pnpm-lock.yaml": "lockfileVersion: '6.0'\n", "web/pnpm-lock.yaml": "lockfileVersion: '6.0'\n"}
    assert all("corepack install -g" not in line  # Corepack reads the manifest above
               for line in preparation.node_prepare(["web/package.json", "web/pnpm-lock.yaml", "package.json"], texts.get)["lines"])
    [line] = lines(["package.json", "pnpm-lock.yaml"], manifest='{"engines": {"pnpm": "12.3.4"}}')
    assert "corepack install -g pnpm@12.3.4 >&2 || echo 'DAODAN-MISSING pnpm@12.3.4' >&2; " in line
    [line] = lines(["package.json", "pnpm-lock.yaml"], manifest='{"engines": {"pnpm": ">=8"}}')  # a range names no version
    assert last in line and default not in line
    assert preparation.pnpm_lock_version("---\nlockfileVersion: '9.0'\n---\nlockfileVersion: '6.0'\n") == "6.0"
    assert preparation.pnpm_lock_version("settings: {lockfileVersion: 1}\nlockfileVersion: 5.4\n") == "5.4"
    assert [preparation.pnpm_lock_version(text) for text in ("{}", "", "- lockfileVersion: 1\n", ": : :\n- x")] == [None] * 4
    assert preparation.missing("DAODAN-MISSING pnpm@8") == [{
        "kind": "toolchain_unavailable", "tool": "pnpm", "version": "8",
        "detail": "pnpm 8: the preparation could not install it (its output is in the run's log)"}]


def test_pnpm_and_yarn_run_a_corepack_with_npms_current_key_and_none_installed_is_a_gap(tmp_path):
    """mix-infra-gha on Node 20.18.1: the corepack a Node ships may predate npm's registry key of January 2025
    ("Cannot find matching keyid"), and from Node 25 none ships. The line installs one with the Node's own npm,
    apart and first on the path, from 0.31.0, the first release with that key; npm takes the newest whose engines
    take that Node. When npm installs none, the Node's own corepack runs and the preparation names what it lacks."""
    import os
    import subprocess
    programs = tmp_path / "programs"
    programs.mkdir()
    for name, text in (("npm", FAKE_NPM), ("corepack", '#!/bin/sh\necho "bundled corepack $*" >> "$CALLS"\n')):
        (programs / name).write_text(text, encoding="utf-8", newline="\n")
        (programs / name).chmod(0o755)
    (tmp_path / "web").mkdir()
    plan = preparation.node_prepare(["web/package.json", "web/pnpm-lock.yaml"], lambda rel: "{}")
    for refuse in ("", "1"):
        tools, calls = tmp_path / f"tools{refuse}", tmp_path / f"calls{refuse}"
        done = subprocess.run(["sh", "-c", plan["lines"][0].replace(preparation.T, str(tools))], cwd=tmp_path,
                              env={**os.environ, "PATH": f"{programs}:{os.environ['PATH']}", "CALLS": str(calls),
                                   "REFUSE": refuse}, capture_output=True, text=True, timeout=60)
        ran = calls.read_text(encoding="utf-8").splitlines()
        assert ran[0] == (f"npm install -g --prefix {tools}/corepack --engine-strict --no-audit --no-fund"
                          " --loglevel=error corepack@>=0.31.0 <=0.36.0")
        source = "bundled" if refuse else "installed"
        assert ran[1:] == [f"{source} corepack install -g pnpm@latest",
                          f"{source} corepack pnpm install --frozen-lockfile --ignore-scripts --config.strict-dep-builds=false"]
        assert preparation.missing(done.stderr) == ([{
            "kind": "toolchain_unavailable", "tool": "corepack", "version": ">=0.31.0",
            "detail": "corepack >=0.31.0: the preparation could not install it (its output is in the run's log)"}]
            if refuse else [])
    # npm comes with Node: its restore needs no corepack.
    assert "corepack" not in preparation.node_prepare(["package.json"], lambda rel: "{}")["lines"][0]


def test_one_node_folder_has_one_manager_its_lockfile_names():
    """A workspace's members restore with its root, whatever manager the root uses; a folder with its own
    lockfile is a project of its own."""
    assert preparation.restores(["package.json", "pnpm-lock.yaml", "packages/a/package.json"]) == {"pnpm": ["."]}
    files = ["package.json", "packages/a/package.json", "web/package.json", "web/pnpm-lock.yaml",
             "site/package.json", "site/yarn.lock"]
    assert preparation.restores(files) == {"npm": ["."], "pnpm": ["web"], "yarn": ["site"]}


def test_bun_restores_from_its_lockfile_with_the_bun_the_project_states_else_the_latest_stable_release(tmp_path, monkeypatch):
    """`T3.B.34`: `bun.lock` names Bun, whose restore is its own `bun install --frozen-lockfile`, its scripts off as
    the other managers'. The Bun of the project's toolchain (mise, first on the path) runs it; without one, the line
    installs the stable release from Bun's npm package, and one npm does not install is a gap, as is the restore
    it leaves without Bun."""
    import subprocess
    monkeypatch.setattr(preparation, "LOG", str(tmp_path / "restore.log"))
    files = ["package.json", "bun.lock", "web/package.json", "web/package-lock.json"]
    assert preparation.restores(files) == {"bun": ["."], "npm": ["web"]}
    plan = preparation.node_prepare(files[:2], lambda rel: "{}")
    assert plan["restores"] == {"bun": ["."]} and plan["hosts"] == () and plan["gaps"] == []
    npm = f"npm install -g --prefix {{}}/bun --no-audit --no-fund --loglevel=error bun@{preparation.BUN}"
    install = "bun install --frozen-lockfile --ignore-scripts"
    for case, expected in (("stated", [f"stated {install}"]), ("pinned", [npm, f"installed {install}"]),
                           ("refused", [npm])):
        programs, tools, calls = (tmp_path / case / name for name in ("programs", "tools", "calls"))
        programs.mkdir(parents=True)
        fakes = {"npm": FAKE_NPM.replace("corepack", "bun"),
                 **({"bun": '#!/bin/sh\necho "stated bun $*" >> "$CALLS"\n'} if case == "stated" else {})}
        for name, text in fakes.items():
            (programs / name).write_text(text, encoding="utf-8", newline="\n")
            (programs / name).chmod(0o755)
        done = subprocess.run(["sh", "-c", plan["lines"][0].replace(preparation.T, str(tools))], cwd=tmp_path,
                              env={"PATH": f"{programs}:/usr/bin:/bin", "CALLS": str(calls),
                                   "REFUSE": "1" if case == "refused" else ""},
                              capture_output=True, text=True, timeout=60)
        assert calls.read_text(encoding="utf-8").splitlines() == [line.format(tools) for line in expected], done.stderr
        refused = case == "refused"
        assert [(g["tool"], g["version"]) for g in preparation.missing(done.stderr)] == (
            [("bun", preparation.BUN)] if refused else [])
        assert [(g["manager"], g["path"]) for g in preparation.restore_gaps(done.stderr)] == (
            [("bun", ".")] if refused else [])


def test_a_bun_restore_with_packages_says_their_lifecycle_scripts_were_not_run():
    """Bun has no `rebuild`: a Bun folder whose manifest, or a member's its workspaces name, declares packages has one
    `lifecycle_scripts_not_run` gap, never a silent one; a folder with none has no gap."""
    manifests = {"package.json": {"name": "root", "workspaces": ["packages/*"]}, "bun.lock": {},
                 "packages/ui/package.json": {"name": "ui", "dependencies": {"ms": "2.1.3"}},
                 "tool/package.json": {"name": "tool", "devDependencies": {"ms": "2.1.3"}}, "tool/bun.lock": {},
                 "empty/package.json": {"name": "empty"}, "empty/bun.lock": {}}
    plan = preparation.node_prepare(list(manifests), lambda rel: json.dumps(manifests[rel]))
    assert plan["restores"] == {"bun": [".", "empty", "tool"]}
    assert plan["gaps"] == [{"kind": "lifecycle_scripts_not_run", "manager": "bun", "path": folder,
                             "detail": "Bun has no rebuild: the packages' lifecycle scripts were not run"}
                            for folder in (".", "tool")]


@pytest.mark.skipif(not os.environ.get("MODAL_TASK_ID"), reason="a real Bun, on Modal (tests/modal_pytest.py)")
def test_the_latest_stable_bun_restores_the_explore_fixture_s_lockfile_and_one_out_of_date_is_a_gap(tmp_path, monkeypatch):
    """The stable Bun release, installed by the restore's own line, restores `explore-fixtures/bun-dev` (no dependency, its
    `bun.lock` written in Bun's text format) and refuses the same lockfile once the manifest declares a dependency,
    whose scripts the plan says do not run."""
    import subprocess
    monkeypatch.setattr(preparation, "LOG", str(tmp_path / "restore.log"))
    shutil.copytree(ROOT / "tests/fixtures/benchmarks/project-model/explore-fixtures/bun-dev", tmp_path / "good")
    shutil.copytree(tmp_path / "good", tmp_path / "bad")
    manifest = json.loads((tmp_path / "bad/package.json").read_text(encoding="utf-8"))
    (tmp_path / "bad/package.json").write_text(json.dumps({**manifest, "dependencies": {**manifest["dependencies"], "picocolors": "1.1.1"}}),
                                               encoding="utf-8")
    files = ["good/package.json", "good/bun.lock", "bad/package.json", "bad/bun.lock"]
    plan = preparation.node_prepare(files, lambda rel: (tmp_path / rel).read_text(encoding="utf-8"))
    assert sorted((g["kind"], g["path"]) for g in plan["gaps"]) == [("lifecycle_scripts_not_run", "bad"),
                                                                    ("lifecycle_scripts_not_run", "good")]
    script = "\n".join(plan["lines"])  # Bun's own install before the restores, when no Bun is on the path
    done = subprocess.run(["sh", "-c", script.replace(preparation.T, str(tmp_path / "tools"))], cwd=tmp_path,
                          capture_output=True, text=True, timeout=600)
    assert preparation.missing(done.stderr) == [], done.stderr
    gaps = preparation.restore_gaps(done.stderr)
    assert [(g["manager"], g["path"]) for g in gaps] == [("bun", "bad")], (gaps, done.stderr[-3000:])
    assert "frozen" in gaps[0]["detail"], done.stderr


def test_uv_syncs_its_lockfile_and_one_out_of_date_is_a_gap():
    gaps = preparation.restore_gaps(recorded("uv")["stderr"])
    assert [(g["kind"], g["manager"], g["path"]) for g in gaps] == [("restore_failed", "uv", "bad")]
    assert "needs to be updated" in gaps[0]["detail"]


def test_poetry_installs_its_lockfile_and_one_out_of_date_is_a_gap():
    gaps = preparation.restore_gaps(recorded("poetry")["stderr"])
    assert [(g["kind"], g["manager"], g["path"]) for g in gaps] == [("restore_failed", "poetry", "bad")]
    assert "poetry.lock" in gaps[0]["detail"]


def test_pip_requirements_install_into_a_separate_environment_and_a_missing_package_is_a_gap():
    gaps = preparation.restore_gaps(recorded("pip")["stderr"])
    assert [(g["kind"], g["manager"], g["path"]) for g in gaps] == [("restore_failed", "pip", "bad")]
    assert "example-missing-nothing" in gaps[0]["detail"]


# uv's words, as uv 0.11.28 writes them: a requirement it could not get, with each cause on a line of its own, and
# an index it could not reach.
UV_GIT = ("  × Failed to download and build `mylib @\n  │ git+https://github.com/example/mylib.git@v1.4.0`\n"
          "  ├─▶ Git operation failed\n  ╰─▶ Git executable not found. Ensure that Git is installed and available.\n")
UV_INDEX = ("error: Request failed after 3 retries in 6.6s\n"
            "  Caused by: Failed to fetch: `https://pypi.example.org/simple/gunicorn/`\n")
FAKE_UV = """#!/bin/sh
echo "uv $*" >> "$CALLS"
if [ "$1" = sync ] && [ "${UV_FROZEN+x}" ]; then exit 2; fi
case "$*" in
  venv*) exit 0;;
  *--overrides*|*--no-install-package*) [ -f "$AGAIN" ] || exit 0; cat "$AGAIN" >&2; exit 1;;
esac
cat "$FIRST" >&2; exit 1
"""


def test_a_python_folder_whose_install_fails_is_installed_again_without_its_vcs_requirements(tmp_path):
    """py-requirements-includes: a CI fetches a VCS requirement from the host its URL names, so the preparation
    reaches exactly those hosts, read from the URLs the Python manifests declare. One it still cannot get (git, a
    refused host, a ref) costs that requirement only: a folder whose install fails is installed again without the
    VCS requirements, and uv's words name the requirement and its cause. A folder that fails again keeps both
    installs' words; with no VCS requirement the install runs once."""
    import os
    import subprocess
    texts = {"requirements/base.txt": "click==8.1.7\nmylib @ git+https://github.com/example/mylib.git@v1.4.0\n"
                                      "-e git+https://gitlab.com/acme/tool.git@main#egg=acme-tool\n",
             "pyproject.toml": '[tool.uv.sources]\nfast = { git = "https://git.example.org/fast", tag = "v1" }\n',
             "docs/notes.txt": "x @ git+https://elsewhere.example.com/x\n"}
    assert preparation.python_vcs(sorted(texts), texts.get) == {
        "names": ["acme-tool", "fast", "mylib"], "hosts": ["git.example.org", "github.com", "gitlab.com"]}
    programs, state = tmp_path / "programs", tmp_path / "state"
    for folder in (programs, state, tmp_path / "a"):
        folder.mkdir()
    (tmp_path / "a" / "pyproject.toml").write_text(texts["pyproject.toml"], encoding="utf-8")
    (programs / "uv").write_text(FAKE_UV, encoding="utf-8", newline="\n")
    (programs / "uv").chmod(0o755)
    (tmp_path / "first").write_text(UV_GIT, encoding="utf-8")
    (tmp_path / "again").write_text(UV_INDEX, encoding="utf-8")

    def restore(manager, names, again=False):
        calls = tmp_path / f"calls-{manager}-{len(names)}-{again}"
        script = "\n".join([*([preparation.without(names)] if names else []), preparation.restore(manager, ["a"])])
        script = script.replace(preparation.LOG, str(tmp_path / "restore.log")).replace(preparation.STATE, str(state))
        done = subprocess.run(["sh", "-c", script], cwd=tmp_path, capture_output=True, text=True, timeout=60,
                              env={**os.environ, "PATH": f"{programs}:{os.environ['PATH']}", "CALLS": str(calls),
                                   "UV_FROZEN": "1",
                                   "FIRST": str(tmp_path / "first"), "AGAIN": str(tmp_path / ("again" if again
                                                                                           else "none"))})
        (state / preparation.WITHOUT.rsplit("/", 1)[1]).unlink(missing_ok=True)
        return calls.read_text(encoding="utf-8").splitlines(), preparation.restore_gaps(done.stderr)

    calls, [gap] = restore("pip", ["mylib"])
    without = f"{state}/{preparation.WITHOUT.rsplit('/', 1)[1]}"
    venv = preparation.python.venv("a").replace(preparation.STATE, str(state))
    assert calls[-2:] == [f"uv pip install -q --python {venv} -r pyproject.toml",
                          f"uv pip install -q --python {venv} -r pyproject.toml --overrides {without}"]
    assert gap["kind"] == "vcs_not_installed" and gap["manager"] == "pip" and gap["path"] == "a"
    assert "mylib @ | │ git+https://github.com/example/mylib.git@v1.4.0`" in gap["detail"]
    assert "Git executable not found" in gap["detail"]
    _calls, [gap] = restore("pip", ["mylib"], again=True)
    assert gap["kind"] == "restore_failed" and "mylib @" in gap["detail"] and "pypi.example.org" in gap["detail"]
    calls, [gap] = restore("pip", [])
    assert len(calls) == 2 and gap["kind"] == "restore_failed" and "mylib @" in gap["detail"]
    calls, [gap] = restore("uv", ["acme-tool", "mylib"])
    assert calls[-1].endswith("uv sync --locked --all-packages --no-install-project"
                              " --no-install-package acme-tool --no-install-package mylib")
    assert gap["kind"] == "vcs_not_installed" and gap["manager"] == "uv" and "mylib @" in gap["detail"]


def test_vcs_requirements_are_read_by_each_manifest_s_own_reader():
    """T3.A.8a: pip's parser for requirements files and setup.py's strings, `packaging` for PEP 508 lists, `tomllib`
    for uv's and Poetry's `git` sources, `configparser` for setup.cfg: a URL in a comment or a string that is no
    requirement names nothing, an editable path with extras is no VCS requirement."""
    texts = {
        "requirements.txt": "# old @ git+https://comment.example.com/old\n-e ./libs/a[extra]\n"
                            "tool @ git+ssh://git@gitlab.com/acme/tool.git ; python_version >= '3.9'\n"
                            "git+https://hg.example.org/pkg.git#egg=pkg\n",
        "pyproject.toml": '[project]\ndependencies = ["a @ git+https://pep621.example.com/a"]\n'
                          '[project.optional-dependencies]\nx = ["b @ git+https://extra.example.com/b"]\n'
                          '[dependency-groups]\ndev = ["c @ git+https://group.example.com/c", {include-group = "x"}]\n'
                          '[tool.uv.sources]\nd = [{ git = "https://uv.example.com/d", marker = "sys_platform == \'linux\'" }]\n'
                          '[tool.poetry.dependencies]\ne = { git = "https://poetry.example.com/e.git", branch = "main" }\n'
                          '[tool.poetry.group.test.dependencies]\nf = { git = "https://group.poetry.example.com/f" }\n'
                          'description = "not @ git+https://nowhere.example.com/x"\n',
        "svc/setup.cfg": "[options]\ninstall_requires =\n    g @ git+https://cfg.example.com/g\n    requests>=2\n"
                         "[options.extras_require]\nh = h @ git+https://cfg-extra.example.com/h\n",
        "lib/setup.py": 'from setuptools import setup\n# i @ git+https://comment.example.com/i\n'
                        'setup(name="lib", install_requires=["i @ git+https://setup.example.com/i", "Programming :: x"])\n',
        "lib/broken/setup.py": "setup(\n",
    }
    assert preparation.python_vcs(sorted(texts), texts.get) == {
        "names": ["a", "b", "c", "d", "e", "f", "g", "h", "i", "pkg", "tool"],
        "hosts": ["cfg-extra.example.com", "cfg.example.com", "extra.example.com", "gitlab.com", "group.example.com",
                  "group.poetry.example.com", "hg.example.org", "pep621.example.com", "poetry.example.com",
                  "setup.example.com", "uv.example.com"]}


def test_the_preparation_reaches_the_hosts_the_project_declares_and_names_one_that_does_not_answer():
    """As a CI, the preparation reaches the hosts a project declares for its dependencies (the pre-map's
    `registries`: an index, a repository, a feed, a VCS host) and no other; github.com brings the hosts GitHub serves
    its downloads from, where npm fetches a GitHub dependency. A failed restore whose words name a declared host it
    could not reach is a gap naming the host and the files that declare it."""
    record = {"units": [
        {"root": ".", "kind": "npm-package", "manifest": "package.json",
         "registries": ["ssh://github.com", "https://npm.corp.example"]},
        {"root": "svc", "kind": "python-project", "manifest": "svc/requirements.txt",
         "registries": ["https://pypi.example.org", "https://npm.corp.example:8443"]},
        {"root": "lib", "kind": "maven-module", "manifest": "lib/pom.xml"}]}
    declared = preparation.declared(record)
    assert declared["hosts"] == tuple(sorted({*preparation.GITHUB, "npm.corp.example", "pypi.example.org"}))
    assert declared["where"]["npm.corp.example"] == ["package.json", "svc/requirements.txt"]
    assert declared["where"]["codeload.github.com"] == ["package.json"]  # where GitHub serves github.com's tarballs
    assert preparation.declared({"units": [{"root": ".", "kind": "go-module"}]}) == {"hosts": (), "where": {}}
    stderr = ("DAODAN-RESTORE-FAILED pip svc\nerror: Request failed after 3 retries\n"
              "  Caused by: Failed to fetch: `https://pypi.example.org/simple/acme/`\n  Caused by: dns error\n"
              "DAODAN-RESTORE-END\nDAODAN-RESTORE-FAILED npm .\n"
              "npm error 404 Not Found - GET https://npm.corp.example/acme - Not found\nDAODAN-RESTORE-END\n")
    [gap] = preparation.unreached(preparation.restore_gaps(stderr), declared)
    assert (gap["kind"], gap["host"], gap["declared_in"], gap["path"]) == (
        "host_unreachable", "pypi.example.org", ["svc/requirements.txt"], "svc")
    assert "dns error" in gap["detail"] and "svc/requirements.txt" in gap["detail"]  # a 404 answered: no such gap
    # The run's gateway refuses a host with the TLS alert access_denied, in each client's own words.
    for said in ("[SSL: TLSV1_ALERT_ACCESS_DENIED] tlsv1 alert access denied (_ssl.c:1010)",
                 "javax.net.ssl.SSLHandshakeException: Received fatal alert: access_denied",
                 "received fatal alert: AccessDenied", "remote error: tls: access denied"):
        refused = f"DAODAN-RESTORE-FAILED pip svc\nGET https://pypi.example.org/simple/acme/: {said}\nDAODAN-RESTORE-END\n"
        [gap] = preparation.unreached(preparation.restore_gaps(refused), declared)
        assert (gap["kind"], gap["host"], gap["path"]) == ("host_unreachable", "pypi.example.org", "svc"), said
    denied = "DAODAN-RESTORE-FAILED pip svc\nhttps://pypi.example.org/simple/acme/: 401 access denied\nDAODAN-RESTORE-END\n"
    assert preparation.unreached(preparation.restore_gaps(denied), declared) == []  # the host answered: it was reached


def test_one_python_folder_has_one_manager_its_lockfile_names():
    files = ["pyproject.toml", "uv.lock", "packages/a/pyproject.toml", "svc/pyproject.toml", "svc/poetry.lock",
             "tools/requirements.txt"]
    assert preparation.restores(files) == {"uv": ["."], "poetry": ["svc"], "pip": ["tools"]}  # a requirements file: its own (T1.B.9d)
    assert preparation.restores(["tools/requirements.txt", "api/pyproject.toml"]) == {"pip": ["api", "tools"]}


def test_the_tools_say_what_their_recipes_need_as_root_and_the_jdk_stays_in_the_state_volume():
    """`T3.A.6b`, the capabilities measured by `https://github.com/acaprino/daodan/blob/3e5513e9/benchmarks/egress/modal_hardening.py`: `tar` from root needs CHOWN
    and FOWNER, Go's, Rust's and vcpkg's recipes none; apt's git installs into the image. Temurin's JDK is used
    where it is unpacked, in the state volume: the preparation, 65532, writes nothing at the container's root."""
    assert preparation.setup(["node", "go"])["caps"] == ["CHOWN", "FOWNER"]
    assert preparation.setup(["go", "rust", "vcpkg"])["caps"] == []
    assert preparation.IMAGE_NEEDS == ("git", "configure-packages")
    assert "/opt" not in preparation.UNPACK_JDK and f"{preparation.JDK_HOME}/bin" in preparation.PATH.split(":")


def test_the_oldest_cmake_a_project_takes_is_met_by_the_newest():
    """`cmake_minimum_required(VERSION 3.10)` is no request for CMake 3.10, which has no `cmake -S -B`: the newest
    release keeps that version's policies. A version the project does ask for stays the one installed."""
    oldest = {"tool": "cmake", "version": "3.10", "declared_in": "till/CMakeLists.txt#cmake_minimum_required"}
    lines = "\n".join(preparation.toolchains([oldest], required=("cmake",))["lines"])
    assert "latest cmake" in lines and "cmake@3.10" not in lines
    asked = {"tool": "cmake", "version": "3.31.6", "declared_in": ".tool-versions"}
    lines = "\n".join(preparation.toolchains([oldest, asked], required=("cmake",))["lines"])
    assert "cmake@3.31.6" in lines and "latest cmake" not in lines
    from daodan.core.dynamic import runner
    # the start of a subfolder takes the version the root asks for: the minimum beside it is no request of its own
    start = {"root": "till", "runner": "cmake", "family": "cmake"}
    stated = runner.stated_toolchains({"toolchains": [asked, oldest]}, start)
    assert [item["version"] for item in stated if item["tool"] == "cmake"] == ["3.31.6"]


def test_every_run_carries_what_an_older_project_needs_from_a_newer_tool():
    """CMake 4 refuses the policies of a project older than 3.5, and a .NET program whose runtime the SDK does not
    bring does not start: their own variables say so to each command of a run."""
    assert preparation.ENV["CMAKE_POLICY_VERSION_MINIMUM"] == "3.5"
    assert preparation.ENV["DOTNET_ROLL_FORWARD"] == "Major"


def test_a_restore_names_what_it_needs_from_the_preparation():
    assert preparation.RESTORES["uv"]["needs"] == ["uv"] and preparation.RESTORES["poetry"]["needs"] == ["poetry"]
    assert all(n in preparation.NEEDS for spec in preparation.RESTORES.values() for n in spec.get("needs", ()))


def test_go_downloads_each_module_and_one_no_proxy_has_is_a_gap():
    gaps = preparation.restore_gaps(recorded("go")["stderr"])
    assert [(g["kind"], g["manager"], g["path"]) for g in gaps] == [("restore_failed", "go", "bad")]
    assert "example.com/missing" in gaps[0]["detail"]


def test_cargo_fetches_the_crates_and_one_no_registry_has_is_a_gap():
    gaps = preparation.restore_gaps(recorded("cargo")["stderr"])
    assert [(g["kind"], g["manager"], g["path"]) for g in gaps] == [("restore_failed", "cargo", "bad")]
    assert "example-missing-nothing" in gaps[0]["detail"]


def test_every_go_module_restores_on_its_own_and_a_cargo_workspace_from_its_root():
    files = ["go.mod", "tools/go.mod", "Cargo.toml", "crates/a/Cargo.toml"]
    assert preparation.restores(files) == {"go": [".", "tools"], "cargo": ["."]}


def test_dotnet_restores_the_solution_or_the_project_and_a_package_no_feed_has_is_a_gap():
    gaps = preparation.restore_gaps(recorded("dotnet")["stderr"])
    assert [(g["kind"], g["manager"], g["path"]) for g in gaps] == [("restore_failed", "dotnet", "bad")]
    assert "Example.Missing.Nothing" in gaps[0]["detail"]


def test_a_dotnet_solution_restores_the_projects_below_it():
    files = ["App.sln", "src/App/App.csproj", "tests/T/T.fsproj", "tools/x/x.csproj"]
    assert preparation.restores(files) == {"dotnet": ["."]}
    assert preparation.restores(["a/A.csproj", "b/B.vbproj"]) == {"dotnet": ["a", "b"]}


# What `dotnet` does in a folder whose solution lists a project that needs a workload the container lacks: the
# solution's restore fails whole and restores nothing; each project restores on its own, but that one.
FAKE_DOTNET = r"""#!/bin/sh
echo "dotnet $*" >> "$CALLS"
case "$*" in
  "restore App.slnx") echo "Maui.csproj : error NETSDK1147: the following workloads must be installed: maui-tizen"
                      exit 1;;
  "sln App.slnx list") printf '%s\n' 'Project(s)' '----------' 'src\App\App.csproj' 'src\Maui\Maui.csproj';;
  "restore src/App/App.csproj") echo "Restored src/App/App.csproj";;
  *) echo "$2 : error NETSDK1147: the following workloads must be installed: maui-android"; exit 1;;
esac
"""


def test_a_dotnet_solution_that_does_not_restore_restores_each_of_its_projects_and_stays_a_gap(tmp_path, monkeypatch):
    """eShop: one project of the solution needs a workload the container lacks (NETSDK1147), and the solution's
    restore restores nothing; each project the solution lists is then restored on its own, and the failure stays
    a gap with the error lines of both."""
    import os
    import subprocess
    # A log of its own: `preparation.LOG` is one file of the host's /tmp, which pytest's workers share. Another
    # test's line truncating it while this one writes left NUL bytes in it, and grep said only "binary file matches".
    monkeypatch.setattr(preparation, "LOG", str(tmp_path / "restore.log"))
    tools, work, calls = tmp_path / "bin", tmp_path / "work", tmp_path / "calls.txt"
    for folder in (tools, work):
        folder.mkdir()
    (tools / "dotnet").write_text(FAKE_DOTNET, encoding="utf-8", newline="\n")
    (tools / "dotnet").chmod(0o755)
    (work / "App.slnx").write_text("<Solution />\n", encoding="utf-8")
    done = subprocess.run(["bash", "-c", preparation.restore("dotnet", ["."])], cwd=work, capture_output=True,
                          text=True, env={**os.environ, "PATH": f"{tools}:{os.environ['PATH']}", "CALLS": str(calls)})
    assert calls.read_text(encoding="utf-8").splitlines() == [
        "dotnet restore App.slnx", "dotnet sln App.slnx list", "dotnet restore src/App/App.csproj",
        "dotnet restore src/Maui/Maui.csproj"]
    [gap] = preparation.restore_gaps(done.stderr)
    assert (gap["kind"], gap["manager"], gap["path"]) == ("restore_failed", "dotnet", ".")
    assert "maui-tizen" in gap["detail"] and "src/Maui/Maui.csproj : error NETSDK1147" in gap["detail"]


def test_a_dotnet_solution_whose_name_has_a_space_is_restored_as_one_argument(tmp_path, monkeypatch):
    """`dotnet restore` gets the solution's name as one word, and no word when the folder has no solution."""
    import os
    import subprocess
    monkeypatch.setattr(preparation, "LOG", str(tmp_path / "restore.log"))
    tools, calls = tmp_path / "bin", tmp_path / "calls.txt"
    tools.mkdir()
    (tools / "dotnet").write_text('#!/bin/sh\necho "$#:$*" >> "$CALLS"\n', encoding="utf-8", newline="\n")
    (tools / "dotnet").chmod(0o755)
    for folder, solution in (("named", "My App.sln"), ("plain", None)):
        (tmp_path / folder).mkdir()
        if solution:
            (tmp_path / folder / solution).write_text("", encoding="utf-8")
    subprocess.run(["sh", "-c", preparation.restore("dotnet", ["named", "plain"])], cwd=tmp_path, check=True,
                   env={**os.environ, "PATH": f"{tools}:{os.environ['PATH']}", "CALLS": str(calls)})
    assert calls.read_text(encoding="utf-8").splitlines() == ["2:restore My App.sln", "1:restore"]


# What Google's sdkmanager does here: it accepts the licences it is answered `y` to, and installs a package only
# then, into its folder under the SDK (two folders above its own `bin`), its progress redrawn on one line.
FAKE_SDKMANAGER = """#!/bin/sh
sdk=$(cd "$(dirname "$0")/../../.." && pwd)
echo "sdkmanager $*" >> "$CALLS"
if [ "$1" = --licenses ]; then read answer && [ "$answer" = y ] && mkdir -p "$sdk/licenses"; exit $?; fi
[ -d "$sdk/licenses" ] || { echo "Warning: License for package $1 not accepted."; exit 1; }
printf 'Loading package information...\\r[=   ] 3%% Fetch remote repository...\\r'
case "$1" in *android-99*) echo "Warning: Failed to find package '$1'"; exit 1;; esac
mkdir -p "$sdk/$(printf %s "$1" | tr ';' /)"
"""


def test_android_installs_exactly_the_packages_the_build_states_and_one_it_cannot_is_a_gap(tmp_path):
    """jvm-android-app-lib: the Android plugin needs the platform of its `compileSdk` and its build tools. Google's
    command-line tools, verified, are unpacked where Google's layout puts them; their licences are accepted as a CI
    accepts them, then sdkmanager installs each package the pre-map states, once; one it cannot install names
    the package and sdkmanager's own words, and the preparation goes on."""
    import os
    import subprocess
    import zipfile
    programs, tools, carried = tmp_path / "programs", tmp_path / "tools", tmp_path / "in"
    for folder in (programs, carried):
        folder.mkdir()
    with zipfile.ZipFile(carried / "cmdline-tools.zip", "w") as archive:  # as Google's zip: no file modes kept
        archive.writestr("cmdline-tools/bin/sdkmanager", FAKE_SDKMANAGER)
    (programs / "jar").write_text('#!/bin/sh\n[ "$1" = xf ] && exec python3 -c "import sys, zipfile;'
                                  ' zipfile.ZipFile(sys.argv[1]).extractall()" "$2"\n', encoding="utf-8", newline="\n")
    (programs / "jar").chmod(0o755)
    stated = [{"tool": "android-sdk", "version": "35", "declared_in": "app/build.gradle.kts#android.compileSdk"},
              {"tool": "android-sdk", "version": "35", "declared_in": "core/build.gradle.kts#android.compileSdk"},
              {"tool": "android-build-tools", "version": "34.0.0",
               "declared_in": "app/build.gradle.kts#android.buildToolsVersion"},
              {"tool": "android-sdk", "version": "99", "declared_in": "lib/build.gradle.kts#android.compileSdk"},
              {"tool": "android-sdk", "version": "35'; touch x",
               "declared_in": "bad/build.gradle.kts#android.compileSdk"},
              {"tool": "java", "version": "17", "declared_in": "app/build.gradle.kts#java.toolchain.languageVersion"}]
    plan = preparation.android(stated)
    assert plan["files"] == preparation.NEEDS["cmdline-tools"]["files"] and plan["hosts"] == ("dl.google.com",)
    assert [(g["kind"], g["path"]) for g in plan["gaps"]] == [
        ("toolchain_unavailable", "bad/build.gradle.kts#android.compileSdk")]
    script = "\n".join(plan["lines"]).replace(preparation.IN, str(carried)).replace(preparation.T, str(tools))
    done = subprocess.run(["sh", "-c", script], cwd=tmp_path, capture_output=True, text=True, timeout=60,
                          env={**os.environ, "PATH": f"{programs}:{os.environ['PATH']}",
                               "CALLS": str(tmp_path / "calls")})
    assert (tmp_path / "calls").read_text(encoding="utf-8").splitlines() == [
        "sdkmanager --licenses", "sdkmanager platforms;android-35", "sdkmanager build-tools;34.0.0",
        "sdkmanager platforms;android-99"]
    sdk = tools / "android"
    assert (sdk / "platforms/android-35").is_dir() and (sdk / "build-tools/34.0.0").is_dir()
    assert preparation.missing(done.stderr) == [{
        "kind": "toolchain_unavailable", "tool": "android-sdk", "version": "99",
        "detail": "android-sdk 99: platforms;android-99: Warning: Failed to find package 'platforms;android-99'"}]
    assert not (tmp_path / "x").exists()
    assert preparation.android(stated[-1:]) == {"files": [], "lines": [], "hosts": (), "gaps": []}


def test_a_nested_cargo_crate_with_its_own_lockfile_restores_on_its_own():
    """Cargo writes `Cargo.lock` at a workspace's root: a crate below the root with one is a workspace of its own, one
    without is a member."""
    files = ["Cargo.toml", "Cargo.lock", "crates/a/Cargo.toml", "tools/gen/Cargo.toml", "tools/gen/Cargo.lock"]
    assert preparation.restores(files) == {"cargo": [".", "tools/gen"]}
    assert preparation.restores(["shell/Cargo.toml", "shell/Cargo.lock"]) == {"cargo": ["shell"]}


def test_a_package_lerna_json_names_is_installed_by_lerna_s_bootstrap_after_the_root_s_restore():
    """js-lerna: `lerna.json` names `packages/*` (none: Lerna's default, the same), the root declares no workspaces and
    `packages/b` depends on its sibling `@lrn/a`: Lerna's own `bootstrap` links and installs them, at the root, after
    the root's install; a package Lerna does not name stays a gap."""
    for lerna in ({"version": "1.0.0", "packages": ["packages/*"]}, {"version": "1.0.0"}):
        manifests = {"package.json": {"name": "root", "devDependencies": {"lerna": "^6.6.2"}}, "lerna.json": lerna,
                     "packages/a/package.json": {"name": "@lrn/a", "dependencies": {"ms": "2.1.3"}},
                     "packages/b/package.json": {"name": "@lrn/b", "dependencies": {"@lrn/a": "^1.0.0"}},
                     "landing/package.json": {"name": "landing", "dependencies": {"ms": "2.1.3"}}}
        plan = prepared(manifests)
        assert plan["restores"] == {"npm": ["."], "lerna": ["."]}
        assert [(g["kind"], g["path"]) for g in plan["gaps"]] == [("restore_failed", "landing")]
        assert plan["lines"][-1] == preparation.restore("lerna", ["."])
        assert "node_modules/.bin/lerna bootstrap --ignore-scripts" in plan["lines"][-1]


def test_lerna_7_and_later_have_no_bootstrap_line_and_the_package_no_workspace_names_stays_a_gap():
    """Lerna 7 removed `bootstrap`: the root's package manager installs the workspaces it names. A root that declares
    Lerna 7 or later, or locks it, gets no `lerna` line; a package only `lerna.json` names stays a gap naming why. The
    lockfile's version wins over the declared range; a range open upward says no major, and the bootstrap stays."""
    def plan(declared: str, locked: str | None = None) -> dict:
        manifests = {"package.json": {"name": "root", "devDependencies": {"lerna": declared}},
                     "lerna.json": {"version": "1.0.0"},
                     "packages/a/package.json": {"name": "@lrn/a", "dependencies": {"ms": "2.1.3"}}}
        if locked:
            manifests["package-lock.json"] = {"lockfileVersion": 3, "packages": {
                "": {"name": "root"}, "node_modules/lerna": {"version": locked}}}
        return prepared(manifests)

    for declared, locked in (("^8.1.9", None), ("7.0.0", None), ("^6.6.2", "7.4.2")):
        newer = plan(declared, locked)
        assert "lerna" not in newer["restores"] and not any("bootstrap" in line for line in newer["lines"])
        [gap] = newer["gaps"]
        assert (gap["kind"], gap["path"]) == ("restore_failed", "packages/a") and "no bootstrap" in gap["detail"]
    for declared, locked in (("^6.6.2", None), ("^8.0.0", "6.6.2"), (">=6", None)):
        assert plan(declared, locked)["restores"]["lerna"] == ["."], (declared, locked)
    assert [preparation.lerna_major({"devDependencies": {"lerna": r}}, "") for r in
            ("^6.6.2", "~7", "8.x", "v9.0.0", "7 || 6", "6 || 7", "*", ">=6", "latest")] == [6, 7, 8, 9, None, None, None, None, None]


def test_only_legacy_lerna_takes_over_a_member_with_its_own_lockfile():
    manifests = {"package.json": {"name": "root", "devDependencies": {"lerna": "^6.6.2"}},
                 "lerna.json": {"version": "1.0.0"}, "package-lock.json": LOCK,
                 "packages/a/package.json": {"name": "@lrn/a", "dependencies": {"ms": "2.1.3"}},
                 "packages/a/package-lock.json": LOCK}
    legacy = prepared(manifests)
    assert legacy["restores"] == {"npm": ["."], "lerna": ["."]}
    assert any("packages/a" in line and "npm rebuild" in line for line in legacy["generate"])

    manifests["package.json"]["devDependencies"]["lerna"] = "^7.0.0"
    assert prepared(manifests)["restores"] == {"npm": [".", "packages/a"]}

    manifests["package.json"]["devDependencies"]["lerna"] = "^6.6.2"
    manifests["package.json"]["workspaces"] = ["packages/*"]
    assert prepared(manifests)["restores"] == {"npm": ["."]}


def test_legacy_lerna_keeps_independent_restores_for_filtered_names_and_other_clients():
    manifests = {"package.json": {"name": "root", "devDependencies": {"lerna": "^6.6.2"}},
                 "lerna.json": {"command": {"bootstrap": {"ignore": "@lrn/skip-*"}}}, "package-lock.json": LOCK,
                 "packages/a/package.json": {"name": "@lrn/a"}, "packages/a/package-lock.json": LOCK,
                 "packages/b/package.json": {"name": "@lrn/skip-b"}, "packages/b/package-lock.json": LOCK,
                 "packages/c/package.json": {"name": "@lrn/c"}, "packages/c/pnpm-lock.yaml": ""}
    assert prepared(manifests)["restores"] == {"npm": [".", "packages/b"], "pnpm": ["packages/c"], "lerna": ["."]}


def test_typescript_prepared_reads_lerna_config_and_bun_lockfiles(tmp_path):
    from daodan.core.indexers import typescript

    manifests = {"package.json": {"name": "root", "devDependencies": {"lerna": "^6.6.2"}},
                 "lerna.json": {}, "package-lock.json": LOCK,
                 "packages/a/package.json": {"name": "@lrn/a"}, "packages/a/package-lock.json": LOCK,
                 "other/package.json": {"name": "other"}, "other/bun.lock": {}}
    for rel, content in manifests.items():
        file = tmp_path / rel
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(json.dumps(content), encoding="utf-8")
    assert typescript._prepared(tmp_path, {".", "packages/a", "other"})["restores"] == {
        "npm": ["."], "bun": ["other"], "lerna": ["."],
    }


def test_a_nested_requirements_file_is_an_environment_of_its_own():
    """pip installs a requirements file where it is, and no workspace names one: `docs/requirements.txt` under a uv
    project is restored on its own; a pyproject member below the root stays the root's."""
    files = ["pyproject.toml", "uv.lock", "libs/core/pyproject.toml", "docs/requirements.txt", "tools/x/requirements.txt"]
    assert preparation.restores(files) == {"uv": ["."], "pip": ["docs", "tools/x"]}
    assert preparation.python_environments(files) == {".": "uv", "docs": "pip", "tools/x": "pip"}
    both = ["requirements.txt", "svc/pyproject.toml", "svc/requirements.txt"]  # a pyproject beside it: the root's
    assert preparation.restores(both) == {"pip": ["."]}


def test_bun_lockb_and_unlocked_package_manager_restore():
    """Binary `bun.lockb` and lockless `packageManager: bun@...` both resolve to Bun's restore."""
    assert preparation.restores(["package.json", "bun.lockb"]) == {"bun": ["."]}
    plan = preparation.node_prepare(
        ["package.json"],
        lambda _rel: json.dumps({"name": "demo", "packageManager": "bun@1.4.4"}),
    )
    assert plan["restores"] == {"bun": ["."]}
    assert any("bun install --ignore-scripts" in line for line in plan["lines"])


def test_the_runner_takes_an_app_s_tool_restore_and_environment_from_the_file_of_its_technology(tmp_path):
    """`preparation.TECHNOLOGIES`: one file each, with the row of `NEEDS`, the restore line of the preparation and the
    environment of the execution. The runner asks them and knows none by name."""
    from daodan.core.dynamic import runner

    def app(family, root, argv, build=None, **more):
        return {"root": root, "mode": "start", "runner": argv[0], "argv": argv, "family": family, "port": None,
                "declared_in": f"{root}/x", "needs_build": bool(build), **({"build": build} if build else {}), **more}

    (tmp_path / "py").mkdir()
    (tmp_path / "py" / "pyproject.toml").write_text('[project]\nname = "demo"\nversion = "0.1.0"\n', encoding="utf-8")
    (tmp_path / "py" / "uv.lock").write_text("version = 1\n", encoding="utf-8")
    (tmp_path / "z").mkdir()
    (tmp_path / "z" / "build.zig.zon").write_text(".{}", encoding="utf-8")
    (tmp_path / "mk").mkdir()
    for name in ("Makefile.in", "configure"):
        (tmp_path / "mk" / name).write_text("", encoding="utf-8")
    cmake_build = {"root": "cm", "runner": "cmake", "argv": ["cmake", "--build", "out"],
                   "declared_in": "cm/CMakeLists.txt"}
    auto_build = {"root": "at", "runner": "autotools", "argv": ["make", "-C", "/daodan/state/build/at"],
                  "declared_in": "at/configure.ac"}
    compile_ = {"root": "m", "runner": "meson", "argv": ["meson", "compile", "-C", "out"], "declared_in": "m/meson.build"}
    cases = {
        "python": (app("python", "py", ["python", "app.py"]), preparation.restore("uv", ["py"])),
        "rust": (app("cargo", "rs", ["cargo", "run"]), preparation.restore("cargo", ["rs"])),
        "go": (app("go", "g", ["go", "run", "."]), preparation.restore("go", ["g"])),
        "dotnet": (app("dotnet", "dn", ["dotnet", "run"]), preparation.restore("dotnet", ["dn"])),
        "jvm": (app("maven", "jv", ["mvn", "spring-boot:run"], jvm={"root": "jv", "jdk": None, "toolchains": []}), None),
        "node": (app("node", "nd", ["npm", "start"]), None),
        "cmake": (app("cmake", "cm", ["out/app"], cmake_build), "cmake -S . -B out -DCMAKE_BUILD_TYPE=Debug"),
        "autotools": (app("autotools", "at", ["out/app"], auto_build),
                      "autoreconf -fi && mkdir -p /daodan/state/build/at"
                      " && ( cd /daodan/state/build/at && /work/at/configure CFLAGS='-g -O0' CXXFLAGS='-g -O0' )"),
        "make": (app("make", "mk", ["make", "run"]),
                 "if [ -x ./configure ]; then ./configure; else sh ./configure; fi"),
        "ant": (app("ant", "an", ["ant", "run"]), None),
        "mise": (app("mise", "mi", ["mise", "run", "serve"]), None),
        "just": (app("just", "ju", ["just", "serve"]), None),
        "task": (app("task", "tk", ["task", "serve"]), None),
        "meson": (app("meson", "m", ["out/app"], compile_), "meson setup --prefix=/usr --wrap-mode nodownload --buildtype=debug out"),
        "bazel": (app("bazel", "b", ["bazel", "run", "//app:server"]),
                  f"USER=daodan bazel {preparation.bazel.ROOT} --batch fetch //app:server"),
        "sbt": (app("sbt", "s", ["sbt", "run"]), "-Dsbt.supershell=false update compile"),
        "zig": (app("zig", "z", ["zig", "build", "run"]), "zig build --list-steps"),
        "clojure": (app("clojure", "c", ["clojure", "-M:dev", "-m", "core"]), "clojure -Srepro -P -M:dev"),
        "tox": (app("tox", "t", ["tox", "run", "-e", "serve"]),
                f"tox run --workdir {preparation.tox.workdir('t')} -e serve --notest"),
        "display": (app("node", "ui", ["npm", "start"], pilot="electron"), None),
    }
    assert list(cases) == list(preparation.TECHNOLOGIES)
    for name, (one, command) in cases.items():
        technology = preparation.TECHNOLOGIES[name]
        planned = {"apps": [one], "toolchains": []}
        own = runner.restored(tmp_path, planned)
        prepare, execute = runner.build_scripts(planned, [], own)
        if name == "node":
            assert preparation.NEEDS["node"] is technology.NEED
            assert all(line in prepare for line in preparation.setup(["node"])["lines"])
        elif name == "python":
            assert not own["setup"] and own["project_tools"] == ["uv"]
            assert prepare.index(" latest uv") < prepare.index(command)
        elif technology.NEED is not None:
            assert preparation.NEEDS[name] is technology.NEED
            if name in preparation.MISE_HOSTS:
                assert not own["setup"] and f" latest {'pypi:tox' if name == 'tox' else name}" in prepare, name
            else:
                assert own["setup"] == preparation.setup([name])["lines"], name
        else:
            assert own["setup"] == [], name
        if name == "python":
            assert own["lines"] == [f"mkdir -p {preparation.VENVS}", command]
        elif name == "jvm":
            assert len(own["jvm"]) == 1 and "mvn" in own["jvm"][0]
        elif command is not None:
            [line] = own["lines"]
            if hasattr(technology, "RESTORE"):
                assert line == command, name
            else:
                assert line.startswith(f"( cd /work/{one['root']} && ") and f"{command} ) > {preparation.LOG}" in line, name
                assert f"DAODAN-RESTORE-FAILED {name} %s\\n' {one['root']};" in line, name
        else:
            assert own["lines"] == [], name
        assert (technology.ENV in execute.splitlines()) is bool(technology.ENV), name
        if name == "display":
            assert "xvfb" in prepare and "Xvfb :99" in execute
    none = runner.restored(tmp_path, {"apps": [app("zig", "elsewhere", ["zig", "build", "run"])], "toolchains": []})
    assert none["lines"] == [] and not none["setup"]  # no `build.zig.zon`: no fetch


def test_bazel_specialist_fetches_and_rewrites_build_test_and_start_commands_with_verification_guard(tmp_path):
    from daodan.core.dynamic import runner
    from daodan.core.preparation import base, bazel

    one = {
        "root": "srv",
        "mode": "start",
        "runner": "./bazel-bin/srv/bin",
        "argv": ["./bazel-bin/srv/bin"],
        "family": "bazel",
        "port": 8080,
        "declared_in": "srv/BUILD",
        "needs_build": True,
        "build": {"root": "srv", "runner": "bazel", "argv": ["bazel", "build", "//srv:bin"], "declared_in": "srv/BUILD"},
        "verify": [{"root": "srv", "runner": "bazel", "argv": ["bazel", "test", "//srv:unit"], "path": "srv/BUILD"}],
    }
    planned = {"apps": [one], "toolchains": []}
    own = runner.restored(tmp_path, planned)
    _prepare, execute = runner.build_scripts(planned, [], own)

    marker = base.failure_marker("bazel", "srv")
    assert len(own["lines"]) == 2
    assert any(f"fetch //srv:bin" in line and f"touch {marker}" in line for line in own["lines"])
    assert any(f"fetch //srv:unit" in line and f"touch {marker}" in line for line in own["lines"])
    assert f"test ! -f {marker}" in execute
    assert "else echo 'DAODAN-ENVIRONMENT 0 passed'" in execute  # the report's environment voice ran
    assert f"bazel {bazel.ROOT} --batch build --nofetch {bazel.JOBS}" in execute and "//srv:bin" in execute
    assert f"bazel {bazel.ROOT} --batch test --nofetch {bazel.JOBS}" in execute and "//srv:unit" in execute
    assert "'./bazel-bin/srv/bin'" in execute or "./bazel-bin/srv/bin" in execute


def test_specialist_module_hooks_apply_only_to_matching_modules_without_named_branches_in_runner(tmp_path):
    import ast
    from daodan.core.dynamic import module_runtime, runner
    from daodan.core.preparation import tox

    web = {"root": "web", "mode": "start", "runner": "npm", "argv": ["npm", "start"], "family": "node",
           "port": 3000, "declared_in": "web/package.json#scripts.start", "verify": []}
    api = {"root": "api", "mode": "start", "runner": "python", "argv": ["python", "app.py"], "family": "python",
           "port": 8000, "declared_in": "api/pyproject.toml",
           "verify": [{"root": "api", "runner": "tox", "argv": ["tox", "run", "-e", "py312"], "path": "api/tox.ini"}]}
    planned = {"apps": [web, api], "toolchains": []}
    own = runner.restored(tmp_path, planned)
    _prepare, execute = runner.build_scripts(planned, [], own)

    assert f"export TOX_WORK_DIR={tox.workdir('api')}" in execute
    assert tox.workdir("web") not in execute

    for mod in (runner, module_runtime):
        tree = ast.parse(Path(mod.__file__).read_text(encoding="utf-8"))
        named = {node.attr for node in ast.walk(tree)
                 if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name)
                 and node.value.id == "preparation" and node.attr in preparation.TECHNOLOGIES}
        assert named == set(), (mod.__name__, named)


@pytest.mark.parametrize("installed", [False, True])
def test_cmake_configures_with_only_the_cache_the_install_wrote(tmp_path, monkeypatch, installed):
    """Run the planned shell lines. The install decides whether CMake receives -C at execution time."""
    import subprocess
    from daodan.core.preparation import base
    from daodan.core.premap import cmake

    log = tmp_path / "restore.log"
    monkeypatch.setattr(preparation, "LOG", str(log))
    monkeypatch.setattr(base, "HOME", str(tmp_path))
    monkeypatch.setenv("PATH", str(tmp_path), prepend=os.pathsep)
    (tmp_path / "my app").mkdir()
    (tmp_path / "my app/vcpkg.json").write_text("{}", encoding="utf-8")
    (tmp_path / "vcpkg").symlink_to(shutil.which("true" if installed else "false"))
    build = {"runner": "cmake", "argv": ["cmake", "--build", "out debug"], "declared_in": "my app/CMakeLists.txt"}
    plan = preparation.cmake.plan(tmp_path, {"apps": [{"build": build, "verify": []}]})
    lines = "\n".join(plan["lines"]).replace("/work/", "./").replace(cmake.PREP, str(tmp_path / "prep"))
    script = 'cmake() { printf "%s\\n" "$@"; }\n' + lines
    done = subprocess.run(["sh", "-ec", script], cwd=tmp_path, check=True, text=True, capture_output=True)

    gaps = preparation.restore_gaps(done.stderr)
    assert [(g["kind"], g["manager"]) for g in gaps] == ([] if installed else [("restore_failed", "vcpkg")])
    assert Path(base.failure_marker("cmake", "my app")).exists() == (not installed)
    cache = ["-C", str(tmp_path / "prep" / cmake._key("my app") / "init.cmake")] if installed else []
    assert log.read_text(encoding="utf-8").splitlines() == [
        *cache, "-S", ".", "-B", "out debug", "-DCMAKE_BUILD_TYPE=Debug"]


def test_different_cmake_roots_cannot_share_a_successful_restore(tmp_path, monkeypatch):
    import subprocess
    from daodan.core.preparation import base
    from daodan.core.premap import cmake

    monkeypatch.setattr(preparation, "LOG", str(tmp_path / "restore.log"))
    monkeypatch.setattr(base, "HOME", str(tmp_path))
    monkeypatch.setenv("PATH", str(tmp_path), prepend=os.pathsep)
    (tmp_path / "vcpkg").write_text("#!/bin/sh\n[ ! -f should_fail ]\n", encoding="utf-8")
    (tmp_path / "vcpkg").chmod(0o755)
    apps = []
    for root in (".", "root"):
        (tmp_path / root).mkdir(exist_ok=True)
        (tmp_path / root / "vcpkg.json").write_text("{}", encoding="utf-8")
        apps.append({"build": {"runner": "cmake", "argv": ["cmake", "--build", cmake.build_folder(root)],
                               "declared_in": str(Path(root) / "CMakeLists.txt")}})
    (tmp_path / "root/should_fail").touch()
    plan = preparation.cmake.plan(tmp_path, {"apps": apps})
    lines = "\n".join(plan["lines"]).replace("/work", str(tmp_path)).replace(cmake.PREP, str(tmp_path / "prep"))
    script = 'cmake() { printf "%s\\n" "$*" >>"$TRACE"; }\n' + lines
    monkeypatch.setenv("TRACE", str(tmp_path / "trace"))
    done = subprocess.run(["sh", "-ec", script], cwd=tmp_path, check=True, text=True, capture_output=True)
    assert [(g["manager"], g["path"]) for g in preparation.restore_gaps(done.stderr)] == [("vcpkg", "root")]
    first, second = (tmp_path / "trace").read_text(encoding="utf-8").splitlines()
    assert first.startswith("-C ")
    assert not second.startswith("-C ")


def test_native_and_display_specialists_provide_guards_hosts_and_decouple_runner_from_clang_indexer(tmp_path):
    import ast
    from daodan.core.dynamic import runner
    from daodan.core.preparation import base, display

    (tmp_path / "conanfile.txt").write_text("[requires]\nfmt/10.2.1\n", encoding="utf-8")
    cmake_app = {
        "root": "app",
        "mode": "run",
        "runner": "cmake",
        "argv": ["out/app"],
        "family": "cmake",
        "port": None,
        "declared_in": "app/CMakeLists.txt",
        "needs_build": True,
        "build": {"root": "app", "runner": "cmake", "argv": ["cmake", "--build", "out"], "declared_in": "CMakeLists.txt"},
        "verify": [],
    }
    electron_app = {
        "root": "desk",
        "mode": "start",
        "runner": "npm",
        "argv": ["npm", "exec", "electron", "."],
        "family": "node",
        "port": None,
        "declared_in": "desk/package.json#main",
        "surface": "webview",
        "pilot": "electron",
    }
    planned = {"apps": [cmake_app, electron_app], "toolchains": []}
    own = runner.restored(tmp_path, planned)
    prepare, execute = runner.build_scripts(planned, ["RESTORE"], own)

    marker = base.failure_marker("cmake", ".")
    assert any(f"touch {marker}" in line and "DAODAN-RESTORE-FAILED cmake" in line for line in own["lines"])
    assert f"test ! -f {marker}" in execute
    assert own["keep_root"] is True
    assert "env" not in own  # Electron's download is told no proxy
    assert set(display.ARCHIVES) <= set(own["hosts"])
    assert prepare.index("RESTORE") < prepare.index("electron/install.js")

    tree = ast.parse(Path(runner.__file__).read_text(encoding="utf-8"))
    imported_indexers = {
        alias.name
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom) and node.module == "daodan.core.indexers"
        for alias in node.names
    }
    assert "clang" not in imported_indexers


def test_compiled_specialists_compose_tauri_and_decouple_runner_and_indexer_from_rust_observer(tmp_path):
    import ast
    from daodan.core.dynamic import app as dynamic_app, runner
    from daodan.core.indexers import rust as rust_indexer
    from daodan.core.preparation import base, rust

    tauri_app = {
        "root": "desk",
        "mode": "dev",
        "runner": "npm",
        "argv": ["npm", "run", "tauri"],
        "family": "node",
        "port": None,
        "declared_in": "desk/package.json#scripts.tauri",
        "surface": "webview",
        "pilot": "tauri",
        "verify": [],
    }
    go_app = {
        "root": "api",
        "mode": "start",
        "runner": "go",
        "argv": ["go", "run", "."],
        "family": "go",
        "port": 8080,
        "declared_in": "api/go.mod",
        "verify": [],
    }
    dotnet_app = {
        "root": "svc",
        "mode": "start",
        "runner": "dotnet",
        "argv": ["dotnet", "run"],
        "family": "dotnet",
        "port": 5000,
        "declared_in": "svc/Svc.csproj",
        "verify": [],
    }
    planned = {
        "apps": [tauri_app, go_app, dotnet_app],
        "toolchains": [{"tool": "dotnet", "version": "8.0.404", "declared_in": "svc/global.json"}],
    }
    own = runner.restored(tmp_path, planned)
    prepare, execute = runner.build_scripts(planned, [], own)

    assert "latest rust" in prepare and "latest go" in prepare
    assert rust.RUST_STD not in own["files"] and preparation.GO not in own["files"]
    assert not any(name == "dotnet.tar.gz" for _, _, name in own["files"])  # mise installs dotnet@8.0.404 instead
    assert "libwebkit2gtk-4.1-dev" in prepare and "Xvfb :99" in execute
    for manager, root in (("cargo", "desk/src-tauri"), ("go", "api"), ("dotnet", "svc")):
        marker = base.failure_marker(manager, root)
        assert any(f"DAODAN_RESTORE_FAILURE={marker}" in line for line in own["lines"])
        assert f"test ! -f {marker}" in execute

    for mod in (dynamic_app, runner, rust_indexer):
        tree = ast.parse(Path(mod.__file__).read_text(encoding="utf-8"))
        dynamic_imports = {
            alias.name
            for node in ast.walk(tree)
            if isinstance(node, ast.ImportFrom) and node.module == "daodan.core.dynamic"
            for alias in node.names
        }
        assert "rust" not in dynamic_imports, mod.__name__


def test_preparation_package_has_no_top_level_imports_from_higher_pipeline_packages():
    import ast

    pkg_dir = Path(preparation.__file__).resolve().parent
    higher = ("daodan.core.premap", "daodan.core.entry_points", "daodan.core.indexers", "daodan.core.dynamic")
    specialists = {Path(mod.__file__).resolve() for mod in (*preparation.TECHNOLOGIES.values(), preparation.base)}
    for path in sorted(pkg_dir.glob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in tree.body:
            if isinstance(node, ast.ImportFrom) and node.module:
                assert not node.module.startswith(higher), (path.name, node.module)
                if path in specialists:
                    assert node.module != "daodan.core.preparation", (path.name, node.module)
                    assert not (node.module == "daodan.core" and any(a.name == "preparation" for a in node.names)), path.name
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    assert not alias.name.startswith(higher), (path.name, alias.name)
                    if path in specialists:
                        assert not alias.name.startswith("daodan.core.preparation"), (path.name, alias.name)


def test_review_fixes_cover_verify_task_runners_target_argv_root_normalization_and_explore_cache(tmp_path):
    from unittest import mock
    from daodan.core.dynamic import app as dynamic_app, module_runtime, runner
    from daodan.core.preparation import base, display, tox

    # Fix 2: hybrid Node app built by mise and verified by just installs both tools and resolves mise.toml toolchains.
    stated = [{"tool": "zig", "version": "0.16.0", "declared_in": "web/mise.toml"}]
    hybrid = {
        "root": "web",
        "mode": "start",
        "runner": "npm",
        "argv": ["npm", "start"],
        "family": "node",
        "port": 3000,
        "declared_in": "web/package.json#scripts.start",
        "needs_build": True,
        "build": {"root": "web", "runner": "mise", "argv": ["mise", "run", "build"], "declared_in": "web/mise.toml:4"},
        "verify": [{"root": "web", "runner": "just", "argv": ["just", "test"], "path": "web/justfile:2"}],
    }
    assert runner.stated_toolchains({"toolchains": stated}, hybrid) == stated
    hybrid_own = runner.restored(tmp_path, {"apps": [hybrid], "toolchains": stated})
    hybrid_prepare, hybrid_execute = runner.build_scripts({"apps": [hybrid], "toolchains": stated}, [], hybrid_own)
    assert "latest just" in hybrid_prepare and preparation.MISE in hybrid_own["files"]
    assert "mise install zig@0.16.0" in hybrid_prepare and preparation.MISE_ENV in hybrid_execute

    # Fix 3 & 4: --build <dir> / -C <dir> with trailing target, bazel flags after label, and "" vs "." root markers.
    cmake_targeted = {
        "root": "",
        "mode": "run",
        "runner": "cmake",
        "argv": ["build/calc"],
        "family": "cmake",
        "port": None,
        "declared_in": "CMakeLists.txt",
        "needs_build": True,
        "build": {"root": "", "runner": "cmake", "argv": ["cmake", "--build", "build", "--target", "calc"],
                  "declared_in": "CMakeLists.txt"},
        "verify": [],
    }
    meson_targeted = {
        "root": "",
        "mode": "run",
        "runner": "meson",
        "argv": ["build/calc"],
        "family": "meson",
        "port": None,
        "declared_in": "meson.build",
        "needs_build": True,
        "build": {"root": "", "runner": "meson", "argv": ["meson", "compile", "-C", "build", "calc"],
                  "declared_in": "meson.build"},
        "verify": [],
    }
    bazel_flagged = {
        "root": "",
        "mode": "run",
        "runner": "bazel",
        "argv": ["bazel", "run", "//srv:bin", "--", "--port", "8080"],
        "family": "bazel",
        "port": 8080,
        "declared_in": "BUILD",
        "verify": [{"root": ".", "runner": "bazel", "argv": ["bazel", "test", "//srv:unit", "--test_output=errors"],
                    "path": "BUILD"}],
    }
    tox_root = {
        "root": "",
        "mode": "start",
        "runner": "python",
        "argv": ["python", "app.py"],
        "family": "python",
        "port": 8000,
        "declared_in": "pyproject.toml",
        "verify": [{"root": ".", "runner": "tox", "argv": ["tox"], "path": "tox.ini"}],
    }
    planned = {"apps": [cmake_targeted, meson_targeted, bazel_flagged, tox_root], "toolchains": []}
    own = runner.restored(tmp_path, planned)
    prepare, execute = runner.build_scripts(planned, [], own)
    assert "cmake -S . -B build -DCMAKE_BUILD_TYPE=Debug" in prepare
    assert "meson setup --prefix=/usr --wrap-mode nodownload --buildtype=debug build" in prepare
    assert "fetch //srv:bin" in prepare and "fetch //srv:unit" in prepare
    for manager in ("cmake", "meson", "bazel", "tox"):
        marker = base.failure_marker(manager, ".")
        assert f"touch {marker}" in prepare and f"test ! -f {marker}" in execute
    assert f"export TOX_WORK_DIR={tox.workdir('.')}" in execute

    # Fix 5, 7 & 8: sbt deduplication + verify checks, full test metadata in rewrite_argv, and unknown pilot safety.
    sbt_a = {"root": "jvm", "mode": "start", "runner": "sbt", "argv": ["sbt", "run"], "family": "sbt",
             "port": 8080, "declared_in": "jvm/build.sbt", "verify": []}
    sbt_b = {**sbt_a, "argv": ["sbt", "runMain Main"]}
    sbt_own = runner.restored(tmp_path, {"apps": [sbt_a, sbt_b], "toolchains": []})
    assert len(sbt_own["lines"]) == 1 and f"touch {base.failure_marker('sbt', 'jvm')}" in sbt_own["lines"][0]

    seen_entries: list[dict] = []

    class ProbeTech:
        @staticmethod
        def command_argv(entry: dict) -> list[str] | None:
            seen_entries.append(entry)
            return None

    with mock.patch.dict(preparation.TECHNOLOGIES, {"probe": ProbeTech}):
        module_runtime.test_lines(
            {"root": "svc", "verify": [{"root": "svc", "runner": "pytest", "path": "svc/test_a.py", "argv": ["pytest"]}]},
            0, {}, "/daodan/out",
        )
    assert seen_entries and seen_entries[0]["runner"] == "pytest" and seen_entries[0]["path"] == "svc/test_a.py"
    assert display.used({"pilot": "custom"}) is False and display.after_prepare([{"root": ".", "pilot": "custom"}]) == []

    # Fix 1: changing a specialist module in preparation/*.py invalidates app.explore's explore.json cache.
    record = {"starts": [{"root": ".", "mode": "dev", "runner": "npm", "argv": ["npm", "run", "dev"],
                          "port": 3000, "needs_build": False, "declared_in": "package.json#scripts.dev"}], "builds": []}
    calls: list[int] = []

    def fake_observe(_project, plan_arg, _folder, _engine=None, **_kw):
        calls.append(len(plan_arg["apps"]))
        return {"state": "ran", "apps": [], "gaps": []}

    manifest = tmp_path / "manifest.sqlite"
    runs_dir = tmp_path / "runs"
    cmake_file = Path(preparation.cmake.__file__).resolve()
    real_read_bytes = Path.read_bytes
    with mock.patch.object(dynamic_app, "observe", side_effect=fake_observe), \
            mock.patch.object(dynamic_app, "record", return_value=1):
        first = dynamic_app.explore(manifest, tmp_path, record, "snap-1", runs_dir)
        cached = dynamic_app.explore(manifest, tmp_path, record, "snap-1", runs_dir)
        with mock.patch.object(
            Path, "read_bytes",
            autospec=True,
            side_effect=lambda self: real_read_bytes(self) + b"\n# pin bump\n" if self.resolve() == cmake_file else real_read_bytes(self),
        ):
            invalidated = dynamic_app.explore(manifest, tmp_path, record, "snap-1", runs_dir)
    assert first.get("reused") is None and cached.get("reused") is True and invalidated.get("reused") is None
    assert len(calls) == 2


def test_python_jvm_and_node_specialists_handle_full_lifecycle_and_decouple_runner_completely(tmp_path):
    import ast
    from daodan.core.dynamic import runner
    from daodan.core.preparation import base, jvm, node, python, typelibs

    # Python specialist: packaged editable install, verify checks, version probes, and fallback_family ordering.
    (tmp_path / "svc").mkdir()
    (tmp_path / "svc" / "pyproject.toml").write_text(
        '[build-system]\nrequires = ["setuptools"]\n[project]\nname = "svc"\nversion = "0.1.0"\n',
        encoding="utf-8",
    )
    (tmp_path / "svc" / "uv.lock").write_text("version = 1\n", encoding="utf-8")
    record = {"units": [{"root": "svc", "kind": "python-project"}]}
    assert runner.family({"runner": "uvicorn", "root": "svc"}, record) == "python"
    assert runner.family({"runner": "uvicorn", "root": "other"}, record) is None
    assert runner.family({"runner": "npm", "root": "svc"}, record) == "node"

    # JVM specialist: the properties grammar read as `java.util.Properties.load` reads it, URL guard, pin overrides,
    # and providers.
    props_file = tmp_path / "gradle-wrapper.properties"
    props_file.write_text(
        "# comment ending with \\\n"
        "distributionUrl=https\\://services.gradle.org/distributions/gradle-8.10.2-bin.zip\n"
        "wrappedUrl=https\\://services.gradle.org/\\\n"
        "  distributions/gradle-8.10.2-all.zip\n"
        "custom\\=key : val\\=1 \nspaced value without separator\nescaped=https\\u003a//x\\tq\n",
        encoding="utf-8",
    )
    parsed_props = jvm.properties(props_file)[0]
    assert parsed_props["distributionUrl"] == "https://services.gradle.org/distributions/gradle-8.10.2-bin.zip"
    assert parsed_props["wrappedUrl"] == "https://services.gradle.org/distributions/gradle-8.10.2-all.zip"
    assert parsed_props["custom=key"] == "val=1 "  # `load` keeps a value's trailing white space
    assert parsed_props["spaced"] == "value without separator"  # white space separates a key too
    assert parsed_props["escaped"] == "https://x\tq"
    assert jvm.valid_distribution_url("gradle", parsed_props["distributionUrl"]) is True
    assert jvm.valid_distribution_url("gradle", parsed_props["wrappedUrl"]) is True
    assert jvm.valid_distribution_url("gradle", "https://evil.example/gradle-8.10.2-bin.zip") is False
    assert jvm.valid_distribution_url(
        "maven", "https://repo.maven.apache.org/maven2/org/apache/maven/apache-maven/3.9.9/apache-maven-3.9.9-bin.zip"
    ) is True
    assert jvm.valid_distribution_url(
        "maven", "https://repo.maven.apache.org/maven2/org/apache/maven/apache-maven/3.9.9/apache-maven-3.9.8-bin.zip"
    ) is False

    from unittest import mock
    from daodan.core.indexers import jvm as indexers_jvm

    jvm_proj = tmp_path / "jvm-pins"
    jvm_proj.mkdir()
    (jvm_proj / "pom.xml").write_text("<project/>", encoding="utf-8")
    seen_urls: list[str] = []
    with mock.patch.object(preparation, "TEMURIN", ("https://jdk.test/temurin.tar.gz", "aa" * 32)), \
            mock.patch.object(indexers_jvm, "MAVEN", ("0.test", "bb" * 32)), \
            mock.patch.object(preparation, "fetched", side_effect=lambda url, _sha, name: seen_urls.append(url) or Path(name)), \
            mock.patch.object(indexers_jvm, "fetched", side_effect=lambda url, target, _sha, **_kw: seen_urls.append(url) or target):
        built_inputs = indexers_jvm.builders(jvm_proj)
    assert "https://jdk.test/temurin.tar.gz" in seen_urls
    assert seen_urls == ["https://jdk.test/temurin.tar.gz"]
    assert set(built_inputs) == {preparation.JDK_IN}
    assert preparation.jvm.unwrapped(jvm_proj) == {"maven"}

    # Node specialist: YAML-parsed inline pnpm workspaces, NX/Turbo env, Corepack, and version probes.
    inline_ws = prepared({
        "package.json": {"name": "root"},
        "pnpm-lock.yaml": "",
        "pnpm-workspace.yaml": "packages: [packages/*]\n",
        **UI,
    })
    assert inline_ws["restores"] == {"pnpm": ["."]} and inline_ws["gaps"] == []
    assert runner.unprepared({"runner": "bun"}, [], "node") is None
    assert runner.unprepared({"runner": "bun"}, [{"tool": "bun", "version": "1.2.0"}], "node") is None

    py_app = {
        "root": "svc", "mode": "start", "runner": "uvicorn", "argv": ["uvicorn", "svc:app"],
        "family": "python", "port": 8000, "declared_in": "svc/pyproject.toml", "extras": ["web", "gui"],
        "needs_build": True,
        "build": {"root": "svc", "runner": "python", "argv": ["python", "manage.py", "collectstatic"],
                  "declared_in": "svc/pyproject.toml"},
        "verify": [],
    }
    mvn_app = {
        "root": "api", "mode": "start", "runner": "mvn", "argv": ["mvn", "spring-boot:run"],
        "family": "maven", "port": 8080, "declared_in": "api/pom.xml",
        "jvm": {"root": "api", "jdk": None, "toolchains": []},
        "verify": [{"root": "api", "runner": "mvn", "argv": ["mvn", "test"], "path": "api/pom.xml"}],
    }
    nx_app = {
        "root": "web", "mode": "start", "runner": "node", "argv": ["node", "dist/server.js"],
        "family": "node", "port": 4200, "declared_in": "web/package.json#scripts.start",
        "verify": [{"root": "web", "runner": "pnpm", "argv": ["pnpm", "nx", "test", "web"], "path": "web/package.json"}],
    }
    # the pre-map keeps a package's name as its file writes it (Renovate's `PyGObject`)
    declared = [{"ecosystem": "pypi", "name": "PyGObject", "declared_in": "svc/pyproject.toml#L4", "version": ">=3.50"},
                {"ecosystem": "pypi", "name": "pycairo", "declared_in": "elsewhere/pyproject.toml#L2"},
                {"ecosystem": "pypi", "name": "rich", "declared_in": "svc/pyproject.toml#L5"},
                {"ecosystem": "npm", "name": "pycairo", "declared_in": "svc/package.json"}]
    # the typelibs the sources of the environment that declares PyGObject ask, read from the syntax tree
    (tmp_path / "svc" / "window.py").write_text(
        'import gi\ngi.require_version("Gtk", "3.0")\ngi.require_version(r\'GtkSource\', "5")\n'
        'gi.require_version("Absent", "9")\ngi.require_version(name, "1")\ngi.require_version("Soup", f"{v}")\n'
        'gi.require_version(b"BytesNs", "1")\ngi.require_version("""Bad\nDAODAN-MISSING x@y""", "1")\n'
        'other.require_version("Adw", "1")\nrequire_version("Rsvg", "2.0")\n', encoding="utf-8")
    (tmp_path / "elsewhere").mkdir()
    (tmp_path / "elsewhere" / "window.py").write_text('import gi\ngi.require_version("Secret", "1")\n', encoding="utf-8")
    assert typelibs.asked(tmp_path, ["svc/window.py", "svc/pyproject.toml", "svc/gone.py", "../escape.py"]) == [
        "Absent-9.typelib", "Gtk-3.0.typelib", "GtkSource-5.typelib", "Rsvg-2.0.typelib"]  # the bare name too
    asked = python.source_builds(declared)
    assert asked == [{"name": "pygobject", "declared_in": "svc/pyproject.toml#L4"},
                     {"name": "pycairo", "declared_in": "elsewhere/pyproject.toml#L2"}]
    planned = {"apps": [py_app, mvn_app, nx_app], "toolchains": [], "source_builds": asked}
    custom_log = "/tmp/custom-daodan-restore.log"
    with mock.patch.object(preparation, "LOG", custom_log):
        own = runner.restored(tmp_path, planned)
        assert custom_log in preparation.restore("uv", ["svc"])
        # a start's Poetry restore is given the project's Python where no installed one is it; the tests' is as it was
        given = ('uv python find --no-managed-python > /dev/null 2>&1 || { { p=$(uv python find 2> /dev/null) || {'
                 ' UV_NO_PROGRESS=1 UV_PYTHON_DOWNLOADS=automatic uv venv -q "$(mktemp -d)" && p=$(uv python find); }; }'
                 ' && poetry env use "$p"; }; } && poetry install')
        assert given in preparation.restore("poetry", ["svc"], project_python=True)
        assert "uv python" not in preparation.restore("poetry", ["svc"])
        # the interpreter is the environment's, not the tests': a start no test verifies takes the same line
        for verified in (False, True):
            [line] = base.restore_manager_folders(preparation.restore, "poetry", [("svc", verified)], project_python=True)
            assert given in line
        assert "uv python" not in base.restore_manager_folders(preparation.restore, "poetry", [("svc", False)])[0]
        assert custom_log in preparation.rebuild("pnpm", ["web"])
        assert custom_log in base.guarded("make", ".", "make")
    prepare, execute = runner.build_scripts(planned, [], own)

    py_marker = base.failure_marker("uv", "svc")
    py_bin = python.python_interpreter("svc", "uv", "/work")
    assert all(custom_log in l and "/tmp/daodan-restore.log" not in l for l in own["lines"] if "uv " in l)
    assert not any(f"uv pip install -q --python {py_bin} --no-deps -e /work/svc" in l for l in own["lines"])
    # the extras the start names (the one installing its toolkit), with their dependencies and failure marker
    assert own["lines"][-1].startswith(f"uv pip install -q --python {py_bin} -e '/work/svc[gui,web]' ")
    assert f"touch {py_marker}" in own["lines"][-1] and f"--overrides {base.WITHOUT}" in own["lines"][-1]
    # unverified Poetry start still exposes releases.astral.sh, sets UV_ENV on extras, and deduplicates pycairo+pygobject APT packages
    (tmp_path / "po").mkdir()
    (tmp_path / "po" / "pyproject.toml").write_text('[build-system]\nrequires = ["poetry-core"]\n', encoding="utf-8")
    (tmp_path / "po" / "poetry.lock").write_text("", encoding="utf-8")
    po_app = {"root": "po", "mode": "run", "runner": "po", "argv": ["po"], "family": "python",
              "declared_in": "po/pyproject.toml", "extras": ["gui"]}
    po_own = python.plan(tmp_path, {
        "apps": [po_app],
        "source_builds": [{"name": "pycairo", "declared_in": "po/pyproject.toml#L1"},
                          {"name": "pygobject", "declared_in": "po/pyproject.toml#L2"}],
    })
    assert "releases.astral.sh" in po_own["hosts"]
    assert any(l.startswith("UV_PYTHON_DOWNLOADS=never UV_NO_PROGRESS=1 uv pip install -q ") and "-e '/work/po[gui]'" in l
               for l in po_own["lines"])
    po_setup = next(line for line in po_own["setup"] if "pycairo+pygobject@ubuntu" in line)
    install_cmd, verify_loop = po_setup.split(" && for pkg in ", 1)
    for pkg in ("libcairo2-dev", "pkg-config", "python3-dev"):
        assert install_cmd.count(pkg) == 1 and verify_loop.count(pkg) == 1
    # the system packages of a source build the environment's manifests declare (PyGObject's guide), from APT as root
    # before the restores; a distribution another folder declares brings none
    built = next(line for line in own["setup"] if "pygobject@ubuntu" in line)
    assert " ".join(python.SOURCE_BUILDS["pygobject"]) in built and "pycairo@" not in built
    # with the package of each typelib its sources ask; one the table does not hold is a line of the log
    assert " gir1.2-gtk-3.0 gir1.2-gtksource-5 gir1.2-rsvg-2.0 " in built
    assert "gir1.2-secret-1" not in built and "gir1.2-adw-1" not in built
    assert any("DAODAN-LIBRARIES Absent-9.typelib is in no single package" in line for line in own["setup"])
    assert own["keep_root"] and set(preparation.ARCHIVES) <= set(own["hosts"])
    assert prepare.index(built) < prepare.index(own["lines"][0])
    assert "setup" not in python.plan(tmp_path, {"apps": [py_app]})
    activation = python.activate(py_bin, "/work/svc")
    assert execute.count(activation) == 1
    assert execute.index(activation) < execute.index("timeout -k 30 900 python manage.py collectstatic")
    assert "step providers" in own["jvm"][0]
    assert node.NX_ENV in execute and "corepack enable" in prepare
    assert "DAODAN-VERSION 0 python" in execute and "DAODAN-VERSION 0 pip" in execute
    assert "DAODAN-VERSION 1 java" in execute and "DAODAN-VERSION 2 node" in execute

    # Hybrid Make module verified with pytest gets Python venv + check; bound-method specialist hooks do not raise TypeError.
    hybrid_make_py = {
        "root": "svc", "mode": "start", "runner": "make", "argv": ["make", "run"],
        "family": "make", "port": 8000, "declared_in": "svc/Makefile",
        "verify": [{"root": "svc", "runner": "pytest", "argv": ["python3", "-m", "pytest"], "path": "svc/pyproject.toml"}],
    }
    hybrid_own = runner.restored(tmp_path, {"apps": [hybrid_make_py], "toolchains": []})
    _hp_prep, hp_exec = runner.build_scripts({"apps": [hybrid_make_py], "toolchains": []}, [], hybrid_own)
    assert f"test ! -f {py_marker} && test -x {py_bin}" in hp_exec

    class BoundSpecialist:
        def used(self, _one: dict) -> bool:
            return True

        def plan(self, _project: Path, _planned: dict) -> dict:
            return {"lines": ["echo bound"]}

        def checks(self, _one: dict) -> list[str]:
            return ["test -f /ok"]

    bound = BoundSpecialist()
    assert base.plan_technology("bound", bound, tmp_path, {"apps": [py_app]}) == {"lines": ["echo bound"]}
    assert base.verify_checks(bound, py_app, "bound", {}) == ["test -f /ok"]
    assert preparation.lerna_major({"devDependencies": {"lerna": "^6.0.0"}}, ": : :\n- [bad", "pnpm-lock.yaml") == 6

    # Architectural decoupling: runner.py imports zero indexers, zero premap modules at top level, and zero non-JS observers.
    tree = ast.parse(Path(runner.__file__).read_text(encoding="utf-8"))
    observers = {"clang", "dotnet", "go", "jvm", "python", "rust"}
    for stmt in ast.walk(tree):
        if isinstance(stmt, ast.ImportFrom) and stmt.module:
            assert not stmt.module.startswith("daodan.core.indexers"), stmt.module
            if stmt.module == "daodan.core.dynamic":
                assert not ({alias.name for alias in stmt.names} & observers), [a.name for a in stmt.names]
    for stmt in tree.body:
        if isinstance(stmt, ast.ImportFrom) and stmt.module:
            assert not stmt.module.startswith("daodan.core.premap"), stmt.module


if __name__ == "__main__":  # recording a manager's answer, in a container only (Modal, or tests/modal_pytest.py's
    # image locally), as the restore runs packages' code:
    # modal run tests/modal_pytest.py --command "env PYTHONPATH=. python tests/test_codebase_map_preparation.py record pip"
    #   --fetch tests/fixtures/premap/restore/pip.json
    # yarn with the image's Node first on PATH (`env PATH=/opt/node-v24.22.3-linux-x64/bin:...`, Corepack is there);
    # dotnet with the SDK `premap.dotnet` names (`DOWNLOAD`) unpacked in /opt/dotnet, on PATH and as DOTNET_ROOT.
    import subprocess
    from tests.fixtures.premap.recording import require_container
    _, word, manager = sys.argv
    assert word == "record"
    assert manager in ("pip", "uv", "yarn", "dotnet"), (
        manager, "this recorder names the version of pip, uv, Yarn and .NET only")
    require_container("a manager's restore")
    line = preparation.restore(manager, ["good", "bad"])
    done = subprocess.run(["sh", "-c", line], cwd=ANSWERS / manager, capture_output=True, text=True, timeout=900)

    # under the restore's own exports, as it ran: .NET without ICU starts only with invariant globalization
    def said(command: str) -> str:
        before = preparation.RESTORES[manager].get("before") or ":"
        out = subprocess.run(["sh", "-c", f"{before}; {command}"], capture_output=True, text=True).stdout.strip()
        assert out, (manager, command)  # fails before writing: a recording names the version of what ran it
        return out
    # the version of what ran the restore: Corepack's Yarn on the image's Node, the .NET SDK, uv for pip and uv
    version = ({"yarn": "node " + said("node --version").removeprefix("v")} if manager == "yarn" else
               {"dotnet": said("dotnet --version")} if manager == "dotnet" else
               {"uv": said("uv --version").split()[1]})
    stored = {"versions": version, "image": "debian_slim python 3.13 (tests/modal_pytest.py)",
              "line": line, "result": {"returncode": done.returncode, "stdout": done.stdout, "stderr": done.stderr}}
    (ANSWERS / f"{manager}.json").write_text(json.dumps(stored, indent=1) + "\n", encoding="utf-8")


# --- the version rules of an expert (AGENTS.md «Regole per versione degli esperti») ---------------------------------

def test_the_node_expert_s_version_rules_set_a_variable_only_for_the_versions_in_their_range(tmp_path):
    """`node.VERSION_RULES`: Node resolves the package from the module's folder, npm's own semver judges its version,
    and the step's variable is set for a version in the range alone (Next.js before 16.5.0 sizes its workers by the
    machine's CPUs: CIRCLE_NODE_TOTAL, the CPUs given plus one), preserved for any other and where the package is not
    there. The lines run here on this machine's Node over package.json files this test writes: no project code."""
    import subprocess
    from daodan.core.preparation import node
    assert ("next", "<16.5.0", "CIRCLE_NODE_TOTAL", "$(( DAODAN_CPUS + 1 ))") in node.VERSION_RULES
    assert node.module_lines({"root": ".", "family": "python"}) == []
    lines = node.module_lines({"root": "apps/www", "family": "node"})
    assert len(lines) == 2 * len(node.VERSION_RULES) and "cd /work/apps/www" in lines[0], lines
    programs = shutil.which("node"), shutil.which("npm")
    if not all(programs) or os.name == "nt":
        pytest.skip("the lines need Node, npm and a POSIX shell on this machine")
    semver = Path(programs[1]).resolve().parents[1] / "node_modules/semver"
    if not (semver / "package.json").is_file():
        pytest.skip("this machine's npm does not carry its semver where the container's does")
    for name, version in (("old", "16.4.6"), ("new", "16.5.0"), ("none", None)):
        (tmp_path / name / "node_modules/next").mkdir(parents=True)
        if version:
            (tmp_path / name / "node_modules/next/package.json").write_text(json.dumps({"version": version}), "utf-8")
    seen = {}
    for name in ("old", "new", "none"):
        script = "\n".join(node.module_lines({"root": name, "family": "node"}))
        for told, here in ((f"{preparation.T}/node/bin/node", programs[0]),
                           (f"{preparation.T}/node/lib/node_modules/npm/node_modules/semver", str(semver)),
                           ("/work/", f"{tmp_path}/")):
            script = script.replace(told, here)
        done = subprocess.run(["bash", "-c", f'export DAODAN_CPUS=2 CIRCLE_NODE_TOTAL=99\n{script}\necho "${{CIRCLE_NODE_TOTAL:-unset}}"'],
                              capture_output=True, text=True, timeout=60)
        seen[name] = done.stdout.strip()
    assert seen == {"old": "3", "new": "99", "none": "99"}, seen


def test_a_jvm_step_on_a_declared_jdk_runs_the_mise_its_setup_installed_executable():
    """Measured on six projects of the corpus at 117b77a4 (jhipster-sample, kotlinconf, quarkus-super-heroes,
    robot-shop, spring-boot-admin, vaadin-crm): `/daodan/state/in/mise: Permission denied`, the input keeps the mode of
    the download. The setup installs it in `T/bin` with mode 755 (`mise.NEED`)."""
    from daodan.core.preparation import base, jvm, mise
    build = {"root": ".", "jdk": {"vendor": "ADOPTIUM", "version": "21"}}
    for bash in (jvm.script("prepare", "true", java=jvm.mise_version(build["jdk"])),
                 jvm.jvm_started(build, "java -version")):
        assert f"{base.T}/bin/mise where" in bash and f"{base.IN}/mise where" not in bash
    assert f"install -m 755 {base.IN}/mise {base.T}/bin/mise" in mise.NEED["setup"]


def test_a_fuzzy_version_and_a_precise_one_of_the_same_release_are_one_request_for_the_precise_one():
    """Measured at 117b77a4 on beekeeper-studio (node 24 beside v24.21.0) and bluesky-social-app (24.22 beside 24.22.1):
    `one version per tool per run`, and no module prepared. mise reads `node@24` as the newest 24.x (its fuzzy
    versions): the two ask the same, the precise one is installed. Two releases apart stay a conflict."""
    for order in ((("24", ".nvmrc"), ("v24.21.0", "package.json#engines")),
                  (("v24.21.0", "package.json#engines"), ("24", ".nvmrc"))):
        found = preparation.toolchains([{"tool": "node", "version": v, "declared_in": at} for v, at in order])
        assert found["gaps"] == [] and any("node@24.21.0" in line for line in found["lines"]), found
    found = preparation.toolchains([{"tool": "node", "version": "24.22", "declared_in": ".nvmrc"},
                                    {"tool": "node", "version": "24.22.1", "declared_in": "package.json#engines"}])
    assert found["gaps"] == [] and any("node@24.22.1" in line for line in found["lines"])
    apart = preparation.toolchains([{"tool": "node", "version": "24.22", "declared_in": ".nvmrc"},
                                    {"tool": "node", "version": "24.21.0", "declared_in": "package.json#engines"}])
    assert [gap["kind"] for gap in apart["gaps"]] == ["toolchain_unavailable"]
    assert preparation._fuzzy("temurin-21", "21") is None and preparation._fuzzy("1.2.3-rc1", "1.2") is None


def installed(stated):
    found = preparation.toolchains(stated)
    return [line.split(" install ")[1].split(" ")[0] for line in found["lines"] if " install " in line], found


def test_a_name_is_handed_to_mise_and_nvm_s_names_become_mise_s():
    """mise resolves `lts`, `lts/<line>` and `latest` itself (mise v2026.11.8, node.rs `get_aliases`), and rustup's
    channels through its Rust backend. nvm's `lts/*` (which mise reads only in an `.nvmrc` of its own) and `node`
    it does not take, nor setup-node's `current` and setup-go's `stable`: as mise's (`CHANNELS`). An image's tag that
    holds no version names a variant, never a release."""
    for version, asked in (("lts/*", "node@lts"), ("node", "node@latest"), ("lts/hydrogen", "node@lts/hydrogen"),
                           ("current", "node@latest")):
        names, found = installed([{"tool": "node", "version": version, "declared_in": ".nvmrc"}])
        assert names == [asked] and found["gaps"] == [] and found["files"] == [preparation.MISE]
    rustup = {"tool": "rust", "version": "stable", "declared_in": "rust-toolchain.toml"}
    assert installed([rustup])[0] == ["rust@stable"]
    # Fyne: the CI's `stable` beside the minimum of `go.mod`
    ci = {"tool": "go", "version": "stable", "declared_in": ".github/workflows/test.yml#jobs.lint.steps.1"}
    assert installed([ci])[0] == ["go@latest"]
    assert installed([{"tool": "go", "version": "1.22.0", "declared_in": "go.mod"}, ci])[1]["gaps"] == []
    for tag in ("lts-alpine", "current"):  # the gap names the tag as the file writes it
        names, found = installed([{"tool": "node", "version": tag, "declared_in": "web/Dockerfile"}])
        assert names == [] and [(gap["tool"], gap["version"]) for gap in found["gaps"]] == [("node", tag)]


def test_an_npm_range_is_the_newest_release_mise_lists_that_npm_s_semver_admits():
    """`engines` states a range: npm's own semver, in the npm of Daodan's pinned Node, picks the newest of mise's
    releases that satisfies it in the container, and mise installs that one. An x-range is a range."""
    from daodan.core.preparation import node
    for version, tool in ((">=20", "node"), ("20.x", "node"), ("^1.1", "bun")):
        names, found = installed([{"tool": tool, "version": version, "declared_in": "package.json#engines"}])
        [line] = [line for line in found["lines"] if " install " in line]
        assert names == [f'{tool}@"$v"'] and found["gaps"] == [] and preparation.NODE in found["files"]
        assert f"{preparation.T}/bin/mise ls-remote {tool} | " in line and node.SEMVER in line
        assert f"x {tool}@'\"$v\"' -- %s" in line and f"echo 'DAODAN-MISSING {tool}@{version}' >&2" in line
    said = "DAODAN-MISSING node@>=99 none of the releases mise lists satisfies >=99\nDAODAN-MISSING node@>=99\n"
    assert [gap["detail"] for gap in preparation.missing(said)] == ["node >=99: none of the releases mise lists "
                                                                     "satisfies >=99"]


def test_a_python_specifier_is_the_newest_cpython_the_pinned_uv_admits():
    """`requires-python` is PEP 440: the pinned uv judges it over the download list built into it (no network), and
    mise installs the newest final CPython it admits."""
    names, found = installed([{"tool": "python", "version": ">=3.10,<3.13", "declared_in": "pyproject.toml"}])
    [line] = [line for line in found["lines"] if " install " in line]
    assert names == ['python@"$v"'] and found["gaps"] == [] and preparation.UV in found["files"]
    assert ("uv python list --only-downloads --all-versions --output-format json --no-config --offline "
            "'>=3.10,<3.13' | python3 -I -c ") in line


def test_a_version_beside_a_range_is_installed_and_a_range_no_resolver_reads_is_a_gap():
    """The most specific request of a tool is installed: a version, then a name, then a range; one beside a more
    specific one is no second version. A range of a tool whose ranges no resolver reads is a gap that says so."""
    engines = {"tool": "node", "version": ">=20", "declared_in": "package.json#engines"}
    names, found = installed([engines, {"tool": "node", "version": "24", "declared_in": ".nvmrc"}])
    assert names == ["node@24"] and found["gaps"] == [] and found["files"] == [preparation.MISE]
    for channel, asked in (("lts/*", "node@lts"), ("latest", "node@latest")):
        names, found = installed([engines, {"tool": "node", "version": channel, "declared_in": ".nvmrc"}])
        assert names == ['node@"$v"'] and preparation.NODE in found["files"]
        [line] = [line for line in found["lines"] if " install " in line]
        assert f"mise latest {asked} | " in line and "'>=20'" in line and "exit 1" in line
    names, found = installed([{"tool": "node", "version": "lts/iron", "declared_in": ".nvmrc"},
                              {"tool": "node", "version": "20.19.0", "declared_in": ".node-version"}])
    assert names == ["node@20.19.0"] and found["gaps"] == []
    names, found = installed([{"tool": "ruby", "version": "~> 3.2", "declared_in": "Gemfile"}])
    assert names == [] and [gap["detail"] for gap in found["gaps"]] == [
        "ruby ~> 3.2: a range, and no resolver of ruby's ranges is wired"]


def test_a_turbo_task_keeps_the_run_s_proxy():
    """Turborepo's strict mode drops HTTP(S)_PROXY from a task: measured at 117b77a4 on heroui, react-email and
    karakeep (`EAI_AGAIN` under `turbo run`, no host asked). `loose` is its documented mode that passes them."""
    from daodan.core.preparation import node
    one = {"root": ".", "runner": "npx", "argv": ["npx", "--no", "turbo", "run", "dev"], "family": "node"}
    assert node.TURBO_ENV in node.execute_lines([one]) and "TURBO_ENV_MODE=loose" in node.TURBO_ENV


def test_kiri_resolves_a_prefix_and_a_narrower_constraint_together():
    for tool, target, request, first, second in (
        ("node", "20", ">=20.1.7 <20.2", ".nvmrc", "package.json#engines"),
        ("python", "3.12", ">=3.12.5,<3.13", ".python-version", "pyproject.toml"),
    ):
        stated = [{"tool": tool, "version": target, "declared_in": first},
                  {"tool": tool, "version": request, "declared_in": second}]
        for order in (stated, stated[::-1]):
            names, result = installed(order)
            assert result["gaps"] == [] and names == [f'{tool}@"$v"']
            line = result["lines"][-1]
            assert request in line and (("==3.12.*" in line) if tool == "python" else " 20)" in line)


def test_kiri_refuses_contradictory_pins_before_restore_and_runs_native_verification_before_install():
    from daodan.core.preparation import node

    def runtime(pin):
        stated = [{"tool": "node", "version": pin, "declared_in": ".nvmrc"},
                  {"tool": "node", "version": ">=20.1.7 <21", "declared_in": "package.json#engines"}]
        return node.plan_runtime(["."], {"npm": ["."]}, {}, lambda rel: "", stated)

    for pin in ("18", "20.1.6"):
        bad = runtime(pin)
        scope = bad["scopes"]["."]
        assert scope["conflict"] and bad["gaps"][0]["kind"] == "toolchain_unavailable"
        assert node.restore_scoped(scope, "npm ci") == ":" and node.verify(scope) == "false"
    good = runtime("20.1.8")
    assert good["gaps"] == []
    line = node.restore_scoped(good["scopes"]["."], "npm ci")
    assert line.index(node.SEMVER) < line.index("npm ci") and "DAODAN_RESTORE_FAILURE" in line
    assert node.pnpm(".", {".": {"engines": {"pnpm": ">=9"}}}, lambda rel: "lockfileVersion: '6.0'") == {"version": "9"}


def test_python_union_reaches_uv_as_separate_pep440_alternatives():
    names, found = installed([{"tool": "python", "version": "~3.12 || ^3.14", "declared_in": "pyproject.toml"}])
    assert names == ['python@"$v"'] and not found["gaps"]
    line = found["lines"][-1]
    assert ">=3.12,<3.13" in line and ">=3.14,<4" in line
    assert "uv python list --only-downloads --all-versions" in line


def test_offline_ranges_agree_with_npm_and_guard_the_real_restore_predicate(tmp_path):
    """Use npm's own semver in the Modal test image. Only a marker replaces the install command."""
    import subprocess
    from daodan.core import versions
    from daodan.core.preparation import node

    executable, npm = shutil.which("node"), shutil.which("npm")
    if not executable or not npm or os.name == "nt":
        pytest.skip("needs Node, npm and a POSIX shell")
    semver = Path(npm).resolve().parents[1] / "node_modules/semver"
    if not (semver / "package.json").is_file():
        pytest.skip("the installed npm does not bundle semver at this location")
    requests = ["^20.1.0", "~20.1", "20.1.x", "19 - 20.1", "19 || >=20.1.5 <20.1.8", "*",
                "^0.0.4", ">=20.1.7-rc.1 <20.1.7", ">=18 <23", "v20.1.7", "20.1.7+build"]
    releases = ["0.0.4", "0.0.5", "19.0.1", "20.1.7-rc.2", "20.1.7", "20.1.8", "20.2.0", "24.0.0"]
    pairs = [[v, r] for v in releases for r in requests]
    native = subprocess.check_output([executable, "-e",
        "const s = require(process.argv[1]); console.log(JSON.stringify(JSON.parse(process.argv[2])"
        ".map(([v,r]) => s.satisfies(v,r))))", str(semver), json.dumps(pairs)], cwd=tmp_path, timeout=20)
    for (release, spec), expected in zip(pairs, json.loads(native), strict=True):
        assert versions.admits("node", spec, release) == expected, (release, spec)

    for label, spec, ok in [("allowed", ">=1", True), ("rejected", "<1", False)]:
        scope = {"bin": str(Path(executable).parent), "required": ["node"], "failure": str(tmp_path / (label + ".failed")),
                 "declared": [{"tool": "node", "version": spec}]}
        command = node.restore_scoped(scope, "touch " + label)
        command = command.replace(node.SEMVER, str(semver)).replace(f"{node.T}/node/bin/node", executable)
        subprocess.run(["sh", "-c", command], check=True, cwd=tmp_path, timeout=20)
        assert (tmp_path / label).exists() == ok and Path(scope["failure"]).exists() != ok


def test_the_check_before_a_restore_lets_a_chosen_version_through_and_says_which_request_is_not_met(tmp_path):
    """The shell predicate itself, on this machine's Node, with a marker in the place of `npm ci`. `lts/argon` is the
    line of Node 4, never this one: beside a version it stops nothing, alone it does, and the gap names the file."""
    import subprocess
    from daodan.core.preparation import node

    executable, npm = shutil.which("node"), shutil.which("npm")
    if not executable or not npm or os.name == "nt":
        pytest.skip("needs Node, npm and a POSIX shell")
    semver = Path(npm).resolve().parents[1] / "node_modules/semver"
    if not (semver / "package.json").is_file():
        pytest.skip("the installed npm does not bundle semver at this location")
    here = subprocess.check_output([executable, "--version"], text=True).strip()
    major = here.removeprefix("v").partition(".")[0]
    other = str(int(major) + 1)
    line = {"tool": "node", "version": "lts/argon", "declared_in": "web/.nvmrc"}

    def ci(version, step=1):
        return {"tool": "node", "version": version, "root": "web",
                "declared_in": f".github/workflows/ci.yml#jobs.test.steps.{step}"}

    engines = {"tool": "node", "version": f">={major}", "declared_in": "web/package.json"}
    for number, (stated, bins, said) in enumerate((
        ([line, engines, ci(major), ci(major, 2)], executable, None),
        ([line, engines], executable, f"node {here} does not meet lts/argon of web/.nvmrc"),
        ([line, engines, ci(other)], executable, f"node {here} does not meet {other} of .github/workflows/ci.yml"),
        ([line], "/nowhere/node", "node is not installed: lts/argon of web/.nvmrc"),
    )):
        scope = node.plan_runtime(["web"], {"npm": ["web"]}, {}, None, stated)["scopes"]["web"]
        assert not scope["conflict"]
        scope = {**scope, "bin": str(Path(bins).parent), "failure": str(tmp_path / f"{number}.failed")}
        command = node.restore_scoped(scope, f"touch {number}.ran")
        command = command.replace(node.SEMVER, str(semver)).replace(f"{node.T}/node/bin/node", executable)
        done = subprocess.run(["sh", "-c", command], check=True, cwd=tmp_path, timeout=20, capture_output=True, text=True)
        gaps = preparation.log_gaps(done.stderr)
        assert (tmp_path / f"{number}.ran").exists() == (said is None) != Path(scope["failure"]).exists(), (stated, done)
        assert [(gap["kind"], gap["manager"], gap["path"], gap["detail"]) for gap in gaps] == (
            [("restore_failed", "npm", "web", said)] if said else []), (stated, gaps)


def test_uv_selects_the_latest_eligible_branch_of_a_python_union(tmp_path):
    """The offline uv catalog in the Modal image exercises the same command that runs in Kiri."""
    import subprocess
    from daodan.core.preparation import python
    uv = shutil.which("uv")
    if not uv or os.name == "nt":
        pytest.skip("needs uv and a POSIX shell")
    _, line = python.newest("python", ["~3.11 || ~3.13", ">=3.11.3"], "python", "")
    line = line.replace(python.UNPACK_UV, ":").replace(f"{python.T}/bin/uv", uv)
    actual = subprocess.check_output(["sh", "-c", line], cwd=tmp_path, text=True, timeout=30)
    assert actual.strip().startswith("3.13.")
