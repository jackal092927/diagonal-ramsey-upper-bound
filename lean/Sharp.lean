import Conditional

namespace Tuned
open Overlaps Filter Real
set_option maxHeartbeats 12000000
set_option maxRecDepth 30000

theorem tightUpper : exp (2*0.546274247216098) < 2.981863660380212 := by
  have h := Real.sum_range_le_log_div (x := 19818636603802120/39818636603802120)
    (by norm_num) (by norm_num) 36
  rw [show (1+(19818636603802120:ℝ)/39818636603802120)/(1-19818636603802120/39818636603802120)
          = 2.981863660380212 by norm_num] at h
  rw [← Real.lt_log_iff_exp_lt (by norm_num)]
  norm_num [Finset.sum_range_succ] at h ⊢
  linarith only [h]

-- Lower bound on this particular profile's exponential ONLY.
theorem tightLower : 2.9818636603802119 < exp (2*0.546274247216098) := by
  have h := Real.log_div_le_sum_range_add (x := 19818636603802119/39818636603802119)
    (by norm_num) (by norm_num) 36
  rw [show (1+(19818636603802119:ℝ)/39818636603802119)/(1-19818636603802119/39818636603802119)
          = 2.9818636603802119 by norm_num] at h
  rw [← Real.log_lt_iff_lt_exp (by norm_num)]
  norm_num [Finset.sum_range_succ] at h ⊢
  linarith only [h]

theorem sharpFromPrices (listed : ListedPrices) (single : SinglePrices)
    (upgrades : UpgradedPrices) :
    ∃ N : ℕ, ∀ k : ℕ, N ≤ k →
      ramseyNumber k k * 10000000000000000 ^ k < 29818636603802120 ^ k := by
  have h := eventually_atTop.mp (any_base (Proof.criterion
    (validatedPrices listed single upgrades)) tightUpper)
  exact GraphConclusion.integer (by norm_num) (by norm_num) h

set_option pp.fullNames true
#print axioms tightLower
#print axioms tightUpper
#print axioms sharpFromPrices
#check sharpFromPrices
end Tuned
