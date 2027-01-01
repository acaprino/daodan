#!/usr/bin/env bash
# Small files of ours, one expression each, read by scip-python beside each numpy: which it never finishes, and with what.
set -u
work=$RUNNER_TEMP/probe; mkdir -p "$work/src"; cd "$work" || exit 1
export work
npm install --prefix "$work/npm" --ignore-scripts --no-audit --no-fund --loglevel=error @sourcegraph/scip-python@0.6.8 || exit 1
python3 -m venv "$work/uv" && "$work/uv/bin/pip" install -q uv || exit 1
uv=$work/uv/bin/uv
src() { mkdir -p "$work/src/$1"; cat > "$work/src/$1/app.py"; }
src cosine <<'P'
import numpy as np


def near(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))
P
src cosine_arrays <<'P'
import numpy as np


def near(x, y):
    a = np.array(x)
    b = np.array(y)
    near = float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))
    return near
P
src cosine_annotated <<'P'
import numpy as np


def near(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))
P
src float_dot <<'P'
import numpy as np


def near(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.dot(a, b))
P
src dot <<'P'
import numpy as np

print(np.dot(np.array([1.0]), np.array([2.0])))
P
src norm <<'P'
import numpy as np

print(np.linalg.norm(np.array([1.0])))
P
src asarray <<'P'
import numpy as np

print(np.asarray(np.array([1.0]), dtype=np.float32))
P
src argsort <<'P'
import numpy as np

scores = np.array([1.0, 2.0])
print(np.argsort(scores)[::-1][:5], np.mean(scores), np.max(scores))
P
src none <<'P'
import numpy as np

print(np.pi)
P
echo '[]' > "$work/environment.json"
for v in 1.26.4 2.0.2 2.1.3 2.2.6 2.3.5 2.4 last; do
  $uv venv -q --python 3.12 "$work/venv-$v" || exit 1
  $uv pip install -q --python "$work/venv-$v" --only-binary :all: "numpy$([ $v = last ] || { [ $v = 2.4 ] && echo '>=2.4,<2.5' || echo "==$v"; })" || echo "no $v"
  echo "VENV $v $($uv pip list --python "$work/venv-$v" 2>/dev/null | grep numpy)"
done
cp -a "$work/venv-last" "$work/venv-nopyi"; find "$work/venv-nopyi" -path '*/site-packages/numpy/*' -name '*.pyi' -delete
cp -a "$work/venv-last" "$work/venv-nomarker"; find "$work/venv-nomarker" -path '*/site-packages/numpy/*' \( -name '*.pyi' -o -name py.typed \) -delete
$uv venv -q --python 3.12 "$work/venv-without"
one() {
  v=$1 s=$2 d="$work/run/$1/$2"; mkdir -p "$d"; cp "$work/src/$s/app.py" "$d/"; cd "$d" || exit 1
  export VIRTUAL_ENV="$work/venv-$v" PATH="$work/venv-$v/bin:$PATH"; began=$(date +%s%N)
  timeout -k 5 45 node "$work/npm/node_modules/@sourcegraph/scip-python/index.js" index . --project-name p --project-version _ \
    --output "$d.scip" --environment "$work/environment.json" > "$d.log" 2>&1
  code=$?; echo "RUN $v $s code $code $(( ($(date +%s%N) - began) / 1000000 ))ms numpy names $(strings "$d.scip" 2>/dev/null | grep -o 'numpy[^ ]*/[^ ]*' | sort -u | tr '\n' ' ' | cut -c1-400)"
}
export -f one
for v in 1.26.4 2.0.2 2.1.3 2.2.6 2.3.5 2.4 last nopyi nomarker without; do for s in "$work"/src/*; do echo "$v $(basename "$s")"; done; done \
  | xargs -P 4 -L 1 bash -c 'one "$0" "$1"'
for p in 1.1.313 1.1.320 1.1.330 1.1.345 1.1.365 1.1.390 1.1.414; do
  npm install --prefix "$work/pyright-$p" --ignore-scripts --no-audit --no-fund --loglevel=error pyright@$p
  for s in cosine cosine_annotated dot; do
    cd "$work/run/last/$s" || exit 1; began=$(date +%s%N)
    timeout -k 5 45 node "$work/pyright-$p/node_modules/pyright/index.js" --pythonpath "$work/venv-last/bin/python" app.py > /dev/null 2>&1
    echo "PYRIGHT $p $s code $? $(( ($(date +%s%N) - began) / 1000000 ))ms"
  done
done
