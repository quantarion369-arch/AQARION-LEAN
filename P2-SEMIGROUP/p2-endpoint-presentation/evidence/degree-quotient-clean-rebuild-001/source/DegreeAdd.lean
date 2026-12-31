import P2EndpointCore

set_option autoImplicit false

namespace Aqarion.P2Endpoint

/-- Componentwise addition on five-coordinate degree vectors. -/
def degreeAdd
    (u v : Int × Int × Int × Int × Int) :
    Int × Int × Int × Int × Int :=
  (u.1 + v.1,
   u.2.1 + v.2.1,
   u.2.2.1 + v.2.2.1,
   u.2.2.2.1 + v.2.2.2.1,
   u.2.2.2.2 + v.2.2.2.2)

/-- The degree map preserves exponent-vector addition. -/
theorem degree_add (x y : Exp) :
    degree (add x y) = degreeAdd (degree x) (degree y) := by
  simp [degreeAdd, degree, add] <;> omega

#print axioms degree_add

end Aqarion.P2Endpoint
