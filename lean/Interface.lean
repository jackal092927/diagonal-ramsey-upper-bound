import Tuned.Fill

/- The three exact upstream inputs. All quantifiers, linking hypotheses, interval
   bounds and old support fields have their original types. -/
namespace Tuned
open Subthree
open Subthree.Grid

def ListedPrices : Prop :=
  ∀ {s : Setting} (P : Subthree.Plan s), Subthree.Listed P → P.Admissible

def SinglePrices : Prop :=
  ∀ (a : Outer), a ∈ extendedOffers → ∀ {s : Setting} (P : Subthree.Plan s),
    Linked a.o s → ∀ {v : ℝ}, Interpolates P a.z a.z v → P.Admissible

def UpgradedPrices : Prop :=
  ∀ {s : Setting} (P : Subthree.Plan s) (t : Span), t ∈ Heat.Proof.upgraded →
    Linked t.o s → ∀ v : ℝ, 0 ≤ v → v ≤ 1 → Interpolates P t.lo t.hi v → P.Admissible

theorem validatedPrices (listed : ListedPrices) (single : SinglePrices)
    (upgrades : UpgradedPrices) : Proof.Pay := by
  intro s P a ha ho v hv hv' hi
  rcases ha with ⟨b,hb,hu⟩|⟨r,hr,rfl⟩|⟨t,ht,rfl⟩
  · exact listed P ⟨b,hb,_,_,_,hu,ho,v,hv,hv',hi⟩
  · exact single r hr P ho hi
  rcases List.mem_append.mp ht with ht|ht
  · exact upgrades P t ht ho v hv hv' hi
  · simp [Heat.Proof.ordinary] at ht

#print axioms validatedPrices
end Tuned
