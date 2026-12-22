import Complete
import Sharp
namespace Tuned
open Overlaps
theorem sharp :
    ∃ N : ℕ, ∀ k : ℕ, N ≤ k →
      ramseyNumber k k * 10000000000000000 ^ k < 29818636603802120 ^ k :=
  sharpFromPrices allListed allSingles allUpgrades
set_option pp.fullNames true
#print axioms sharp
#check sharp
end Tuned
