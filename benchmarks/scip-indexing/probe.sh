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
