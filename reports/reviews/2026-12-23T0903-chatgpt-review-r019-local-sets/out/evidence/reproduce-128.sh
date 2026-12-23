#!/usr/bin/env bash
set -eu
export PYTHONPATH=source/src
python - <<'PY'
from fiber_curves import new_pari
from covering_qc_q2 import q2_classes,q2_tails
import json
p=new_pari(10**9,38)
for f in (q2_classes,q2_tails):
 print(json.dumps(f(p,128,27,'X_muv')))
PY
