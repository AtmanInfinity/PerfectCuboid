"""Mutation test of the a_p counter src/lcert/apgen.c: are its cross-checks strong enough?

Each mutant changes one place in apgen.c (an operator swapped, or a small integer constant moved by
one), is compiled with the census flags, and is run on fixed curves (with and without the roots of the
short model, and with the torsion hint lowered to 2 and 1) and windows of primes, and on arguments it
must refuse. Its a_p are compared with PARI's ellap. A mutant is *killed* if it fails to compile,
crashes, times out, accepts a bad argument or gives any different a_p; a *survivor* gives exactly PARI's values, so either the change does not
matter (an equivalent mutant) or the checks miss it, which is what this test is for. The idea comes
from the mutation checks of Anthropic's crypto-notes tools (reports/literature/references.bib,
anthropic2026cryptonotes); nothing is copied from them.

    PYTHONPATH=src python3 tools/mutate_apgen.py --mutants 80 --seed 1 --out report.json
"""
import argparse
import json
import random
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src/lcert/apgen.c"
FLAGS = ["-O3", "-march=native"]                    # as lcert.build_apgen
CURVES = (("uv", 101, 4), ("e_plus", 103, 40), ("e2b", 104, 31))   # torsion 4, 8 and 16 paths
WINDOWS = ((2, 1_100_000), (2 * 10**9, 2 * 10**9 + 3000))   # the first: direct counts below 10^4
# and the sieve's segment boundary at 2^20
SWAPS = (("<=", "<"), ("<", "<="), (">=", ">"), (">", ">="), ("==", "!="), ("!=", "=="),
         ("&&", "||"), ("||", "&&"), (" + ", " - "), (" - ", " + "), (" * ", " + "),
         ("<<", ">>"), (">>", "<<"))


def code_lines(text):
    """Indices of lines that hold code: not blank, not a comment or preprocessor line."""
    out, in_block = [], False
    for i, line in enumerate(text.splitlines()):
        s = line.strip()
        if in_block:
            in_block = "*/" not in s
            continue
        if s.startswith("/*"):
            in_block = "*/" not in s
            continue
        if not s or s.startswith(("//", "#")):
            continue
        out.append(i)
    return out


def mutants(text):
    """Every single-place mutation: (line index, description, new line)."""
    lines = text.splitlines()
    out = []
    for i in code_lines(text):
        line = lines[i]
        # comments are blanked (same length, so columns stay right): a change there is no mutant
        code = re.sub(r"/\*.*?(\*/|$)", lambda mt: " " * len(mt.group(0)), line.split("//")[0])
        for a, b in SWAPS:
            for mt in re.finditer(re.escape(a), code):
                j = mt.start()
                if a in ("<", ">") and code[j:j + 2] in ("<<", ">>", "<=", ">=") or a in ("<", ">") and code[j - 1:j + 1] in ("<<", ">>", "->"):
                    continue
                out.append((i, f"{a.strip()} -> {b.strip()} at column {j + 1}", line[:j] + b + line[j + len(a):]))
        for mt in re.finditer(r"(?<![\w.])(\d{1,3})(?![\w.])", code):
            v = int(mt.group(1))
            out.append((i, f"{v} -> {v + 1} at column {mt.start() + 1}", line[:mt.start()] + str(v + 1) + line[mt.end():]))
    return out


def variants(args):
    """The same run with the roots (-r), without them, and with the torsion order t lowered to 2 and 1
    (a divisor of #E(F_p) is still a valid hint): all must give the same a_p."""
    with_r = args[0] == "-r"
    base = args[4:] if with_r else args
    out = [args] if with_r else []
    out.append(base)
    for t in ("2", "1"):
        out.append(base[:2] + [t] + base[3:])
    return out


