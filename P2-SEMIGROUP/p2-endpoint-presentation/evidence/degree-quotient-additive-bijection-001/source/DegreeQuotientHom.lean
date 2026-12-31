import DegreeImageMonoid

set_option autoImplicit false

namespace Aqarion.P2Endpoint

theorem degreeQuotientMap_zero :
    degreeQuotientMap quotientZero = degreeImageZero := by
  apply Subtype.ext
  change degree expZero = degreeZero
  simp [degree, expZero, degreeZero]

theorem degreeQuotientMap_add
    (q₁ q₂ : Quotient rewriteSetoid) :
    degreeImageAdd
      (degreeQuotientMap q₁)
      (degreeQuotientMap q₂) =
    degreeQuotientMap (quotientAdd q₁ q₂) := by
  refine Quotient.inductionOn₂ q₁ q₂ ?_
  intro x y
  apply Subtype.ext
  change degreeAdd (degree x) (degree y) =
    degree (add x y)
  exact (degree_add x y).symm

#print axioms degreeQuotientMap_zero
#print axioms degreeQuotientMap_add

end Aqarion.P2Endpoint
