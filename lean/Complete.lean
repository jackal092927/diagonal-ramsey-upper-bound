import Window.Final
import Conditional

namespace Tuned
open Overlaps Filter Real
set_option maxRecDepth 100000
set_option maxHeartbeats 50000000

theorem same_singles : extendedOffers = FineSolo.extendedOffers := by rfl

theorem allListed : ListedPrices := by
  intro s P hp
  exact Subthree.listed_price P hp

theorem allSingles : SinglePrices := by
  intro a ha s P ho v hi
  rw [same_singles] at ha
  exact FineSolo.admissible a ha P ho hi

theorem allUpgrades : UpgradedPrices := by
  intro s P t ht ho v hv hv' hi
  exact Heat.Scalar.upgrade Heat.Scalar.checked Heat.Schedule.unconditional P t ht ho v hv hv' hi

theorem diagonal :
    limsup (fun n : ℕ => (ramseyNumber n n : ℝ) ^ (1/(n:ℝ))) atTop ≤ exp 1.092548494432196 ∧
    exp 1.092548494432196 < 2.981864 ∧
    ∃ N : ℕ, ∀ n : ℕ, N ≤ n → (ramseyNumber n n : ℝ) < (2.981864:ℝ)^n :=
  diagonalFromPrices allListed allSingles allUpgrades

theorem exact_graph :
    ∃ N : ℕ, ∀ k : ℕ, N ≤ k → ∃ r : ℕ,
      IsLeast {m : ℕ | ∀ G : SimpleGraph (Fin m),
        (∃ X, G.IsNClique k X) ∨ (∃ X, G.IsNIndepSet k X)} r ∧
      r * 1000000 ^ k < 2981864 ^ k :=
  graphFromPrices allListed allSingles allUpgrades

theorem requested :
    ∃ N : ℕ, ∀ k : ℕ, N ≤ k → ramseyNumber k k * 1000000 ^ k < 2981923 ^ k :=
  requestedFromPrices allListed allSingles allUpgrades

#check diagonal
#check exact_graph
#check requested
set_option pp.fullNames true
#print axioms same_singles
#print axioms allListed
#print axioms allSingles
#print axioms allUpgrades
#print axioms diagonal
#print axioms exact_graph
#print axioms requested
end Tuned
