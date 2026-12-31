import DegreeQuotientAdd

set_option autoImplicit false

namespace Aqarion.P2Endpoint

def expZero : Exp :=
  ⟨0, 0, 0, 0, 0, 0, 0, 0, 0, 0⟩

theorem add_zero_right (x : Exp) :
    add x expZero = x := by
  cases x
  rfl

theorem add_zero_left (x : Exp) :
    add expZero x = x := by
  cases x
  simp [add, expZero]

theorem add_assoc (x y z : Exp) :
    add (add x y) z = add x (add y z) := by
  cases x
  cases y
  cases z
  simp [add, Nat.add_assoc]

def quotientZero : Quotient rewriteSetoid :=
  Quotient.mk rewriteSetoid expZero

theorem quotientAdd_zero_right
    (q : Quotient rewriteSetoid) :
    quotientAdd q quotientZero = q := by
  refine Quotient.inductionOn q ?_
  intro x
  change
    Quotient.mk rewriteSetoid (add x expZero) =
    Quotient.mk rewriteSetoid x
  rw [add_zero_right]

theorem quotientAdd_zero_left
    (q : Quotient rewriteSetoid) :
    quotientAdd quotientZero q = q := by
  refine Quotient.inductionOn q ?_
  intro x
  change
    Quotient.mk rewriteSetoid (add expZero x) =
    Quotient.mk rewriteSetoid x
  rw [add_zero_left]

theorem quotientAdd_assoc
    (q₁ q₂ q₃ : Quotient rewriteSetoid) :
    quotientAdd (quotientAdd q₁ q₂) q₃ =
    quotientAdd q₁ (quotientAdd q₂ q₃) := by
  refine Quotient.inductionOn q₁ ?_
  intro x
  refine Quotient.inductionOn q₂ ?_
  intro y
  refine Quotient.inductionOn q₃ ?_
  intro z
  change
    Quotient.mk rewriteSetoid (add (add x y) z) =
    Quotient.mk rewriteSetoid (add x (add y z))
  rw [add_assoc]

#print axioms add_zero_right
#print axioms add_zero_left
#print axioms add_assoc
#print axioms quotientAdd_zero_right
#print axioms quotientAdd_zero_left
#print axioms quotientAdd_assoc

end Aqarion.P2Endpoint
