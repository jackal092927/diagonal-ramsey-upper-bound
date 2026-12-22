import SharpComplete

namespace Tuned
open Overlaps Filter Real
set_option maxHeartbeats 4000000

/-- The upper bound as a real inequality and as an eventual graph statement. -/
theorem final_bound :
    limsup (fun k : ℕ => (ramseyNumber k k : ℝ) ^ (1/(k:ℝ))) atTop ≤ exp 1.092548494432196 ∧
    exp 1.092548494432196 < 2.981863660380212 ∧
    ∃ N : ℕ, ∀ k : ℕ, N ≤ k →
      (ramseyNumber k k : ℝ) < (2.981863660380212:ℝ)^k ∧
      ∃ r : ℕ, IsLeast {m : ℕ | ∀ G : SimpleGraph (Fin m),
        (∃ X, G.IsNClique k X) ∨ (∃ X, G.IsNIndepSet k X)} r ∧
        r * 10000000000000000 ^ k < 29818636603802120 ^ k := by
  have hu := tightUpper
  rw [show (2:ℝ) * 0.546274247216098 = 1.092548494432196 by norm_num] at hu
  obtain ⟨N, hN⟩ := sharp
  refine ⟨diagonal.1, hu, N, ?_⟩
  intro k hk
  have hint := hN k hk
  refine ⟨?_, ramseyNumber k k, GraphConclusion.least k, hint⟩
  exact (GraphConclusion.scaled_iff (b := 2.981863660380212)
    (d := 10000000000000000) (n := 29818636603802120)
    (by norm_num) (by norm_num) k (ramseyNumber k k)).mpr hint

#check final_bound
set_option pp.fullNames true
#print axioms final_bound
end Tuned
