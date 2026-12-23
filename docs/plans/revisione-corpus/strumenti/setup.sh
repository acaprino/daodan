#!/bin/bash
# setup.sh [case...] : prepares /home/user/review from the material in the repository. Needs /home/user/daodan on the branch `review`.
# It only downloads the sources of the analysed projects at the commit of source.json (4 at a time): it runs none of their code.
set -e
D=/home/user/daodan; M=$D/docs/plans/revisione-corpus; R=/home/user/review; mkdir -p $R /home/user/daodan-cases
[ -e $R/GUIDE.md ] || { cp $M/strumenti/* $R/; tar -xzf $M/materiale.tar.gz -C $R; }
[ -d $R/baseline-examples ] || { git -C $D cat-file -e da98aa10^{commit} 2>/dev/null || git -C $D fetch -q --depth 1 origin da98aa1012d35cd77357d2f0aa878db9ca334ff1 2>/dev/null || git -C $D fetch -q --unshallow origin
  mkdir $R/tmp-base; git -C $D archive da98aa10 examples | tar -x -C $R/tmp-base; mv $R/tmp-base/examples $R/baseline-examples; rmdir $R/tmp-base; }
[ -d $R/venv ] || { python3 -m venv $R/venv; $R/venv/bin/pip install -q -r $R/requirements.txt; }
one(){ c=$1; j=/home/user/daodan/examples/$c/source.json; u=$(python3 -Ic "import json;print(json.load(open('$j'))['repo'])"); s=$(python3 -Ic "import json;print(json.load(open('$j'))['commit'])")
  t=/home/user/daodan-cases/$c-${s:0:8}-git; git -C "$t" rev-parse -q --verify "$s^{commit}" >/dev/null 2>&1 && [ -n "$(ls "$t")" ] && return 0
  git init -q "$t"; git -C "$t" config core.hooksPath /dev/null; for i in 1 2 3; do git -C "$t" -c protocol.version=2 fetch -q --depth 1 "$u" "$s" && break; sleep $((i*5)); done
  GIT_LFS_SKIP_SMUDGE=1 git -C "$t" checkout -q --detach "$s" && echo "$c ok" || echo "$c FAILED"; }
export -f one; cd $D/examples; (if [ $# -gt 0 ]; then printf '%s\n' "$@"; else for d in */source.json; do echo "${d%/*}"; done; fi) | xargs -P4 -I{} bash -c 'one {}'
echo "checkouts: $(ls -d /home/user/daodan-cases/*-git | wc -l)"
