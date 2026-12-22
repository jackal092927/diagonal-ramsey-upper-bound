# The finite certificate

This directory checks the numerical part of the proof on its own. With the admissibility inputs and the descent theorem of Grenfell's revision 3, the certificate gives

$$
\limsup_{k\to\infty} R(k,k)^{1/k}\le e^{1.092548494432196}<2.9818636603802120 .
$$

The Python checks cover only the finite arithmetic. The analytic steps and the link to Ramsey numbers are checked in Lean.

## Inputs

- `curve.json` is the profile. It is this project's own.
- `offers.txt` names the 1,470 offers the certificate uses, out of the 1,923 in Grenfell's table and the Swarm Math row tables. `assemble.py` copies the eleven upstream files listed in `sources.json` into `DATA/`, checks their SHA-256 digests and rebuilds `offers.json` from the names. The rebuilt file must match the audited one byte for byte. Neither `DATA/` nor `offers.json` is stored in this repository.

From the repository root:

```sh
bash scripts/fetch.sh
python3 -IB certificate/assemble.py upstream
bash certificate/check.sh
```

The checks use only the standard library and keep assertions on. `bash certificate/check.sh --full` skips the hull reduction in `verify.py` and scans every support. It takes longer.

## The checks

- `bounds.py` sums the exponential series with exact fractions and bounds the remainder by a geometric series. It gives $2.9818636603802119<e^{1.092548494432196}<2.9818636603802120$. The left inequality concerns only this profile.
- `verify.py` matches the offers to the upstream records and checks 1,388,288 corner inequalities at 341,979 knots.
- `crosscheck.py` reads the upstream Lean tables directly and checks the corners again with rational logarithm bounds.
- `exact.py` expands all 960,003 grid knots with the rounding of the Lean certificate. It checks all 36,460,344 corner inequalities, the strict slopes and the supports. The smallest normalized margin exceeds $2.90\times10^{-12}$. The 38,417 distinct supports belong to 6,494 vertices of the upper hull.
- `evidence/` keeps the output of each check from the first build.

## Why the descent can start at 1/102

Write $H$ for the binary entropy with natural logarithms. Concavity gives the tangent bound

$$
H(x)\le T(x)=(1-x)\log(100/99)+x\log100 \quad (0\le x\le1).
$$

The tangent stays at $1/100$. The first segment now ends at $a=1/102=9600/979200$, with $F(0)=0.010050335874$ and $F(a)=0.055100530492885$. Both values lie strictly above $T$. The second comparison is equivalent to $102F(a)>101\log(100/99)+\log100$. Strict inequalities at both ends of two affine functions cover the whole segment. The certificate also checks

$$
F(a)-F(0)>9600\left(F(9601/979200)-F(a)\right),
$$

so the first segment meets the next one with the slope the descent needs. Only the place where the descent inequality starts changes. The offers, their validity conditions and the interpolation endpoints are those of the pinned upstream versions.

## Construction and search

The denominator is $979200=3200\cdot306$. Between grid points 9,600 and 173,875, each of the 164,275 strips uses one single-column offer and its slope threshold. In the 6,713 later intervals, 182,797 rectangles cover every degree. The midpoint of the half profile is $546274247216098/10^{15}$. Every choice is an integer before the exact checks.

`bash search/replay.sh NEW_DIRECTORY` repeats the search with C++17 and NumPy, after `assemble.py`. It starts from an earlier curve of this project and 10,717 trial endpoints. It refines the grid, moves the switch to full covers and restores the table's offer `s71_0` as a separate option. Finally it shortens the first segment to $1/102$. Each round recomputes the supports from the upper hull and covers each point by bisection. It then requires one set of degree intervals to cover adjacent abscissae together, and in the early part it propagates the slope condition. Floating point is used only to choose candidates. On Apple Clang, Python 3.12 and NumPy 2.3.5 the four stages reproduce `curve.json` and `offers.json` byte for byte. Other platforms may break floating-point ties differently, so the exact checks decide.
