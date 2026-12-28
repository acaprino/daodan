"""Historical measurement of tool resolution, installation and invocation in clean Kiri containers."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

PROBES = {
    "node": "node --version", "go": "go version", "python": "python3 --version", "java": "java -version",
    "ruby": "ruby --version", "rust": "rustc --version", "dotnet": "dotnet --version", "swift": "swift --version",
    "zig": "zig version", "bun": "bun --version", "deno": "deno --version", "cmake": "cmake --version",
    "ant": "ant -version", "sbt": "sbt --script-version", "clojure": "clojure -Sdescribe",
    "tox": "tox --version",
    "just": "just --version", "task": "task --version", "meson": "meson --version", "poetry": "poetry --version",
    "pnpm": "pnpm --version", "yarn": "yarn --version", "npm": "npm --version",
    "helm": "helm version --short", "ninja": "ninja --version",
    "conan": "conan --version", "vcpkg": "vcpkg version", "arm-none-eabi": "arm-none-eabi-gcc --version",
    "bazel": "bazel --version", "uv": "uv --version", "maven": "mvn --version", "gradle": "gradle --version",
}
DRIVER = "/repo/benchmarks/module-runtime/toolchain_releases.py"


PROJECTS = ("python", "npm", "pnpm", "yarn", "maven", "gradle", "ant", "uv", "poetry",
            "arm-none-eabi", "conan", "vcpkg")


def workload(project: Path, tool: str):
    """Run the generated restore or JVM setup, then execute a small project's own command."""
    from daodan.core import preparation as prep

    if tool == "arm-none-eabi":
        (project / "firmware.c").write_text("int sample(int a) { return a + 1; }\n")
        return (prep.toolchains([], required=[tool]),
                "arm-none-eabi-gcc -mcpu=cortex-m4 -c firmware.c -o /tmp/firmware.o"
                " && test -s /tmp/firmware.o && arm-none-eabi-gcc --version")
    if tool in ("conan", "vcpkg"):
        (project / "CMakeLists.txt").write_text("cmake_minimum_required(VERSION 3.16)\nproject(sample NONE)\n")
        if tool == "vcpkg":
            (project / "vcpkg.json").write_text(json.dumps({
                "name": "sample", "version": "1", "dependencies": ["vcpkg-cmake"],
                "builtin-baseline": "9eec002df1cd109f8f104cd966a763daf9751489"}))
        else:
            (project / "conanfile.txt").write_text("[generators]\nCMakeToolchain\n")
        plan = prep.toolchains([], required=[tool, "cmake"])
        restore = prep.cmake.managed_restores(project, ["."])["."]
        plan["lines"] += [restore["line"], f'test -s {restore["init"]}']
        return plan, f'cmake -C {restore["init"]} -S . -B /tmp/build >&2 && {PROBES[tool]}'
    if tool in ("uv", "poetry"):
        from daodan.core.dynamic import runner

        (project / "pyproject.toml").write_text(
            '[project]\nname="sample"\nversion="1.0"\nrequires-python=">=3.12"\ndependencies=[]\n')
        (project / f"{tool}.lock").touch()
        (project / "check.py").write_text("import sys\nassert sys.prefix != sys.base_prefix\nprint(sys.version)\n")
        planned = {"apps": [{"root": ".", "family": "python", "runner": "python", "argv": ["python", "check.py"]}]}
        restore = runner.restored(project, planned)
        assert restore["project_tools"] == [tool]
        plan = runner.chains(planned, restore["project_tools"])
        plan["files"].extend(restore["files"])
        # Generate the fixture lock with the selected manager inside Kiri, before the normal restore.
        plan["lines"] = [*restore["setup"], *plan["lines"], f"rm {tool}.lock && {tool} lock", *restore["lines"]]
        return plan, f'{tool} --version && {restore["interpreters"]["."]} check.py'
    if tool == "python":
        (project / "requirements.txt").write_text("# pure stdlib\n")
        (project / "check.py").write_text("import sys\nassert sys.prefix != sys.base_prefix\nprint(sys.version)\n")
        plan = prep.toolchains([], required=["python"])
        plan["files"].append(prep.UV)
        plan["lines"] += [prep.UNPACK_UV, prep.restore("pip", ["."], project_python=True)]
        return plan, f'{prep.python.venv(".")}/bin/python check.py'
    if tool in ("npm", "pnpm", "yarn"):
        (project / "package.json").write_text(json.dumps({
            "name": "example", "private": True, "scripts": {"check": "node -p process.version"}}))
        plan = prep.node.plan_runtime(["."], {tool: ["."]}, {".": {}}, None, [])
        scope = plan["scopes"]["."]
        plan["files"].append(prep.NODE)
        plan["lines"] = [*prep.setup(["node"])["lines"], *plan["lines"],
                         prep.node.restore_scoped(scope, prep.restore(tool, ["."], unlocked=tool != "npm", scoped=True))]
        prefix = prep.node.prefix(scope)
        return plan, (f"{prep.node.verify(scope)} && {prefix}{tool} --version && "
                      f"{prefix}{tool} run check")
    build = {
        "maven": ("pom.xml", "<project><modelVersion>4.0.0</modelVersion><groupId>example</groupId>"
                  "<artifactId>app</artifactId><version>1</version></project>", "mvn -o -q validate"),
        "gradle": ("build.gradle", "tasks.register('check') {}\n", "gradle -q --offline --no-daemon check"),
        "ant": ("build.xml", '<project default="check"><target name="check"/></project>', "ant -q"),
    }
    name, text, command = build[tool]
    (project / name).write_text(text)
    plan = prep.jvm.jdks(None, [], prep.jvm.unwrapped(project, tool))
    plan["files"].append((*prep.TEMURIN, Path(prep.JDK_IN).name))
    plan["lines"] = [prep.jvm.script("prepare", "exit 0", setup="\n".join(plan["lines"]) + "\n", java="latest")]
    return plan, prep.jvm.script("execute", f"{command} && {PROBES[tool]} && java -version", java="latest")


