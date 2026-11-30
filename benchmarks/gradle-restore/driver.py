"""Runs INSIDE the VM Sandbox of `modal_restore.py`, where a real Docker daemon answers: one Gradle project, prepared as its
tests are (`indexers.jvm.script`, `jvm.builders`), runs the restore's own command (`preparation.RESTORES["gradle"]`) in
Daodan's container and then asks Gradle about what it could not resolve. Prints `RESULT <json>`: the configurations with a
`FAILED` line, Gradle's own words on the first module that failed there (`dependencyInsight`), the configurations it says
are resolvable, the hosts the proxy refused."""
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path[:0] = ["/daodan/map/core"]
os.environ["PATH"] = "/opt/docker:" + os.environ["PATH"]
os.environ.pop("DAODAN_CONTAINER", None)

from daodan.core import container  # noqa: E402
from daodan.core import egress  # noqa: E402
from daodan.core import preparation  # noqa: E402
from daodan.core.indexers import jvm  # noqa: E402

# The proxy of the run says, beside what it always does, who ended each tunnel, how long it lived, and how many threads it
# had; a connection it has no thread for. This benchmark's copy of the script alone: nothing of the proxy's rules changes.
SAYING = (
    ("""def relay(a, b):
    try:""", """PEAK = [0]
def said(kind, **more):
    try:
        memory = int(open("/sys/fs/cgroup/memory.peak").read())
    except (OSError, ValueError):
        memory = None
    print("@@diag " + json.dumps({"kind": kind, "at": round(time.time(), 2), "threads": threading.active_count(),
                                  "memory": memory, **more}), flush=True)
def relay(a, b):
    begun, sent, end = time.time(), [0, 0], "error"
    try:"""),
    ("""            if not ready:
                return
            for side in ready:
                data = side.recv(65536)
                if not data:
                    return
                (b if side is a else a).sendall(data)
    except OSError:
        pass
    finally:""", """            if not ready:
                end = "idle"
                return
            for side in ready:
                data = side.recv(65536)
                if not data:
                    end = "client" if side is a else "upstream"
                    return
                sent[side is b] += len(data)
                (b if side is a else a).sendall(data)
    except OSError as problem:
        end = "error " + repr(problem)[:80]
    finally:
        said("tunnel", end=end, seconds=round(time.time() - begun, 1), up=sent[0], down=sent[1])"""),
    ("""    head = b""
    while b"\\r\\n\\r\\n" not in head""", """    if threading.active_count() > PEAK[0]:
        PEAK[0] = threading.active_count()
        said("peak")
    head = b""
    while b"\\r\\n\\r\\n" not in head"""),
    ("""        connection.close()
""", """        said("nothread")
        connection.close()
"""),
)
for old, new in SAYING:
    if container.PROXY_SCRIPT.count(old) != 1:
        raise SystemExit(f"the proxy's script holds {container.PROXY_SCRIPT.count(old)} times {old!r}")
    container.PROXY_SCRIPT = container.PROXY_SCRIPT.replace(old, new)
if len(sys.argv) > 2:  # the proxy's `--pids-limit`, the one variable this run changes
    own_cli = container.cli

    def cli(engine, *args, **more):
        words = list(args)
        if words[:1] == ["create"] and "--pids-limit" in words and words[words.index("--pids-limit") + 1] == str(container.PROXY_PIDS):
            words[words.index("--pids-limit") + 1] = sys.argv[2]
        return own_cli(engine, *words, **more)
    container.cli = cli
logs: list[str] = []
own_refused = egress.refused


def refused(log, *rest):
    logs.append(log)
    return own_refused(log, *rest)


egress.refused = refused
project, out = Path("/work/project"), Path("/runs/out")
source = json.loads(Path("/work/real/source.json").read_text(encoding="utf-8"))
project.mkdir(parents=True)
for command in (["git", "init", "-q"], ["git", "remote", "add", "origin", source["repo"]],
                ["git", "fetch", "-q", "--depth", "1", "origin", source["commit"]], ["git", "checkout", "-q", "FETCH_HEAD"]):
    subprocess.run(command, cwd=project, check=True)
