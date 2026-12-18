import P2EndpointCore
import WeightTermination
import StepDegree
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

/-
The classification and degree-fiber uniqueness are intentionally
left as separate proof obligations. No unverified theorem is asserted.
-/

end Aqarion.P2Endpoint
