import DegreeQuotient

set_option autoImplicit false

namespace Aqarion.P2Endpoint

theorem degreeQuotientMap_injective :
    ∀ q1 q2 : Quotient rewriteSetoid,
      degreeQuotientMap q1 = degreeQuotientMap q2 →
      q1 = q2 := by
  intro q1 q2
  refine Quotient.inductionOn₂ q1 q2 ?_
  intro x y h
  change
    (⟨degree x, ⟨x, rfl⟩⟩ : DegreeImage) =
    (⟨degree y, ⟨y, rfl⟩⟩ : DegreeImage) at h
  have hdeg : degree x = degree y :=
    congrArg Subtype.val h
  apply Quotient.sound
  exact degree_eqv_iff.mpr hdeg

theorem degreeQuotientMap_bijective :
    (∀ q1 q2 : Quotient rewriteSetoid,
      degreeQuotientMap q1 = degreeQuotientMap q2 →
      q1 = q2) ∧
    (∀ d : DegreeImage,
      ∃ q : Quotient rewriteSetoid,
        degreeQuotientMap q = d) :=
  ⟨degreeQuotientMap_injective,
   degreeQuotientMap_surjective⟩

#print axioms degreeQuotientMap_injective
#print axioms degreeQuotientMap_bijective

end Aqarion.P2Endpoint
