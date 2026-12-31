import DegreeAdd

set_option autoImplicit false

namespace Aqarion.P2Endpoint

/-- Zero element of the five-coordinate degree space. -/
def degreeZero : Int × Int × Int × Int × Int :=
  (0, 0, 0, 0, 0)

/-- Left identity for componentwise degree addition. -/
theorem degreeAdd_zero_left (u : Int × Int × Int × Int × Int) :
    degreeAdd degreeZero u = u := by
  simp [degreeAdd, degreeZero]

/-- Right identity for componentwise degree addition. -/
theorem degreeAdd_zero_right (u : Int × Int × Int × Int × Int) :
    degreeAdd u degreeZero = u := by
  simp [degreeAdd, degreeZero]

/-- Associativity of componentwise degree addition. -/
theorem degreeAdd_assoc
    (u v w : Int × Int × Int × Int × Int) :
    degreeAdd (degreeAdd u v) w =
      degreeAdd u (degreeAdd v w) := by
  simp [degreeAdd, Int.add_assoc]

#print axioms degreeAdd_zero_left
#print axioms degreeAdd_zero_right
#print axioms degreeAdd_assoc

end Aqarion.P2Endpoint