LINE = preparation.RESTORES["gradle"]["line"]
# Gradle prints `<configuration>[ - description]`, then its tree: the last line that starts with a letter names the
# configuration of a FAILED line. A report's lines have no grammar.
COLD = LINE.replace(" -q ", " --info ")  # the same command, saying what it asks and what it is answered
WHY = f"gradle --no-daemon --console=plain -q --init-script {preparation.IN}/why.gradle daodanWhy"  # Gradle's reasons
# one invocation resolves a configuration once: after `dependencies`, the reasons are those of its own FAILED lines
BOTH = WHY.replace(" daodanWhy", " dependencies daodanWhy")
PREPARE = {"why": WHY, "both": BOTH}.get(sys.argv[1] if sys.argv[1:] else "", COLD) + r""" > $OUT/dependencies.txt 2> $OUT/dependencies.err; echo $? > $OUT/dependencies.code
grep -hE 'Failed to get resource|Could not (GET|HEAD|resolve|download)|status code|timed out|reset|refused|Too Many|SSL|Proxy' \
  $OUT/dependencies.txt $OUT/dependencies.err | cut -c1-300 | sort | uniq -c | sort -rn > $OUT/said.txt
grep -hE '^DAODAN-WHY' $OUT/dependencies.txt | cut -f4 | sort | uniq -c | sort -rn | head -n 60 > $OUT/why.txt
grep -h '^DAODAN-SEEN' $OUT/dependencies.txt > $OUT/seen.txt
grep -hE '^DAODAN-WHY' $OUT/dependencies.txt | cut -f2 | sort | uniq -c | sort -rn > $OUT/why-configurations.txt
grep -cE '^Downloading ' $OUT/dependencies.txt > $OUT/downloads.count
grep -nE -m1 -B6 -A14 'Failed to get resource|Could not (GET|HEAD)|status code' $OUT/dependencies.txt | cut -c1-260 > $OUT/first.txt
grep -E ' FAILED$' $OUT/dependencies.txt | grep -oE '[A-Za-z0-9._-]+:[A-Za-z0-9._-]+' | sort | uniq -c | sort -rn > $OUT/modules.txt
""" + LINE + r""" > $OUT/again.txt 2>&1; grep -c ' FAILED$' $OUT/again.txt > $OUT/again.count
awk '/^[A-Za-z]/ { c = $1 } / FAILED$/ { print c }' $OUT/dependencies.txt | sort | uniq -c > $OUT/failed.txt
while read -r n c; do
  m=$(awk -v want="$c" '/^[A-Za-z]/ { c = $1 } / FAILED$/ && c == want { print; exit }' $OUT/dependencies.txt \
      | grep -oE '[A-Za-z0-9._-]+:[A-Za-z0-9._-]+' | head -n 1)
  gradle --no-daemon --console=plain -q dependencyInsight --configuration "$c" --dependency "$m" \
    > "$OUT/insight-$c.txt" 2>&1 < /dev/null
  echo "$c $m $?" >> $OUT/asked.txt
done < $OUT/failed.txt
gradle --no-daemon --console=plain -q resolvableConfigurations > $OUT/resolvable.txt 2>&1
step compile gradle --no-daemon --console=plain classes
"""
result = container.run_in_container(
    project, ["bash", "-c", jvm.script("execute", "true\n")], image=jvm.IMAGE, out_dir=out,
    prepare=["bash", "-c", jvm.script("prepare", PREPARE)], outputs=[jvm.OUT], env=dict(jvm.ENV), memory=4 * 2**30,
    pids=jvm.PIDS, prepare_timeout=1800, inputs=lambda: {**jvm.builders(project, "gradle"), f"{preparation.IN}/why.gradle": Path("/daodan/why.gradle")},
    registries=tuple(dict.fromkeys(jvm.registries(project) + preparation.RESTORES["gradle"]["hosts"])))
back = out / Path(jvm.OUT).name


def text(name: str) -> str:
    path = back / name
    return path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""


diag = [json.loads(line[len("@@diag "):]) for line in (max(logs, key=len) if logs else "").splitlines()
        if line.startswith("@@diag ")]
tunnels = [row for row in diag if row["kind"] == "tunnel"]
ends: dict = {}
for row in tunnels:
    ends[row["end"]] = ends.get(row["end"], 0) + 1
proxy = {"tunnels": len(tunnels), "ends": ends, "peak_threads": max((row["threads"] for row in diag), default=0),
         "memory_peak": max((row.get("memory") or 0 for row in diag), default=0), "pids": sys.argv[2] if len(sys.argv) > 2 else str(container.PROXY_PIDS),
         "nothread": sum(row["kind"] == "nothread" for row in diag), "first_at": diag[0]["at"] if diag else None,
         "rows": diag[:400]}
failed = {name: int(count) for count, name in (line.split() for line in text("failed.txt").splitlines())}
log = out / "prepare.log"
print("RESULT " + json.dumps({
    "commit": source["commit"], "line": LINE, "state": result["state"], "cause": result.get("cause"),
    "refused": result.get("refused"), "hosts_asked": result.get("asked"), "code": text("dependencies.code").strip(),
    "stderr": text("dependencies.err")[-3000:], "failed": failed, "asked": text("asked.txt").splitlines(),
    "insight": {name: text(f"insight-{name}.txt")[:6000] for name in failed},
    "said": text("said.txt")[:9000], "said_lines": len(text("said.txt").splitlines()), "modules": text("modules.txt").splitlines(),
    "failed_again": text("again.count").strip(),
    "why": text("why.txt"), "seen": text("seen.txt").splitlines(), "head": text("dependencies.txt")[:1500], "why_configurations": text("why-configurations.txt").splitlines(),
    "downloads": text("downloads.count").strip(), "first": text("first.txt"), "proxy": proxy,
    "configurations": sum(line[:1].isalpha() for line in text("dependencies.txt").splitlines()),
    "resolvable": text("resolvable.txt")[:8000],
    "prepare_log": log.read_text(encoding="utf-8", errors="replace")[-2000:] if log.is_file() else ""}), flush=True)
