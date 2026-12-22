# A diagonal Ramsey bound below 2.9818637, checked in Lean

Cheng Xin · December 2026 · [Paper (PDF)](paper/main.pdf), which also proves the [lower bound](https://github.com/jackal092927/diagonal-ramsey-lower-bound)

Let $R(k,k)$ be the least $m$ such that every simple graph on $m$ vertices has a clique or an independent set of size $k$. The Lean declaration `Tuned.final_bound` in [lean/FinalBound.lean](lean/FinalBound.lean) proves

$$
\limsup_{k\to\infty} R(k,k)^{1/k}\le e^{1.092548494432196}<2.9818636603802120,
$$

and gives an $N$ such that $R(k,k)\cdot10^{16k}<29818636603802120^k$ for every $k\ge N$. In the integer statement $R(k,k)$ is the least $m$ for which every `SimpleGraph (Fin m)` has a $k$-clique or an independent $k$-set. The value of $N$ is not given.

The proof keeps the pooled-price method, the price table and the analytic lemmas of [Grenfell's third revision](https://hexagonmath.org/pdf/2612.04268v3), which proves $e^{1.092746}<2.982453$. The new work is a finer finite certificate:

- The grid denominator rises from 3,200 to 979,200.
- The tangent to the entropy function stays at $1/100$, and the descent starts at $1/102$. That start requires $102F(1/102)>101\log(100/99)+\log100$, which the certificate checks.
- The early offers are chosen again, and from grid point 173,875 a rectangle cover handles every degree.
- The certificate uses 1,470 offers from the unchanged table.

## Trust

`#print axioms Tuned.final_bound` lists `propext`, `Classical.choice`, `Quot.sound` and eight evaluations by Lean's compiler (`native_decide`). Four of them are in Grenfell's revision 3 and four check this certificate. No `sorry` and no unproved hypothesis remain. The eight evaluations trust the compiler, as Grenfell's revision does. The analytic lemmas come from the Swarm Math development and from Grenfell's revision 3. Neither has been refereed.

## Check it yourself

You need Git, Python 3.10 or later and [elan](https://github.com/leanprover/elan). Every command runs from the repository root.

**Arithmetic only, about a minute.** The exact checks use the Python standard library. They do not prove admissibility or the step from the certificate to Ramsey numbers. Lean covers those.

```sh
bash scripts/fetch.sh
python3 -IB certificate/assemble.py upstream
bash certificate/check.sh
```

**The full proof, a few hours.**

```sh
bash scripts/build.sh
```

The script takes these steps:

1. It fetches [Swarm Math](https://github.com/wamlat/swarm-math/tree/f1ae579423838533405f9c3c84d616667760427a/diagonal-ramsey-2.9921) and [Grenfell's revision 3](https://github.com/macklpgr/ramsey-pooled-prices/tree/7d6658d7ac5511deeae0b3347d764a5555c1f050/revision3) at the pinned commits in [scripts/pins.env](scripts/pins.env). It checks both against their own SHA-256 manifests.
2. It downloads the official mathlib cache and compiles the Swarm Math modules that the proof imports, about 4,700 of them.
3. It rebuilds the 1,470 offers from Grenfell's table and regenerates the certificate modules. Every module must match the digest in [generate/expected.sha256](generate/expected.sha256), the source compiled in the first build.
4. It compiles Grenfell's 46 modules and this proof, then checks the axioms of the final theorems. It also checks that ten altered certificate rows are rejected and replays the new modules with `leanchecker`.

`JOBS=8 bash scripts/build.sh` sets the number of parallel compiles. The default is half the cores. The upstream checkout and the mathlib cache need about 8 GB.

## Build

On 20 December 2026, on Linux x86_64, Lean 4.35.0 compiled all 4,749 upstream modules, Grenfell's 46 modules and the new modules from source, and `leanchecker` replayed the new modules. The logs are in [audit](audit/README.md).

## What is here

Path | Contents
--- | ---
[lean/](lean) | This project's own modules: the interface, the complete link, the decimal bounds and `FinalBound.lean`.
[generate/](generate) | The generator of the certificate modules, the digests they must match and a test that rejects altered rows.
[certificate/](certificate) | The profile `curve.json`, the names of the 1,470 offers, the exact checkers, their outputs and the search that produced the certificate.
[scripts/](scripts) | The pins, the fetch script and the build script.
[audit/](audit) | Logs of both builds.
[paper/](paper) | The paper.

The repository stores no upstream file. The thirteen generated modules under `Tuned/` adapt Grenfell's Lean modules. `Heat/Spans.lean` is his file, unchanged. All of them are produced in `build/` by the build and are not part of this repository.

## Not claimed

This is not a claim of priority or optimality. The certificate is not known to be optimal for the method. The theorem is asymptotic and gives no explicit $N$.

## Credits

The proof builds on Sohum Sukhatankar's [Swarm Math development](https://github.com/wamlat/swarm-math/tree/f1ae579423838533405f9c3c84d616667760427a/diagonal-ramsey-2.9921) and on Mack Grenfell's [pooled-price descent](https://github.com/macklpgr/ramsey-pooled-prices/tree/7d6658d7ac5511deeae0b3347d764a5555c1f050), whose Lean modules the certificate modules adapt. It uses [Lean 4](https://lean-lang.org) and [mathlib](https://github.com/leanprover-community/mathlib4).

## License

Code, including the Lean modules and the scripts, is under the [MIT License](LICENSE). The certificate data and the documentation are under [CC BY 4.0](LICENSE-CC-BY-4.0). The paper in [paper/](paper) is © 2026 Cheng Xin, all rights reserved. Upstream projects keep their own terms.

## Citation

See [CITATION.cff](CITATION.cff).