def measure(case: str) -> dict:
    from daodan.core import container, egress, preparation as prep

    tool, _, request = case.partition("@")
    project = Path("/work") / case
    project.mkdir(parents=True)
    (project / "README.txt").write_text("Isolated project tool probe\n")
    stated = [{"tool": tool, "version": request}] if request else []
    required = [tool]
    if tool in ("gradle", "maven", "ant", "sbt", "clojure"):
        required.append("java")
    if tool in ("pnpm", "yarn", "npm"):
        required.append("node")
    probe = PROBES[tool]
    if sys.argv[1] == "project":
        plan, probe = workload(project, tool)
    elif sys.argv[1] == "bundled":
        plan = prep.setup([tool])
        if tool == "java":
            plan = {"files": [(*prep.TEMURIN, prep.JDK_IN.rsplit("/", 1)[1])],
                    "lines": [prep.UNPACK_JDK], "hosts": ()}
        elif tool == "bun":
            plan = prep.setup(["node"])
            plan["lines"].append(prep.BUN_INSTALL)
    else:
        plan = prep.toolchains(stated, required=required)
    setup = "\n".join(["set -eu", f'mkdir -p {prep.T}/bin "$HOME"', *plan["lines"]])
    if sys.argv[1] == "stable" and tool == "rust":
        setup += "\nrustup component add rust-src"
    shell = "bash" if sys.argv[1] == "project" else "sh"
    commands = [
        dict(tool=tool, cwd=".", phase="prepare", env=prep.ENV, argv=[shell, "-c", setup]),
        dict(tool=tool, cwd=".", phase="execute", env=prep.ENV, argv=[shell, "-c", probe]),
    ]
    start = time.monotonic()
    with egress.analysis(str(project), allow_all_hosts=True):
        result = container.run_commands(
            project, commands, image=prep.IMAGE, out_dir=project.parent / (case + ".out"),
            env=prep.ENV, registries=container.REGISTRIES + plan["hosts"],
            inputs=lambda: {f"{prep.IN}/{name}": prep.fetched(url, sha, name) for url, sha, name in plan["files"]},
            timeout=90, prepare_timeout=360,
        )
        answers = egress.answered(str(project))
    setup, execution = [*(result.get("results") or ()), {}, {}][:2]
    ok = setup.get("returncode") == execution.get("returncode") == 0
    output = (execution.get("stdout", "") or execution.get("stderr", "")).strip()
    if not ok:
        print("DETAIL", case, result.get("cause"), setup.get("stderr", "")[-850:], execution.get("stderr", "")[-300:])
    installed = dict(line.split(" ", 1)[1].split("@", 1) for line in setup.get("stderr", "").splitlines()
                     if line.startswith("DAODAN-RESOLVED ") and "@" in line)
    resolved = installed.get(tool, request or None)
    if sys.argv[1] == "project" and tool in ("npm", "pnpm", "yarn"):
        ok = ok and bool(installed.get("node")) and output.endswith("v" + installed.get("node", ""))
        if tool != "npm":
            resolved = output.splitlines()[0] if output else None  # Corepack reports its installed release.
    if sys.argv[1] == "project" and tool in ("uv", "poetry"):
        ok = ok and bool(installed.get("python")) and any(
            line.startswith(installed["python"] + " ") for line in output.splitlines()[1:])
    if sys.argv[1] != "bundled":
        ok = ok and bool(resolved) and resolved.casefold() in output.casefold()
    if not ok:
        print("OBSERVED", tool, repr(output[:200]))
    return {"case": case, "resolved": resolved, "ok": ok, "seconds": round(time.monotonic() - start, 2),
            "version": output[:220] if ok else None, "decisions": answers}


