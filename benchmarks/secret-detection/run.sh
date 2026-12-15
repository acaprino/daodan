#!/bin/sh
# The measures of this benchmark in one go, from the repository's root: the raw findings stay in <work>, so the
# steps that read them run in the same place (on Modal, in one container). Writes the seven files of results/.
set -eu
work=${1:?usage: sh benchmarks/secret-detection/run.sh <work>}
here=benchmarks/secret-detection
python -I "$here/measure.py" "$work" --out "$here/results/corpus.json"
python -I "$here/seeded.py" "$work" --out "$here/results/seeded.json"
python -I "$here/report.py" "$work" --queue "$work/queue.jsonl" --out "$here/results/summary.json"
python -I "$here/measure_rules.py" "$work" --seeded "$work/seeded" --out "$here/results/rules.json"
python -I "$here/measure_rules.py" "$work" --report --queue "$work/rules-queue.jsonl" --out "$here/results/rules-summary.json"
python -I "$here/measure_rules.py" "$work" --source kingfisher --seeded "$work/seeded" --out "$here/results/kingfisher.json"
python -I "$here/measure_rules.py" "$work" --source kingfisher --report --queue "$work/kingfisher-queue.jsonl" --out "$here/results/kingfisher-summary.json"
