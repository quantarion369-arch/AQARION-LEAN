import P2EndpointCore
import WeightTermination
import Irreducible

set_option autoImplicit false

namespace Aqarion.P2Endpoint

def TypeI (x : Exp) : Prop :=
  x.b0 = 0 ∧ x.b1 = 0 ∧ x.b2 = 0 ∧ x.b3 = 0 ∧
  (x.c = 0 ∨ x.a ≤ 1)

def TypeII (x : Exp) : Prop :=
  (x.a = 0 ∧ x.e0 = 0 ∧ 1 ≤ x.b0 ∧
   x.b1 = 0 ∧ x.b2 = 0 ∧ x.b3 = 0) ∨
  (x.a = 0 ∧ x.e1 = 0 ∧ x.b0 = 0 ∧
   1 ≤ x.b1 ∧ x.b2 = 0 ∧ x.b3 = 0) ∨
  (x.a = 0 ∧ x.e2 = 0 ∧ x.b0 = 0 ∧
   x.b1 = 0 ∧ 1 ≤ x.b2 ∧ x.b3 = 0) ∨
  (x.a = 0 ∧ x.e3 = 0 ∧ x.b0 = 0 ∧
   x.b1 = 0 ∧ x.b2 = 0 ∧ 1 ≤ x.b3)

theorem irreducible_iff_types (x : Exp) :
    Irred x ↔ TypeI x ∨ TypeII x := by
  rw [irred_iff]
  simp [TypeI, TypeII, rules, Contains, add,
    A, E0, E1, E2, E3, B0, B1, B2, B3, C]
  omega

theorem irreducible_degree_unique
    {x y : Exp}
    (hdeg : degree x = degree y)
    (hx : Irred x)
    (hy : Irred y) :
    x = y := by
  rw [irreducible_iff_types] at hx hy
  cases x with
  | mk a e0 e1 e2 e3 b0 b1 b2 b3 c =>
    cases y with
    | mk a' e0' e1' e2' e3' b0' b1' b2' b3' c' =>
      simp only [degree, Prod.mk.injEq] at hdeg
      simp [TypeI, TypeII] at hx hy
      simp only [Exp.mk.injEq]
      omega

#print axioms Aqarion.P2Endpoint.irreducible_iff_types
#print axioms Aqarion.P2Endpoint.irreducible_degree_unique

end Aqarion.P2Endpoint
