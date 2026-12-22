import Tuned.Close
import GraphConclusion
import Interface

namespace Tuned
open Overlaps Filter Real

theorem diagonalFromPay (pay : Proof.Pay) :
    limsup (fun n : ℕ => (ramseyNumber n n : ℝ) ^ (1/(n:ℝ))) atTop ≤ exp 1.092548494432196 ∧
    exp 1.092548494432196 < 2.981864 ∧
    ∃ N : ℕ, ∀ n : ℕ, N ≤ n → (ramseyNumber n n : ℝ) < (2.981864:ℝ)^n := by
  have h := Proof.from_prices pay
  refine ⟨h.1,h.2.1,?_⟩
  exact eventually_atTop.mp (any_base (Proof.criterion pay) Proof.decimal)

theorem diagonalFromPrices (listed : ListedPrices) (single : SinglePrices)
    (upgrades : UpgradedPrices) :
    limsup (fun n : ℕ => (ramseyNumber n n : ℝ) ^ (1/(n:ℝ))) atTop ≤ exp 1.092548494432196 ∧
    exp 1.092548494432196 < 2.981864 ∧
    ∃ N : ℕ, ∀ n : ℕ, N ≤ n → (ramseyNumber n n : ℝ) < (2.981864:ℝ)^n :=
  diagonalFromPay (validatedPrices listed single upgrades)

theorem graphFromPrices (listed : ListedPrices) (single : SinglePrices)
    (upgrades : UpgradedPrices) :
    ∃ N : ℕ, ∀ k : ℕ, N ≤ k → ∃ r : ℕ,
      IsLeast {m : ℕ | ∀ G : SimpleGraph (Fin m),
        (∃ X, G.IsNClique k X) ∨ (∃ X, G.IsNIndepSet k X)} r ∧
      r * 1000000 ^ k < 2981864 ^ k :=
  GraphConclusion.graph (by norm_num) (by norm_num)
    (diagonalFromPrices listed single upgrades).2.2

theorem requestedFromPrices (listed : ListedPrices) (single : SinglePrices)
    (upgrades : UpgradedPrices) :
    ∃ N : ℕ, ∀ k : ℕ, N ≤ k → ramseyNumber k k * 1000000 ^ k < 2981923 ^ k := by
  have h := (diagonalFromPrices listed single upgrades).2.2
  have h' := GraphConclusion.weaken (c := 2.981923) (by norm_num) (by norm_num) h
  exact GraphConclusion.integer (by norm_num) (by norm_num) h'

#print ListedPrices
#print SinglePrices
#print UpgradedPrices
#print Overlaps.Forces
#print Overlaps.ramseyNumber
#check diagonalFromPrices
#check graphFromPrices
#check requestedFromPrices
set_option pp.fullNames true
#print axioms diagonalFromPrices
#print axioms graphFromPrices
#print axioms requestedFromPrices
end Tuned
