#!/usr/bin/env bash
# The published scip-python beside the one python_protocols.js repairs: what each ends, and whether their indexes agree.
set -u
repo=$PWD work=$RUNNER_TEMP/probe; mkdir -p "$work/src"; cd "$work" || exit 1
export work
npm install --prefix "$work/published" --ignore-scripts --no-audit --no-fund --loglevel=error @sourcegraph/scip-python@0.6.8 || exit 1
cp -a "$work/published" "$work/repaired"
node "$repo/benchmarks/scip-indexing/python_protocols.js" "$work/repaired/node_modules/@sourcegraph/scip-python/dist/pyright-internal.js" || exit 1
node --check "$work/repaired/node_modules/@sourcegraph/scip-python/dist/pyright-internal.js" || exit 1
python3 -m venv "$work/uv" && "$work/uv/bin/pip" install -q uv protobuf || exit 1
uv=$work/uv/bin/uv
src() { mkdir -p "$work/src/$1"; cat > "$work/src/$1/app.py"; }
src mean <<'P'
import numpy as np

print(np.mean(np.array([1.0, 2.0])), np.max(np.array([1.0, 2.0])))
P
src window <<'P'
from scipy.signal import get_window

print(get_window("hann", 8))
P
src cluster <<'P'
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform
import numpy as np


def groups(distances: np.ndarray):
    return fcluster(linkage(squareform(distances), "average"), t=0.5, criterion="distance")
P
src frame <<'P'
import pandas as pd

orders = pd.DataFrame({"cup": [1, 2], "price": [3.0, 4.0]})
cheap = orders[orders["price"] < 4]
print(cheap.groupby("cup").sum())
P
src shop <<'P'
import numpy as np
import pandas as pd
import requests


def load(url):
    return requests.get(url, timeout=5).json()


def best(rows, wanted):
    table = np.array([row["vector"] for row in rows], dtype=np.float32)
    wanted = np.asarray(wanted)
    near = table @ wanted / (np.linalg.norm(table, axis=1) * np.linalg.norm(wanted))
    first = np.argsort(near)[::-1][:5]
    print(near.shape, near.mean(), np.mean(near), np.max(near))
    return [rows[int(i)] for i in first]


def page(rows):
    orders = pd.DataFrame(rows)
    cheap = orders[orders["price"] < 4]
    return cheap.groupby("cup").sum().to_dict()
P
cat > "$work/names.py" <<P
import collections, hashlib, sys
sys.path.insert(0, "$repo")
from daodan.core import scip_pb2
index = scip_pb2.Index()
index.ParseFromString(open(sys.argv[1], "rb").read())
rows = [(o.range[0] + 1, o.range[1], o.symbol) for d in index.documents for o in d.occurrences]
where = collections.Counter("local" if s.startswith("local") else s.split(" ")[2] for _, _, s in rows)
digest = hashlib.sha256(b"".join(sorted(d.SerializeToString(deterministic=True) for d in index.documents))).hexdigest()
print("NAMES", sys.argv[2], digest[:12], len(index.documents), "documents", len(rows), dict(where))
if len(sys.argv) > 3 and sys.argv[3] == "all":
    for line, column, symbol in sorted(rows):
        print("  SYMBOL", sys.argv[2], f"{line}:{column}", symbol[:160])
P
cat > "$work/environment.py" <<'P'
import csv, email.parser, json, pathlib, sys
out = []
for info in sorted(pathlib.Path(sys.argv[1]).glob("lib/python*/site-packages/*.dist-info")):
    meta = email.parser.HeaderParser().parsestr((info / "METADATA").read_text(encoding="utf-8"))
    out.append({"name": meta["Name"], "version": meta["Version"],
                "files": [row[0] for row in csv.reader((info / "RECORD").read_text(encoding="utf-8").splitlines()) if row]})
