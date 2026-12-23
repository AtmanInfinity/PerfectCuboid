#!/usr/bin/env bash
set -eu
export PYTHONPATH=source/src
python out/evidence/independent_local.py
python - <<'PY'
from fiber_curves import new_pari
from covering_qc_localsets import enum
from covering_qc_q2 import q2_classes,q2_tails
import json
p=new_pari(10**9,38)
for m,n,f,q in [(101,4,'X_pm',17),(106,39,'X_puv',29)]:
 for row in enum(p,m,n,f):
  if row['q']==q:print('ODD',json.dumps(row))
 for fn in (q2_classes,q2_tails):print('TWO',json.dumps(fn(p,m,n,f)))
PY
