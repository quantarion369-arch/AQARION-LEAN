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

theorem exists_irred (x : Exp) :
    ∃ y, Reach x y ∧ Irred y := by
  let P : Exp → Prop := fun x => ∃ y, Reach x y ∧ Irred y
  change P x
  apply WellFounded.induction step_wf (C := P)
  intro x ih
  change ∃ y, Reach x y ∧ Irred y
  by_cases h : Irred x
  · exact ⟨x, Reach.refl x, h⟩
  · have hstep : ∃ y, Step x y := by
      classical
      by_cases hs : ∃ y, Step x y
      · exact hs
      · exact False.elim (h hs)
    obtain ⟨y, hxy⟩ := hstep
    obtain ⟨z, hz, hirr⟩ := ih y hxy
    exact ⟨z, Reach.step hxy hz, hirr⟩

theorem common_normal_form {x y : Exp} (hd : degree x = degree y) :
    ∃ z, Reach x z ∧ Reach y z ∧ Irred z := by
  obtain ⟨zx, hx, ix⟩ := exists_irred x
  obtain ⟨zy, hy, iy⟩ := exists_irred y
  have hz : degree zx = degree zy :=
    (reach_degree hx).symm.trans (hd.trans (reach_degree hy))
  have e := irreducible_degree_unique ix iy hz
  subst e
  exact ⟨zx, hx, hy, ix⟩

end Aqarion.P2Endpoint

#print axioms Aqarion.P2Endpoint.reach_degree
#print axioms Aqarion.P2Endpoint.exists_irred
#print axioms Aqarion.P2Endpoint.common_normal_form
