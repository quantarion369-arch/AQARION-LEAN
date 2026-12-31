import DegreeQuotient
import DegreeAdd

set_option autoImplicit false

namespace Aqarion.P2Endpoint

theorem degree_add_respects_equivalence
    (a₁ a₂ b₁ b₂ : Exp)
    (ha : RewriteEqv a₁ a₂)
    (hb : RewriteEqv b₁ b₂) :
    degree (add a₁ b₁) = degree (add a₂ b₂) := by
  rw [degree_add, degree_add, eqv_degree ha, eqv_degree hb]

theorem add_respects_equivalence
    (a₁ a₂ b₁ b₂ : Exp)
    (ha : RewriteEqv a₁ a₂)
    (hb : RewriteEqv b₁ b₂) :
    RewriteEqv (add a₁ b₁) (add a₂ b₂) := by
  apply degree_eqv_iff.mpr
  exact degree_add_respects_equivalence a₁ a₂ b₁ b₂ ha hb

def quotientAdd :
    Quotient rewriteSetoid →
    Quotient rewriteSetoid →
    Quotient rewriteSetoid :=
  Quotient.lift₂
    (fun x y => Quotient.mk rewriteSetoid (add x y))
    (by
      intro a₁ b₁ a₂ b₂ ha hb
      apply Quotient.sound
      exact add_respects_equivalence a₁ a₂ b₁ b₂ ha hb)

#print quotientAdd
#print axioms degree_add_respects_equivalence
#print axioms add_respects_equivalence
#print axioms quotientAdd

end Aqarion.P2Endpoint
