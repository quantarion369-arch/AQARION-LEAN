import P2EndpointCore
import WeightTermination
import Irreducible
import IrreducibleNormal

set_option autoImplicit false

namespace Aqarion.P2Endpoint

def TypeI (x : Exp) : Prop :=
  x.b0 = 0 ∧ x.b1 = 0 ∧ x.b2 = 0 ∧ x.b3 = 0 ∧ (x.c = 0 ∨ x.a ≤ 1)

def TypeII (x : Exp) : Prop :=
  (x.a = 0 ∧ x.e0 = 0 ∧ 1 ≤ x.b0 ∧ x.b1 = 0 ∧ x.b2 = 0 ∧ x.b3 = 0) ∨
  (x.a = 0 ∧ x.e1 = 0 ∧ x.b0 = 0 ∧ 1 ≤ x.b1 ∧ x.b2 = 0 ∧ x.b3 = 0) ∨
  (x.a = 0 ∧ x.e2 = 0 ∧ x.b0 = 0 ∧ x.b1 = 0 ∧ 1 ≤ x.b2 ∧ x.b3 = 0) ∨
  (x.a = 0 ∧ x.e3 = 0 ∧ x.b0 = 0 ∧ x.b1 = 0 ∧ x.b2 = 0 ∧ 1 ≤ x.b3)

theorem normal_types {x : Exp} (h : Normal x) : TypeI x ∨ TypeII x := by
  unfold Normal at h
  obtain ⟨h1, h2, h3, h4, h5, h6, h7, h8, h9, h10, h11, h12, h13, h14, h15⟩ := h
  unfold TypeI TypeII
  by_cases hb0 : 1 ≤ x.b0
  · right; left; omega
  by_cases hb1 : 1 ≤ x.b1
  · right; right; left; omega
  by_cases hb2 : 1 ≤ x.b2
  · right; right; right; left; omega
  by_cases hb3 : 1 ≤ x.b3
  · right; right; right; right; omega
  · left; omega

theorem irred_types {x : Exp} (hx : Irred x) : TypeI x ∨ TypeII x :=
  normal_types (irred_normal hx)

end Aqarion.P2Endpoint

#print axioms Aqarion.P2Endpoint.normal_types
#print axioms Aqarion.P2Endpoint.irred_types
