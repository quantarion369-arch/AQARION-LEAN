import P2EndpointCore
import WeightTermination
import StepDegree
import Irreducible
import IrreducibleNormal
import NormalCases
import NormalUnique

set_option autoImplicit false

namespace Aqarion.P2Endpoint

inductive Reach : Exp → Exp → Prop
  | refl (x : Exp) : Reach x x
  | step {x y z : Exp} : Step x y → Reach y z → Reach x z

theorem reach_degree {x y : Exp} (h : Reach x y) : degree x = degree y := by
  induction h with
  | refl => rfl
  | step hs _ ih => exact (step_degree hs).trans ih

theorem exists_irred : ∀ (n : Nat) (x : Exp), weight x = n →
    ∃ y, Reach x y ∧ Irred y := by
  intro n
  induction n using Nat.strong_induction_on with
  | _ n ih =>
    intro x hx
    by_cases h : Irred x
    · exact ⟨x, Reach.refl x, h⟩
    · have h' : ∃ y, Step x y := by
        classical
        by_cases hstep : ∃ y, Step x y
        · exact hstep
        · exact False.elim (h hstep)
      obtain ⟨y, hxy⟩ := h'
      have hlt : weight y < n := by
        rw [← hx]
        exact step_decrease hxy
      obtain ⟨z, hz, hirr⟩ := ih (weight y) hlt y rfl
      exact ⟨z, Reach.step hxy hz, hirr⟩

theorem common_normal_form {x y : Exp} (hd : degree x = degree y) :
    ∃ z, Reach x z ∧ Reach y z ∧ Irred z := by
  obtain ⟨zx, hx, ix⟩ := exists_irred _ x rfl
  obtain ⟨zy, hy, iy⟩ := exists_irred _ y rfl
  have hz : degree zx = degree zy :=
    (reach_degree hx).symm.trans (hd.trans (reach_degree hy))
  have e := irreducible_degree_unique ix iy hz
  subst e
  exact ⟨zx, hx, hy, ix⟩

end Aqarion.P2Endpoint

#print axioms Aqarion.P2Endpoint.reach_degree
#print axioms Aqarion.P2Endpoint.exists_irred
#print axioms Aqarion.P2Endpoint.common_normal_form
