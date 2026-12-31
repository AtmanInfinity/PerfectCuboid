/-
Benchmark and batch driver for the a_p certificate checks: reads a curve "a1 a2 a3 a4 a6" and lines
"p x y a" on standard input and prints how many certificates are accepted and rejected. Modes:
0 verified-lcalc's `pointOrderTraceCheck`, 3 `APCheck.fastCheck`, 4 `APCheck.wordCheck` (p < 2^32);
1 and 2 time the primality and factor steps alone. Not a proof: the accepted lines rest on the
soundness theorems in `APCheck.Check`. See docs/math/ap-certificates.md.
-/
module

public import VerifiedLmfdb.Verification.EllipticCurve.SparsePointCount
public import APCheck.Check

@[expose] public section

open VerifiedLmfdb.EllipticCurve

/-- Read "a1 a2 a3 a4 a6" then lines "p x y a"; count accepted certificates. -/
def checkLine (fast : Nat) (e : WeierstrassCurve ℤ) (ws : List String) : Bool :=
  match ws with
  | [ps, xs, ys, as] =>
    match ps.toNat?, xs.toNat?, ys.toNat?, as.toInt? with
    | some p, some x, some y, some a =>
      if h : Nat.Prime p then
        haveI : Fact p.Prime := ⟨h⟩
        if fast == 2 then
          if hb : p < 2 ^ 32 then
            haveI : Fact (p < 2 ^ 32) := ⟨hb⟩
            haveI : NeZero p := ⟨h.ne_zero⟩
            APCheck.wordCheck e p x y a
          else false
        else if fast == 1 then APCheck.fastCheck e p x y a else pointOrderTraceCheck e p x y a
      else false
    | _, _, _, _ => false
  | _ => false

/-- Parts of the check alone, for timing: 1 = primality of p, 2 = factors of p + 1 - a. -/
def part (mode : Nat) (ws : List String) : Bool :=
  match ws with
  | [ps, _, _, as] =>
    match ps.toNat?, as.toInt? with
    | some p, some a =>
      if mode == 1 then decide (Nat.Prime p)
      else ((p : ℤ) + 1 - a).toNat.primeFactorsList.length > 0
    | _, _ => false
  | _ => false

def main (args : List String) : IO UInt32 := do
  let mode := (args.head?.bind String.toNat?).getD 0
  let args := args.drop 1
  let [a1, a2, a3, a4, a6] := args.filterMap String.toInt? | IO.eprintln "usage: bench mode a1 a2 a3 a4 a6 < certs"; return 2
  let e : WeierstrassCurve ℤ := ⟨a1, a2, a3, a4, a6⟩
  let stdin ← IO.getStdin
  let mut ok := 0
  let mut bad := 0
  repeat
    let line ← stdin.getLine
    if line.isEmpty then break
    let ws := (line.trimAscii.toString.splitOn " ").filter (· ≠ "")
    if ws.length == 4 && ws[1]! != "-" then
      let r := if mode == 0 then checkLine 0 e ws else if mode == 3 then checkLine 1 e ws
        else if mode == 4 then checkLine 2 e ws else part mode ws
      if r then ok := ok + 1 else bad := bad + 1
  IO.println s!"accepted {ok} rejected {bad}"
  return 0
