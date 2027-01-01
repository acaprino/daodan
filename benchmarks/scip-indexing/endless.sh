#!/usr/bin/env bash
# One small project per published library, in one environment of wheels: which ones scip-python does not finish.
set -u
here=$(cd "$(dirname "$0")" && pwd); work=${RUNNER_TEMP:-/tmp}/endless; mkdir -p "$work"; cd "$work" || exit 1
npm install --prefix "$work/npm" --ignore-scripts --no-audit --no-fund --loglevel=error @sourcegraph/scip-python@0.6.8 || exit 1
python3 -m venv "$work/uv" && "$work/uv/bin/pip" install -q uv || exit 1
uv=$work/uv/bin/uv
$uv venv -q --python 3.15 "$work/venv" || exit 1
$uv pip install -q --python "$work/venv" --only-binary :all: numpy requests || exit 1
$uv pip install -q --python "$work/venv" --only-binary :all: torch sentence-transformers || echo "no sentence-transformers"
for name in pandas scikit-learn streamlit; do
  $uv pip install -q --python "$work/venv" --only-binary :all: "$name" || echo "no $name"
done
$uv pip list --python "$work/venv" | grep -iE "^(numpy|torch|sentence|transformers|pandas|scikit|streamlit|requests|scipy) *"
export VIRTUAL_ENV=$work/venv PATH=$work/venv/bin:$PATH
node --version; python3 --version; echo '[]' > "$work/environment.json"
try() { mkdir -p "$work/$1/$1"; cat > "$work/$1/$1/app.py"; node "$here/endless.mjs" "$work/npm/node_modules/@sourcegraph/scip-python/index.js" "$work/$1/$1" "${SECONDS_EACH:-60}" --environment "$work/environment.json" 2>&1; }
try requests_get <<'P'
import requests

print(requests.get("http://shop.local/orders", timeout=5).json())
P
try numpy_import <<'P'
import numpy as np
P
try numpy_array <<'P'
import numpy as np


def unit(rows):
    table = np.array(rows)
    return table / np.linalg.norm(table, axis=1, keepdims=True)
P
try torch_import <<'P'
import torch
P
try torch_tensor <<'P'
import torch

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")


def best(rows):
    return torch.argmax(torch.tensor(rows).to(device), dim=1).item()
P
try sentence_import <<'P'
from sentence_transformers import SentenceTransformer
P
try sentence_encode <<'P'
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")
print(model.encode(["a cup"], normalize_embeddings=True).tolist())
P
try transformers_auto <<'P'
from transformers import AutoModelForSequenceClassification, AutoTokenizer

tokenizer = AutoTokenizer.from_pretrained("shop/reviews")
model = AutoModelForSequenceClassification.from_pretrained("shop/reviews")
print(model(**tokenizer("a cup", return_tensors="pt")).logits)
P
try pandas_frame <<'P'
import pandas as pd

orders = pd.DataFrame({"cup": [1, 2]})
print(orders.groupby("cup").sum())
P
try sklearn_fit <<'P'
from sklearn.linear_model import LogisticRegression

print(LogisticRegression().fit([[0], [1]], [0, 1]).predict([[1]]))
P
try streamlit_page <<'P'
import streamlit as st

st.title("Orders")
left, right = st.columns(2)
left.metric("Cups", 3)
if st.button("Refresh"):
    st.rerun()
P
