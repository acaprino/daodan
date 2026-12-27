"""The system libraries that the go command names for real programs with a window, and their Ubuntu packages.

    python benchmarks/window-starts/go_libraries.py

`README.md` beside this file says what the answers are for. Each project is taken at its commit in a container of
Daodan's image, by Docker, which has the packages that Daodan gives every program in Go with a window (`display.DESKTOP`).
There Daodan's own command runs (`preparation.go.native_libraries`). It compiles nothing. One JSON line for each project.
Behind a proxy with its own certificates, `DOCKER_ARGS` gives them to the container.
"""
from __future__ import annotations

import concurrent.futures
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from daodan.core import preparation  # noqa: E402
from daodan.core.preparation import display, go, libraries, pkgconfig  # noqa: E402

PROJECTS = {
    "https://github.com/dweymouth/supersonic": "f28980f8d79d0c6b43d43b512c99d84a66632e47",
    "https://github.com/FyshOS/fynedesk": "03925941b8a6d35c7676a0e03c6349933dce3a8e",
    "https://github.com/pwiecz/portal_patterns": "cc504e217bb1590fe3d4f96f91e1718d8aee7853",
    "https://github.com/mirzakhany/chapar": "e10f0431a941e2a4669d8e5f6442964533b71fff",
    "https://github.com/crypto-power/cryptopower": "8c4ca8b64d23d77a2503f7a79e72fe39442f87c2",
    "https://github.com/ErikKalkoken/evebuddy": "559f633baf47036983d0264ed0b98255efb01612",
    "https://github.com/dominikh/gotraceui": "bfc5b70255cae54a74929a1e2394d57d4a3bc9d8",
    "https://github.com/Jacalz/rymdport": "be999beb9fb78d614adf486b59ea8b52fc6815fa",
    "https://github.com/andydotxyz/slydes": "8e7014cf42643f3c812baec9640ca26a6229ee8a",
    "https://github.com/fyne-io/terminal": "36aa74c8d581d604fad8e2640fb4f601b793cf6f",
}
[COMMAND] = go.native_libraries([{"root": ".", "surface": "desktop", "family": "go"}])
SCRIPT = f"""set -e; exec 3>&1 >&2
[ -z "$HTTPS_PROXY" ] || printf 'Acquire::https::Proxy "%s";\\n' "$HTTPS_PROXY" > /etc/apt/apt.conf.d/99proxy
sed -i 's|http://|https://|' /etc/apt/sources.list.d/ubuntu.sources
apt-get -qq update && DEBIAN_FRONTEND=noninteractive apt-get -qq install -y --no-install-recommends \
{' '.join(display.DESKTOP['go'])}
mkdir -p {preparation.IN} && cp /repo/daodan/core/preparation/native_libraries.py {preparation.IN}/
curl -sSfL {go.ARCHIVE[0]} | tar xz -C /usr/local && export PATH=/usr/local/go/bin:$PATH GOTOOLCHAIN=local
git init -q /work && cd /work && git fetch -q --depth 1 "$1" "$2" && git checkout -q FETCH_HEAD && go mod download
{COMMAND} >&3
"""


def measure(url: str, commit: str) -> dict:
    done = subprocess.run(["docker", "run", "--rm", *shlex.split(os.environ.get("DOCKER_ARGS", "")), "-v", f"{ROOT}:/repo:ro",
                           preparation.IMAGE, "bash", "-c", SCRIPT, "bash", url, commit],
                          capture_output=True, text=True, errors="replace")
    if done.returncode:
        return {"project": url, "error": done.stderr[-600:]}
    names, modules = done.stdout.split(), pkgconfig.table()
    owners = libraries.packages(names)
    return {"project": url, "lacks": {name: owners[name] or modules.get(name.removesuffix(".pc"), []) for name in names}}


if __name__ == "__main__":
    with concurrent.futures.ThreadPoolExecutor(5) as pool:
        for said in pool.map(measure, PROJECTS, PROJECTS.values()):
            print(json.dumps(said), flush=True)
