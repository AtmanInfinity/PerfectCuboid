/-
Checked a_p certificates for elliptic curves over Q: a point of order large enough in E(F_p) fixes
a_p within the Hasse interval (verified-lcalc's `pointOrderTraceCheck_sound`, with TauCeti's proof of
the Hasse bound); `APCheck.Check` proves faster checks give the same answers. docs/math/ap-certificates.md.
-/
import VerifiedLmfdb.Verification.EllipticCurve.SparsePointCount
import APCheck.Fast
import APCheck.Check
import APCheck.Word
