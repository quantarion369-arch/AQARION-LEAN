import P2EndpointCore

set_option autoImplicit false

namespace Aqarion.P2Endpoint

def rules : List (Exp × Exp) := [
  (add A B0, add (add E1 E2) E3),
  (add A B1, add (add E0 E2) E3),
  (add A B2, add (add E0 E1) E3),
  (add A B3, add (add E0 E1) E2),
  (add E0 B0, add A C),
  (add E1 B1, add A C),
  (add E2 B2, add A C),
  (add E3 B3, add A C),
  (add B0 B1, add (add C E2) E3),
  (add B0 B2, add (add C E1) E3),
  (add B0 B3, add (add C E1) E2),
  (add B1 B2, add (add C E0) E3),
  (add B1 B3, add (add C E0) E2),
  (add B2 B3, add (add C E0) E1),
  (add (add A A) C, add (add E0 E1) (add E2 E3))
]

theorem rules_length : rules.length = 15 := by decide

theorem rules_degree : ∀ p ∈ rules, degree p.1 = degree p.2 := by decide

theorem rules_decrease : ∀ p ∈ rules, weight p.2 < weight p.1 := by decide

theorem weight_add (m x : Exp) :
    weight (add m x) = weight m + weight x := by
  simp only [weight, add]
  omega

def Step (x y : Exp) : Prop :=
  ∃ p ∈ rules, ∃ m : Exp, x = add m p.1 ∧ y = add m p.2

theorem step_decrease {x y : Exp} (h : Step x y) :
    weight y < weight x := by
  obtain ⟨p, hp, m, rfl, rfl⟩ := h
  have h1 := rules_decrease p hp
  rw [weight_add, weight_add]
  omega

theorem step_wf : WellFounded (fun y x : Exp => Step x y) :=
  Subrelation.wf (fun {y x} h => step_decrease h) (measure weight).wf

end Aqarion.P2Endpoint

#print axioms Aqarion.P2Endpoint.rules_length
#print axioms Aqarion.P2Endpoint.rules_degree
#print axioms Aqarion.P2Endpoint.rules_decrease
#print axioms Aqarion.P2Endpoint.weight_add
#print axioms Aqarion.P2Endpoint.step_decrease
#print axioms Aqarion.P2Endpoint.step_wf
