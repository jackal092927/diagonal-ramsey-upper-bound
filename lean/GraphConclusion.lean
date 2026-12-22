import Overlaps.Ramsey

/-! Explicit graph and integer formulations of a diagonal Ramsey upper bound.
The least forcing order here uses mathlib's exact-size clique and independent-set predicates.
The denominator is arbitrary and strictly positive. -/

namespace GraphConclusion
open Overlaps

theorem least (k : ℕ) :
    IsLeast {m : ℕ | ∀ G : SimpleGraph (Fin m),
      (∃ X, G.IsNClique k X) ∨ (∃ X, G.IsNIndepSet k X)} (ramseyNumber k k) :=
  ⟨ramsey_forces k k, fun _ h => ramsey_le h⟩

theorem scaled_iff {b : ℝ} {n d : ℕ} (hd : 0 < d) (hb : b = (n : ℝ) / d)
    (k r : ℕ) : (r : ℝ) < b ^ k ↔ r * d ^ k < n ^ k := by
  rw [hb, div_pow, lt_div_iff₀ (by positivity)]
  norm_cast

/-- A sharper positive real base can always be rounded up. -/
theorem weaken {b c : ℝ} (hb : 0 ≤ b) (hbc : b ≤ c)
    (h : ∃ N : ℕ, ∀ k : ℕ, N ≤ k → (ramseyNumber k k : ℝ) < b ^ k) :
    ∃ N : ℕ, ∀ k : ℕ, N ≤ k → (ramseyNumber k k : ℝ) < c ^ k := by
  obtain ⟨N, hN⟩ := h
  exact ⟨N, fun k hk => (hN k hk).trans_le (pow_le_pow_left₀ hb hbc k)⟩

theorem integer {b : ℝ} {n d : ℕ} (hd : 0 < d) (hb : b = (n : ℝ) / d)
    (h : ∃ N : ℕ, ∀ k : ℕ, N ≤ k → (ramseyNumber k k : ℝ) < b ^ k) :
    ∃ N : ℕ, ∀ k : ℕ, N ≤ k → ramseyNumber k k * d ^ k < n ^ k := by
  obtain ⟨N, hN⟩ := h
  exact ⟨N, fun k hk => (scaled_iff hd hb k _).mp (hN k hk)⟩

theorem graph {b : ℝ} {n d : ℕ} (hd : 0 < d) (hb : b = (n : ℝ) / d)
    (h : ∃ N : ℕ, ∀ k : ℕ, N ≤ k → (ramseyNumber k k : ℝ) < b ^ k) :
    ∃ N : ℕ, ∀ k : ℕ, N ≤ k → ∃ r : ℕ,
      IsLeast {m : ℕ | ∀ G : SimpleGraph (Fin m),
        (∃ X, G.IsNClique k X) ∨ (∃ X, G.IsNIndepSet k X)} r ∧
      r * d ^ k < n ^ k := by
  obtain ⟨N, hN⟩ := integer hd hb h
  exact ⟨N, fun k hk => ⟨_, least k, hN k hk⟩⟩

end GraphConclusion
