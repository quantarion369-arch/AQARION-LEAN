import DegreeMonoid
import DegreeQuotientMonoid

set_option autoImplicit false

namespace Aqarion.P2Endpoint

def degreeImageZero : DegreeImage :=
  ⟨degreeZero, by
    refine ⟨expZero, ?_⟩
    simp [degree, expZero, degreeZero]⟩

noncomputable def degreeImageAdd
    (u v : DegreeImage) : DegreeImage := by
  let x := Classical.choose u.property
  let y := Classical.choose v.property
  have hx : degree x = u.val := Classical.choose_spec u.property
  have hy : degree y = v.val := Classical.choose_spec v.property
  refine ⟨degreeAdd u.val v.val, ?_⟩
  refine ⟨add x y, ?_⟩
  rw [← hx, ← hy]
  exact degree_add x y

theorem degreeImageAdd_zero_right (u : DegreeImage) :
    degreeImageAdd u degreeImageZero = u := by
  apply Subtype.ext
  change degreeAdd u.val degreeZero = u.val
  exact degreeAdd_zero_right u.val

theorem degreeImageAdd_zero_left (u : DegreeImage) :
    degreeImageAdd degreeImageZero u = u := by
  apply Subtype.ext
  change degreeAdd degreeZero u.val = u.val
  exact degreeAdd_zero_left u.val

theorem degreeImageAdd_assoc
    (u v w : DegreeImage) :
    degreeImageAdd (degreeImageAdd u v) w =
    degreeImageAdd u (degreeImageAdd v w) := by
  apply Subtype.ext
  change
    degreeAdd (degreeAdd u.val v.val) w.val =
    degreeAdd u.val (degreeAdd v.val w.val)
  exact degreeAdd_assoc u.val v.val w.val

#print axioms degreeImageZero
#print axioms degreeImageAdd
#print axioms degreeImageAdd_zero_right
#print axioms degreeImageAdd_zero_left
#print axioms degreeImageAdd_assoc

end Aqarion.P2Endpoint