print(json.dumps(out))
P
made() { # the environment $1 of Python $2 with the packages that follow
  v=$1 p=$2; shift 2
  $uv venv -q --python "$p" "$work/venv-$v" && $uv pip install -q --python "$work/venv-$v" --only-binary :all: "$@" || { echo "no $v"; return; }
  python3 "$work/environment.py" "$work/venv-$v" > "$work/venv-$v.json"
  echo "VENV $v $($uv pip list --python "$work/venv-$v" 2>/dev/null | grep -E '^(numpy|pandas|requests) ' | tr -s ' ' | tr '\n' ' ')"
}
if [ "$1" = small ]; then
made 2.5 3.13 'numpy>=2.5,<2.6' pandas requests scipy
made 2.6 3.13 'numpy>=2.6' pandas requests scipy
$uv pip list --python "$work/venv-2.6" 2>/dev/null | grep -iE '^(numpy|pandas|scipy) '
like() { cp -a "$work/venv-$1" "$work/venv-$1-nostubs"; cp "$work/venv-$1.json" "$work/venv-$1-nostubs.json"; sed -i "s#venv-$1#venv-$1-nostubs#" "$work/venv-$1-nostubs/pyvenv.cfg"; find "$work/venv-$1-nostubs/lib" -name '*.pyi' -delete; }
like 2.5; like 2.6
one() {
  t=$1 v=$2 s=$3 d="$work/run/$1/$2/$3"; mkdir -p "$d"; cp "$work/src/$s/app.py" "$d/"; cd "$d" || exit 1
  export VIRTUAL_ENV="$work/venv-$v" PATH="$work/venv-$v/bin:$PATH"; began=$(date +%s%N)
  timeout -k 5 60 node "$work/$t/node_modules/@sourcegraph/scip-python/index.js" index . --project-name p --project-version _ \
    --output "$d.scip" --environment "$work/venv-$v.json" > "$d.log" 2>&1
  code=$?; echo "RUN $t $v $s code $code $(( ($(date +%s%N) - began) / 1000000 ))ms"
  [ $code -eq 0 ] || grep -iE -A2 'error|fatal' "$d.log" | head -4 | cut -c1-200
  [ $code -eq 0 ] && "$work/uv/bin/python" "$work/names.py" "$d.scip" "$t-$v-$s" "$([ "$s" = shop ] && echo all)"
}
export -f one
for t in published repaired; do for v in 2.5 2.6 2.5-nostubs 2.6-nostubs; do for s in "$work"/src/*; do echo "$t $v $(basename "$s")"; done; done; done \
  | xargs -P 4 -L 1 bash -c 'one "$0" "$1" "$2" > "$work/out-$0-$1-$2.txt" 2>&1; cat "$work/out-$0-$1-$2.txt"'
exit; fi
# Large published packages, each as the project, with its requirements beside it: the longest silence, and both indexes.
made large 3.13 'numpy<2.5' pandas sympy scipy scikit-learn sqlalchemy
big() {
  d="$work/big-$1/$2"; mkdir -p "$d"; cp -a "$work"/venv-large/lib/python*/site-packages/"$2" "$d/"; cd "$d" || exit 1
  export VIRTUAL_ENV="$work/venv-large" PATH="$work/venv-large/bin:$PATH"; began=$(date +%s)
  timeout -k 5 1200 node --max-old-space-size=6000 "$work/$1/node_modules/@sourcegraph/scip-python/index.js" index . --project-name p \
    --project-version _ --output "$d.scip" --environment "$work/venv-large.json" 2>&1 | tee "$d.log" \
    | awk '{ now = systime(); if (last && now - last > most) { most = now - last; at = before } last = now; before = $0 } END { print "SILENT " most "s after: " substr(at, 1, 150) }'
  code=${PIPESTATUS[0]}
  echo "BIG $1 $2 code $code $(( $(date +%s) - began ))s $(find "$d" -name '*.py' | wc -l) files"
  [ "$code" -eq 0 ] || { grep -iE -A12 'error|fatal' "$d.log" | head -20 | cut -c1-250; }
  "$work/uv/bin/python" "$work/names.py" "$d.scip" "big-$1-$2" | cut -c1-400
}
export -f big
for p in $1; do echo "published $p"; echo "repaired $p"; done \
  | xargs -P 2 -L 1 bash -c 'big "$0" "$1" > "$work/out-big-$0-$1.txt" 2>&1; cat "$work/out-big-$0-$1.txt"'
