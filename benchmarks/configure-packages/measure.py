"""Whether a program of Ubuntu's archive configures, before and after Daodan installs what its build tool lacks.

    python benchmarks/configure-packages/measure.py [--variant KIND] [--menu] <source package> [...]

It needs Docker. Each project gets a container of its own from `preparation.IMAGE`, with the CMake, the Meson and the
Ninja step 4 pins. The project's code runs there alone: Ubuntu's source package, the configure step 4 runs
(`premap.cmake.SCRIPT`, `premap.meson.SETUP`), then `configure_packages.py` around the same configure. One JSON line for
each project. `--variant` measures it with one kind of evidence less or more (`variant.py`). `--menu` then runs the
program again with what step 4 gives it, the programs that the project's menu entries open: `menu` says which they are
(`opens`), which of them the configure built before (`built`) and builds now (`builds`), what was installed for them, in how
long, and the programs of any kind that are gone (`lost`).
`DOCKER_ARGS` holds more options of `docker run`, such as a proxy's.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from daodan.core import preparation  # noqa: E402
from daodan.core.premap import cmake, meson  # noqa: E402
from daodan.core.preparation import configure_packages, pkgconfig  # noqa: E402

TOOLS, WORKERS, SECONDS = "/tools", 5, 1500
HERE, PROGRAM = "benchmarks/configure-packages", "daodan/core/preparation/configure_packages.py"
SETUP = f"""set -e
[ -z "$HTTPS_PROXY" ] || printf 'Acquire::https::Proxy "%s";\\n' "$HTTPS_PROXY" > /etc/apt/apt.conf.d/99proxy
unset HTTP_PROXY http_proxy
sed -i 's/^Types: deb$/Types: deb deb-src/' /etc/apt/sources.list.d/ubuntu.sources
apt-get -qq update
mkdir -p {TOOLS}/bin {TOOLS}/python {preparation.ENV["HOME"]} && chown -R 65532:65532 {preparation.STATE} && cd {TOOLS}
curl -sSfL {cmake.DOWNLOAD[0][0]} | tar xz && mv cmake-*/ cmake
for url in {meson.DOWNLOAD[0][0]} {meson.DOWNLOAD[1][0]}; do
  curl -sSfLO "$url" && python3 -m zipfile -e "${{url##*/}}" python || exit 1
done
install -m 755 "$(find python -path '*scripts/ninja')" bin/ninja
printf '#!/bin/sh\\nPYTHONPATH={TOOLS}/python exec python3 -m mesonbuild.mesonmain "$@"\\n' > bin/meson
printf '%s' {shlex.quote(pkgconfig.WRAPPER)} > bin/pkg-config
chmod 755 bin/*
mkdir /src && cd /src && apt-get -qq source "$1" >&2 && cd */
"""
# The programs that the menu entries under this folder open (`premap.desktop_entries.programs`), one between two `/`.
MENU = """import importlib.util, sys; from pathlib import Path; from types import SimpleNamespace; sys.path.append("/repo")
spec = importlib.util.spec_from_file_location("desktop_entries", "/repo/daodan/core/premap/desktop_entries.py")
entries = importlib.util.module_from_spec(spec); spec.loader.exec_module(entries)
files = sorted(str(file) for file in Path().rglob("*.desktop*") if file.is_file())
print("/".join(entries.programs(SimpleNamespace(files=files, text=lambda rel: Path(rel).read_text("utf-8", "replace")))), end="")
"""
ONCE = 'chown -Rh 65532:65532 .; export TMPDIR=$(mktemp -d); chmod 777 "$TMPDIR"; ' \
       'setpriv --reuid=65532 --regid=65532 --clear-groups "$@"'


def container(package: str) -> str:
    name = f"daodan-configure-{package}"
    subprocess.run(["docker", "rm", "-f", name], capture_output=True)
    subprocess.run(["docker", "run", "-d", "--name", name, *shlex.split(os.environ.get("DOCKER_ARGS", "")),
                    "-v", f"{ROOT}:/repo:ro", preparation.IMAGE, "sleep", str(2 * SECONDS)], check=True, capture_output=True)
    return name


def inside(name: str, script: str, *words: str) -> subprocess.CompletedProcess:
    env = {**preparation.ENV, "PATH": f"{TOOLS}/bin:{TOOLS}/cmake/bin:{preparation.PATH}"}
    return subprocess.run(["docker", "exec", *(f"--env={key}={value}" for key, value in env.items()), name, "sh", "-c",
                           script, "sh", *words], capture_output=True, text=True, errors="replace", timeout=SECONDS)


def measure(package: str, variant: str | None, menu: bool) -> dict:
    name = container(package)
    try:
        ready = inside(name, SETUP + "pwd; [ ! -f meson.build ] || echo meson", package)
        if ready.returncode:
            return {"package": package, "error": ready.stderr[-600:]}
        folder, *tool = ready.stdout.split()
        # Meson where the project has both, as the Ubuntu package's own rules mostly do
        argv = ["sh", "-c", meson.SETUP] if tool else ["sh", "-c", cmake.SCRIPT, "cmake", "", "root"]
        before = inside(name, f"cd {folder} && {ONCE}", *argv)
        program = f"{HERE}/variant.py {variant}" if variant else PROGRAM

        def rounds(opens: str) -> tuple[dict, subprocess.CompletedProcess]:
            began = time.time()
            done = inside(name, f'cd {folder} && python3 -I /repo/{program} . /repo/daodan/data "$@"', opens, *argv)
            last = done.stdout.rpartition(configure_packages.MARK)[2]
            said = json.loads(last) if last.strip().startswith("{") else {"error": done.stderr[-600:]}
            return {**said, "seconds": round(time.time() - began)}, done

        said, done = rounds("")
        if menu and said.get("configured"):
            built = configure_packages.programs(inside(name, f"cd {folder} && {ONCE}", *argv).stdout)
            opens = set(filter(None, inside(name, f'cd {folder} && python3 -I -c "$1"', MENU).stdout.split("/")))
            said["menu"] = {"opens": sorted(opens), "built": sorted(opens & built)}
            if not opens <= built:  # else Daodan does not run it (`container_runner`)
                more, _ = rounds("/".join(opens - built))
                now = configure_packages.programs(inside(name, f"cd {folder} && {ONCE}", *argv).stdout)
                said["menu"] |= {"builds": sorted(opens & now), "lost": sorted(built - now), **more}
        lines = [line.strip() for line in done.stderr.splitlines() if line.strip()]
        error = max((n for n, line in enumerate(lines) if "CMake Error" in line or "ERROR:" in line), default=None)
        return {"package": package, "tool": "meson" if tool else "cmake", "before": before.returncode == 0, **said,
                **({} if said.get("configured") or error is None else {"stopped": " ".join(lines[error:error + 5])[:400]})}
    finally:
        subprocess.run(["docker", "rm", "-f", name], capture_output=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("--variant", choices=("without-package", "without-module", "without-program", "with-library", "with-scan"))
    parser.add_argument("--menu", action="store_true", help="then run it for the programs that the project's menu entries open")
    parser.add_argument("packages", nargs="+")
    asked = parser.parse_args()
    with concurrent.futures.ThreadPoolExecutor(WORKERS) as pool:
        for done in concurrent.futures.as_completed([pool.submit(measure, one, asked.variant, asked.menu) for one in asked.packages]):
            print(json.dumps(done.result()), flush=True)


if __name__ == "__main__":
    main()