if __name__ == "__main__":
    failures = 0
    for case in sys.argv[2:]:
        row = measure(case)
        print("RESULT", json.dumps(row), flush=True)
        failures += not row["ok"]
    sys.exit(bool(failures))
else:
    from concurrent.futures import ThreadPoolExecutor

    import modal
    import modal_corpus

    image = modal_corpus.image.add_local_file(__file__, DRIVER, copy=True)
    app = modal.App("daodan-toolchain-releases", image=image)

    def batch(cases):
        box = modal.Sandbox.create(app=app, image=image, runtime="vm", cpu=4, memory=16384, timeout=2200)
        try:
            process = box.exec("env", "PYTHONPATH=/repo", "python", "-Bu", DRIVER, *cases)
            for line in process.stdout:
                print(line, end="", flush=True)
            process.wait()
            if process.returncode:
                raise RuntimeError(f"Failed probes in {cases}. {process.stderr.read()[-800:]}")
        finally:
            box.terminate()

    @app.local_entrypoint()
    def run(cases: str = "", jobs: int = 4, bundled: bool = False, projects: bool = False):
        mode = "bundled" if bundled else "stable"
        if projects:
            mode = "project"
        if (projects and bundled) or not 1 <= jobs <= 4:
            raise ValueError("Choose one mode and one to four parallel jobs")
        allowed = PROJECTS if projects else PROBES
        tests = cases.split() or list(allowed)
        for case in tests:
            tool, sep, version = case.partition("@")
            if tool not in allowed or (sep and mode != "stable"):
                raise ValueError(f"Unsupported tool or exact version {case!r}")
            if not sep:
                continue
            parts = version.lower().replace(".rel", ".") if tool == "arm-none-eabi" else version
            if tool == "vcpkg":
                parts = version.replace("-", ".")
            if not all(n.isdigit() for n in parts.split(".")):
                raise ValueError(f"Unsupported tool or exact version {case!r}")
        if len(tests) != len(set(tests)):
            raise ValueError("Use unique tool requests")
        with ThreadPoolExecutor(max_workers=jobs) as pool:
            list(pool.map(batch, [[mode, *tests[i::jobs]] for i in range(min(jobs, len(tests)))]))
