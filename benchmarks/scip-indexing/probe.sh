#!/usr/bin/env bash
# Small files of ours read by scip-python beside each numpy: which it never finishes, what is left without the types of
# a package, and how long scip-python is silent on large published packages it does finish.
set -u
repo=$PWD work=$RUNNER_TEMP/probe; mkdir -p "$work/src"; cd "$work" || exit 1
export work
npm install --prefix "$work/npm" --ignore-scripts --no-audit --no-fund --loglevel=error @sourcegraph/scip-python@0.6.8 || exit 1
python3 -m venv "$work/uv" && "$work/uv/bin/pip" install -q uv protobuf || exit 1
uv=$work/uv/bin/uv
cat > "$work/names.py" <<P
import collections, sys
sys.path.insert(0, "$repo")
from daodan.core import scip_pb2
index = scip_pb2.Index()
index.ParseFromString(open(sys.argv[1], "rb").read())
rows = [(o.range[0] + 1, o.range[1], o.symbol) for d in index.documents for o in d.occurrences]
where = collections.Counter("local" if s.startswith("local") else s.split(" ")[2] for _, _, s in rows)
print("NAMES", sys.argv[2], len(rows), dict(where))
if len(sys.argv) > 3:
    for line, column, symbol in sorted(rows):
        print("  SYMBOL", sys.argv[2], f"{line}:{column}", symbol[:160])
P
src() { mkdir -p "$work/src/$1"; cat > "$work/src/$1/app.py"; }
src argsort <<'P'
import numpy as np

print(np.argsort(np.array([1.0, 2.0])))
P
src slice <<'P'
import numpy as np

print(np.array([1.0, 2.0])[::-1][:5])
P
src mean <<'P'
import numpy as np

print(np.mean(np.array([1.0, 2.0])))
P
src max <<'P'
import numpy as np

print(np.max(np.array([1.0, 2.0])))
P
src sqrt <<'P'
import numpy as np

print(np.sqrt(np.array([1.0, 2.0])))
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
made 2.4 3.13 'numpy>=2.4,<2.5' pandas requests
made 2.5 3.13 'numpy>=2.5,<2.6' pandas requests
made 2.6 3.13 'numpy>=2.6' pandas requests
made 2.6-315 3.15 'numpy>=2.6' pandas requests
like() { cp -a "$work/venv-2.6" "$work/venv-$1"; cp "$work/venv-2.6.json" "$work/venv-$1.json"; sed -i "s#venv-2.6#venv-$1#" "$work/venv-$1/pyvenv.cfg"; }
like nostubs; find "$work/venv-nostubs/lib" -name '*.pyi' -delete
like nostubs-untyped; find "$work/venv-nostubs-untyped/lib" \( -name '*.pyi' -o -name py.typed \) -delete
like numpy-nostubs; find "$work"/venv-numpy-nostubs/lib/python*/site-packages/numpy -name '*.pyi' -delete
like numpy-noinit; rm "$work"/venv-numpy-noinit/lib/python*/site-packages/numpy/__init__.pyi
like nonumpy; rm -r "$work"/venv-nonumpy/lib/python*/site-packages/numpy
$uv venv -q --python 3.13 "$work/venv-empty"; echo '[]' > "$work/venv-empty.json"
one() {
  v=$1 s=$2 d="$work/run/$1/$2"; mkdir -p "$d"; cp "$work/src/$s/app.py" "$d/"; cd "$d" || exit 1
  export VIRTUAL_ENV="$work/venv-$v" PATH="$work/venv-$v/bin:$PATH"; began=$(date +%s%N)
  timeout -k 5 60 node "$work/npm/node_modules/@sourcegraph/scip-python/index.js" index . --project-name p --project-version _ \
    --output "$d.scip" --environment "$work/venv-$v.json" > "$d.log" 2>&1
  code=$?; echo "RUN $v $s code $code $(( ($(date +%s%N) - began) / 1000000 ))ms"
  [ $code -eq 0 ] && [ "$s" = shop ] && "$work/uv/bin/python" "$work/names.py" "$d.scip" "$v" all
}
export -f one
for v in 2.4 2.5 2.6 2.6-315 nostubs nostubs-untyped numpy-nostubs numpy-noinit nonumpy empty; do for s in "$work"/src/*; do echo "$v $(basename "$s")"; done; done \
  | xargs -P 4 -L 1 bash -c 'one "$0" "$1" > "$work/out-$0-$1.txt" 2>&1; cat "$work/out-$0-$1.txt"'
for p in 1.1.305 1.1.313 1.1.320 1.1.330 1.1.345 1.1.365 1.1.390 1.1.414; do
  npm install --prefix "$work/pyright-$p" --ignore-scripts --no-audit --no-fund --loglevel=error pyright@$p
  for s in argsort shop; do
    cd "$work/run/2.6/$s" || exit 1; began=$(date +%s%N)
    timeout -k 5 45 node "$work/pyright-$p/node_modules/pyright/index.js" --pythonpath "$work/venv-2.6/bin/python" app.py > /dev/null 2>&1
    echo "PYRIGHT $p $s code $? $(( ($(date +%s%N) - began) / 1000000 ))ms"
  done
done
# The longest silence of a run that ends: large published packages, each as the project, with its requirements beside it.
made large 3.13 'numpy<2.5' pandas sympy scipy scikit-learn sqlalchemy
big() {
  d="$work/big/$1"; mkdir -p "$d"; cp -a "$work"/venv-large/lib/python*/site-packages/"$1" "$d/"; cd "$d" || exit 1
  export VIRTUAL_ENV="$work/venv-large" PATH="$work/venv-large/bin:$PATH"; began=$(date +%s)
  timeout -k 5 1200 node --max-old-space-size=6000 "$work/npm/node_modules/@sourcegraph/scip-python/index.js" index . --project-name p \
    --project-version _ --output "$d.scip" --environment "$work/venv-large.json" 2>&1 \
    | awk '{ now = systime(); if (last && now - last > most) { most = now - last; at = before } last = now; before = $0 } END { print "SILENT " most "s after: " substr(at, 1, 150) }'
  echo "BIG $1 code ${PIPESTATUS[0]} $(( $(date +%s) - began ))s $(find "$d" -name '*.py' | wc -l) files"
}
export -f big
printf '%s\n' pandas sympy sqlalchemy scipy | xargs -P 2 -L 1 bash -c 'big "$0" > "$work/out-big-$0.txt" 2>&1; cat "$work/out-big-$0.txt"'
