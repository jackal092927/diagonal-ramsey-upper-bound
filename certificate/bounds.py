"""Exact exponential enclosure and initial-slope check with no floating point."""
import json
from fractions import Fraction as Q
from pathlib import Path
if not __debug__:
    raise RuntimeError("Run without -O")
f = json.loads((Path(__file__).resolve().parent / "curve.json").read_text())
y = f["ordinates"]
assert y[-1] == 546274247216098 and f["split"] == 306 and f["raw"][0] == 173875
assert y[1]-y[0] > 9600*(y[2]-y[1])  # slope at the initial knot
x = Q(2*y[-1],10**15)
assert 0 < x < 2
lo = term = Q(1)
for j in range(1,51):
    term *= x/j
    lo += term
hi = lo + (term*x/51)/(1-x/52)
a = lo*10**16//1
assert Q(a,10**16) < lo < hi < Q(a+1,10**16) < Q(2981864,10**6)
print("Exponent", x, "initial slope OK")
print(f"{a} / 10^16 < exp(x) < {a+1} / 10^16 < 2.981864")
