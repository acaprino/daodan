#!/usr/bin/env bash
# Pairs of candidate.py in Ubuntu under WSL 2, as root, one list at a time. Everything stays in /root/mercury-kiri.
# No list starts during a `prepare`, and no `prepare` during a list: each side reads the driver's files again.
#
#   bash wsl.sh prepare COMMIT   the driver at a full commit of Daodan, Python 3.13, the workflow's requirements
#   bash wsl.sh run LIST         the pairs a file names, ab-CASE or ba-CASE; started again, only those still missing
#   bash wsl.sh status           whether a list or a prepare is at work, and the end of the list's output
#   bash wsl.sh stop             end the list and the side at work, whose pair is measured again by the next run
#
# WSL shuts an idle distribution down, after 15 seconds unless told otherwise, and a service does not keep it alive:
# `instanceIdleTimeout` in https://learn.microsoft.com/windows/wsl/wsl-config and
# https://devblogs.microsoft.com/commandline/systemd-support-is-now-available-in-wsl.
# A list that outlives the terminal therefore keeps a wsl.exe of its own:
#
#   Start-Process -WindowStyle Hidden wsl.exe '-u root -e bash /root/mercury-kiri/wsl.sh run /root/mercury-kiri/pairs.txt'
set -euo pipefail
umask 022 # Kiri refuses a folder that others can write

home=${MERCURY_KIRI_HOME:-/root/mercury-kiri}
here=$home/driver/benchmarks/mercury-kiri
# WSL appends the PATH of Windows: a pair finds the programs of Linux alone.
export PATH=$home/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin

# The system frees the lock when this process ends, however it ends.
alone() {
    exec 9>"$home/lock"
    flock -n 9 || { echo "a list or a prepare is already at work" >&2 && exit 3; }
    echo $$ >"$home/pid"
}

prepare() {
    [[ ${1-} =~ ^[0-9a-f]{40}$ ]] || { echo "prepare needs the full commit of the driver" >&2 && exit 2; }
    mkdir -p "$home/bin"
    alone
    [ -d "$home/driver" ] || git init -q "$home/driver"
    git -C "$home/driver" fetch -q --depth=1 https://github.com/acaprino/daodan.git "$1"
    git -C "$home/driver" checkout -q --detach --force "$1"
    [ -x "$home/bin/uv" ] || curl -LsSf https://astral.sh/uv/0.11.28/install.sh | UV_UNMANAGED_INSTALL="$home/bin" sh
    export UV_PYTHON_INSTALL_DIR="$home/python" UV_CACHE_DIR="$home/uv"
    uv venv -q --allow-existing --managed-python --python 3.13 "$home/venv"
    # What the `tests` job of windows-containers.yml installs.
    uv pip install -q --python "$home/venv/bin/python" pytest pytest-timeout "keyring>=25" hypothesis==6.177.1 \
        tree-sitter-python==0.25.0 -r "$home/driver/daodan/core/requirements.txt"
    "$home/venv/bin/python" --version
    git -C "$home/driver" log -1 --format='%H %s'
}

run() {
    [ -s "${1-}" ] || { echo "run needs a file with the pairs" >&2 && exit 2; }
    alone
    pkill -f "$here/side.py" || true # what a driver that was killed left at work would share the clock with this list
    exec "$home/venv/bin/python" -B "$here/candidate.py" --work "$home/work" --out "$home/out" \
        --runner "${MERCURY_KIRI_RUNNER:-aws-serial}" "@$1" >>"$home/run.log" 2>&1
}

status() {
    if flock -n "$home/lock" true; then echo "no list at work"; else echo "at work, process $(cat "$home/pid")"; fi
    tail -n 30 "$home/run.log"
}

stop() {
    flock -n "$home/lock" true || kill "$(cat "$home/pid")"
    flock -w 120 "$home/lock" true
}

case ${1-} in
prepare | run | status | stop) "$@" ;;
*) sed -n '2,9p' "$0" && exit 2 ;;
esac
