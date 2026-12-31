import P2EndpointCore
import WeightTermination

set_option autoImplicit false

namespace Aqarion.P2Endpoint

def sub (x y : Exp) : Exp :=
  ⟨x.a - y.a, x.e0 - y.e0, x.e1 - y.e1, x.e2 - y.e2, x.e3 - y.e3,
   x.b0 - y.b0, x.b1 - y.b1, x.b2 - y.b2, x.b3 - y.b3, x.c - y.c⟩

def Contains (x l : Exp) : Prop :=
  l.a ≤ x.a ∧ l.e0 ≤ x.e0 ∧ l.e1 ≤ x.e1 ∧ l.e2 ≤ x.e2 ∧ l.e3 ≤ x.e3 ∧
  l.b0 ≤ x.b0 ∧ l.b1 ≤ x.b1 ∧ l.b2 ≤ x.b2 ∧ l.b3 ≤ x.b3 ∧ l.c ≤ x.c

theorem contains_decomp {x l : Exp} (h : Contains x l) :
    x = add (sub x l) l := by
  cases x
  cases l
  simp only [Contains, sub, add, Exp.mk.injEq] at h ⊢
  omega

theorem step_of_contains {x : Exp} {p : Exp × Exp}
    (hp : p ∈ rules) (h : Contains x p.1) :
    Step x (add (sub x p.1) p.2) :=
  ⟨p, hp, sub x p.1, contains_decomp h, rfl⟩

theorem contains_of_step {x y : Exp} (h : Step x y) :
    ∃ p ∈ rules, Contains x p.1 := by
  obtain ⟨p, hp, m, rfl, _⟩ := h
  refine ⟨p, hp, ?_⟩
  cases m
  rcases p with ⟨l, r⟩
  cases l
  simp only [Contains, add]
  omega

def Irred (x : Exp) : Prop := ¬ ∃ y, Step x y

theorem irred_iff (x : Exp) :
    Irred x ↔ ∀ p ∈ rules, ¬ Contains x p.1 := by
  constructor
  · intro h p hp hc
    exact h ⟨_, step_of_contains hp hc⟩
  · rintro h ⟨y, hy⟩
    obtain ⟨p, hp, hc⟩ := contains_of_step hy
    exact h p hp hc

end Aqarion.P2Endpoint

#print axioms Aqarion.P2Endpoint.contains_decomp
#print axioms Aqarion.P2Endpoint.contains_of_step
#print axioms Aqarion.P2Endpoint.irred_iff
