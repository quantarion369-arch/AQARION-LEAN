import DegreeQuotientInjective
import DegreeQuotientHom

set_option autoImplicit false

namespace Aqarion.P2Endpoint

theorem degreeQuotientMap_additive_bijection :
    Function.Injective degreeQuotientMap ∧
    Function.Surjective degreeQuotientMap ∧
    degreeQuotientMap quotientZero = degreeImageZero ∧
    (∀ q₁ q₂ : Quotient rewriteSetoid,
      degreeImageAdd
        (degreeQuotientMap q₁)
        (degreeQuotientMap q₂) =
      degreeQuotientMap (quotientAdd q₁ q₂)) := by
  refine ⟨?_, degreeQuotientMap_surjective,
    degreeQuotientMap_zero, degreeQuotientMap_add⟩
  intro q₁ q₂ h
  exact degreeQuotientMap_injective q₁ q₂ h

#print axioms degreeQuotientMap_additive_bijection

end Aqarion.P2Endpoint
