"""Render completed numerical checks without treating timeouts as results."""
import json,csv,sys
from pathlib import Path
from fractions import Fraction as F
from decimal import Decimal,localcontext,ROUND_FLOOR,ROUND_CEILING
root=Path(__file__).resolve().parents[1];e=root/'evidence'
rows=list(csv.DictReader((root/'inputs/lcert-certificates-sample.csv').open()))
periods=json.load((e/'periods.json').open())
comp=json.load((e/'comparison.json').open())
def fmt(x,places=12,rounding=None):
    x=F(x)
    with localcontext() as c:
        c.prec=90
        d=Decimal(x.numerator)/Decimal(x.denominator)
        if rounding:d=d.quantize(Decimal(1).scaleb(-places),rounding=rounding)
        return f'{d:.{places}f}'
def interval(s,err):
    return '['+fmt(s-err,12,ROUND_FLOOR)+', '+fmt(s+err,12,ROUND_CEILING)+']'
out=['# Numerical results','',
'The direct PARI ellL1 attempts all timed out. The estimates below instead use independent finite sums with PARI 2.19.1 coefficients, a separate C sieve and explicit error bounds. They are not ellL1 outputs. The intervals use T ≤ 1 and the conservative rounding allowance, with endpoints rounded outward. See report.md for assumptions.','',
'| Fiber and curve | Conductor | Torsion | Independent S | Difference from stored S | L(E,1) interval |',
'|---|---:|---:|---:|---:|---|']
for r,p,c in zip(rows,periods,comp):
    label=f"({r['m']},{r['n']}) {r['curve']}"
    if c['sum_status']=='ok':
        s=F(c['independent_S']);rr=F(c['independent_R'])
        line=f"| {label} | {r['conductor']} | {r['torsion']} | {fmt(s)} | {c['difference']} | {interval(s,1+rr)} |"
    else:line=f"| {label} | {r['conductor']} | {r['torsion']} | {c['sum_status']} | — | — |"
    out.append(line)
out+=['','## Period diagnostics for all seven','',
'The ratios use the independent truncated sums and numerical periods. The coarse tail bound is too wide to establish proximity to a particular rational. The tighter ledger checks follow.','',
'| Fiber and curve | S/Ω | Coarse uncertainty | Nearest k/t² |',
'|---|---:|---:|---:|']
for r,c in zip(rows,comp):
    if c.get('sum_status')=='ok':
        out.append(f"| ({r['m']},{r['n']}) {r['curve']} | {c['coarse_ratio']} | {c['coarse_ratio_error']} | {c['nearest_grid_point']} |")
out+=['','## Tighter checks on the two ledger curves','',
'The extended sums use a tail below 10⁻⁷. The conservative rounding allowance dominates the uncertainty. The period is the numerical real period of the minimal model times the number of real components. Its own error was not certified. The ratio is consistent with the indicated rational grid point. This is a diagnostic and does not prove the full BSD formula.','',
'| Fiber and curve | L(E,1) interval | S/Ω | Error bound for ratio, approximately | Nearest k/t² |',
'|---|---|---:|---:|---:|']
for r,c in zip(rows,comp):
    if c.get('tight_status')=='ok':
        out.append(f"| ({r['m']},{r['n']}) {r['curve']} | {', '.join(c['tight_L_interval'])} | {c['ratio']} | {c['ratio_uncertainty']} | {c['nearest_allowed_ratio']} |")
out+=['','Here t is the torsion order. The reported interval and period rounding are numerical displays. The exact rational bounds used for the sums are in evidence/tight-sums. For all seven curves the stored S/Ω diagnostics are in evidence/periods.json. The original T ≤ 1 bounds alone are too wide to isolate a rational grid point.','',
'## Direct attempts','',
'| Fiber and curve | Limit (s) | Elapsed (s) | Result |',
'|---|---:|---:|---|']
for r in rows:
    f=e/'pari-lvalues'/f"{r['m']}-{r['n']}-{r['curve']}.json"
    v=json.load(f.open())
    out.append(f"| ({r['m']},{r['n']}) {r['curve']} | {v['timeout_seconds']} | {v['seconds']} | {v['status']} |")
out+=['','The GP input, output, warnings and precision setting are recorded for each attempt. No L-value is inferred from a timeout.','']
(root/'results.md').write_text('\n'.join(out))
