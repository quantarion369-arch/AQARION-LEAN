import P2EndpointCore
import WeightTermination
import Irreducible
import IrreducibleNormal
import NormalCases

set_option autoImplicit false

namespace Aqarion.P2Endpoint

theorem types_unique {x y : Exp}
    (hx : TypeI x ∨ TypeII x) (hy : TypeI y ∨ TypeII y)
    (hd : degree x = degree y) : x = y := by
  have key : x.a = y.a ∧ x.e0 = y.e0 ∧ x.e1 = y.e1 ∧ x.e2 = y.e2 ∧
      x.e3 = y.e3 ∧ x.b0 = y.b0 ∧ x.b1 = y.b1 ∧ x.b2 = y.b2 ∧
      x.b3 = y.b3 ∧ x.c = y.c := by
    unfold TypeI TypeII at hx hy
    simp only [degree, Prod.mk.injEq, Int.ofNat_eq_natCast] at hd
    rcases hx with hx | hx | hx | hx | hx <;>
    rcases hy with hy | hy | hy | hy | hy <;>
    omega
  obtain ⟨k1, k2, k3, k4, k5, k6, k7, k8, k9, k10⟩ := key
  cases x
  cases y
  simp only [Exp.mk.injEq]
  exact ⟨k1, k2, k3, k4, k5, k6, k7, k8, k9, k10⟩

theorem irreducible_degree_unique {x y : Exp}
    (hx : Irred x) (hy : Irred y) (hd : degree x = degree y) : x = y :=
  types_unique (irred_types hx) (irred_types hy) hd

end Aqarion.P2Endpoint

#print axioms Aqarion.P2Endpoint.types_unique
#print axioms Aqarion.P2Endpoint.irreducible_degree_unique
