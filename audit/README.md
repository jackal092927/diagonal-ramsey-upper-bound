# Build logs

## First build, 20 December 2026

On a Linux x86_64 server, the official Lean 4.35.0 release compiled the Swarm Math RamseyLean project from source, 4,749 modules in two batches of 866 and 3,883. It then compiled the 46 modules of Grenfell's revision 3 and the new modules of four certificates. The certificates are `ref`, `best`, `tuned865` and `tuned864`. The certificate in this repository is `tuned864`.

File | Contents
--- | ---
[statement.log](first-build/statement.log) | The type of `Tuned.final_bound` and its axioms.
[tuned864-Complete.log](first-build/tuned864-Complete.log) | The unconditional diagonal theorem and its axioms.
[tuned864-Conditional.log](first-build/tuned864-Conditional.log) | The conditional theorem and the definitions of its hypotheses.
[tuned864-SharpComplete.log](first-build/tuned864-SharpComplete.log) | The axioms of `Tuned.sharp`.
[ref-Complete.log](first-build/ref-Complete.log), [best-Complete.log](first-build/best-Complete.log), [tuned865-Complete.log](first-build/tuned865-Complete.log), [tuned865-SharpComplete.log](first-build/tuned865-SharpComplete.log) | The same checks for the earlier certificates.
[theorems.json](first-build/theorems.json) | A summary of all four certificates.
[helper.diff](first-build/helper.diff) | The renaming of an internal lemma that collided with `Tuned.diagonal`. No theorem type or axiom changes.
[entropy102.diff](first-build/entropy102.diff) | The change that starts the descent at $1/102$ and keeps the tangent at $1/100$.

[generate/expected.sha256](../generate/expected.sha256) records the SHA-256 digest of every module this build compiled. `scripts/build.sh` regenerates the modules and compares them with these digests before compiling anything.