# Argument checks: apgen must refuse these with exit code 2 (code, args after the binary).
BAD = ((2, ["1", "2", "3", "2", "10"]),                          # t = 3 is not allowed
       (2, ["1", "2", "4", "2", str(2**32)]),                    # hi out of range
       (2, ["1", "2", "4", "10", "5"]),                          # hi < lo
       (2, ["1", "2", "4", "2", "10", "2"]),                     # odd number of p a_p values
       (2, ["1" * 501, "2", "4", "2", "10"]),                    # c4 too long
       (2, ["-r", "1" * 501, "2", "3", "1", "2", "4", "2", "10"]),   # root too long
       (2, ["-48", "-864", "4", "2", "10"]))                     # a_2, a_3 not supplied


def reference(pari):
    """For each curve: (apgen command without the binary, {p: a_p} from PARI) per window."""
    from fiber_curves import e2_curve
    from lcert import apgen_args
    from open_invariants import curve
    ref = []
    for name, m, n in CURVES:
        E = e2_curve(pari, m, n, "e2b") if name == "e2b" else curve(pari, m, n, name)
        Em = pari.ellminimalmodel(E)
        for lo, hi in WINDOWS:
            head, tail = apgen_args(pari, E, lo, hi)
            expect = [int(pari.ellap(Em, p)) for p in pari.primes([lo, hi])]
            for v in variants(head[1:]):
                ref.append((v + [str(lo), str(hi)] + tail, expect))
    return ref


def run_mutant(binary, ref, timeout):
    for code, args in BAD:
        try:
            r = subprocess.run([binary, *args], capture_output=True, timeout=timeout, check=False)
        except subprocess.TimeoutExpired:
            return "killed: timeout"
        if r.returncode != code:
            return "killed: accepts bad arguments"
    for args, expect in ref:
        try:
            r = subprocess.run([binary, *args], capture_output=True, text=True, timeout=timeout, check=False)
        except subprocess.TimeoutExpired:
            return "killed: timeout"
        if r.returncode != 0:
            return f"killed: exit {r.returncode}"
        try:
            got = [int(a) for a in r.stdout.split()]
        except ValueError:
            return "killed: bad output"
        if got != expect:
            return "killed: wrong a_p"
    return "survived"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--mutants", type=int, default=80, help="random sample of this many (0: all)")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--timeout", type=float, default=30)
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    from fiber_curves import new_pari
    pari = new_pari(10**9, 38)
    text = SRC.read_text(encoding="utf-8")
    ref = reference(pari)
    t0 = time.time()
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp) / "apgen"
        src = Path(tmp) / "apgen.c"
        src.write_text(text, encoding="utf-8")
        subprocess.run(["gcc", *FLAGS, "-o", str(base), str(src), "-lm"], check=True)
        if run_mutant(str(base), ref, a.timeout) != "survived":
            raise SystemExit("the unmutated apgen.c does not match PARI: fix that first")
        pool = mutants(text)
        sample = pool if a.mutants == 0 else random.Random(a.seed).sample(pool, min(a.mutants, len(pool)))
        rows = []
        lines = text.splitlines()
        for k, (i, desc, new) in enumerate(sample):
            mut = lines[:i] + [new] + lines[i + 1:]
            src.write_text("\n".join(mut) + "\n", encoding="utf-8")
            exe = Path(tmp) / f"m{k}"
            c = subprocess.run(["gcc", *FLAGS, "-o", str(exe), str(src), "-lm"], capture_output=True, check=False)
            outcome = "killed: does not compile" if c.returncode else run_mutant(str(exe), ref, a.timeout)
            rows.append({"line": i + 1, "change": desc, "outcome": outcome})
            print(i + 1, desc, outcome, flush=True)
    surv = [r for r in rows if r["outcome"] == "survived"]
    report = {"source": "src/lcert/apgen.c", "flags": FLAGS, "seed": a.seed, "pool": len(pool),
              "tested": len(rows), "survived": len(surv), "seconds": round(time.time() - t0, 1),
              "curves": [list(c) for c in CURVES], "windows": [list(w) for w in WINDOWS],
              "pari": ".".join(map(str, pari.version())), "rows": rows}
    if a.out:
        Path(a.out).write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    print(f"{len(rows)} mutants, {len(rows) - len(surv)} killed, {len(surv)} survived")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT / "src"))
    sys.exit(main())
