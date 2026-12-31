import P2EndpointCore
import WeightTermination
import Irreducible

set_option autoImplicit false

namespace Aqarion.P2Endpoint

theorem nc {x : Exp} {p : Exp × Exp} (h : Irred x) (hp : p ∈ rules) :
    ¬ Contains x p.1 := (irred_iff x).1 h p hp

def Normal (x : Exp) : Prop :=
  ¬ (1 ≤ x.a ∧ 1 ≤ x.b0) ∧ ¬ (1 ≤ x.a ∧ 1 ≤ x.b1) ∧
  ¬ (1 ≤ x.a ∧ 1 ≤ x.b2) ∧ ¬ (1 ≤ x.a ∧ 1 ≤ x.b3) ∧
  ¬ (1 ≤ x.e0 ∧ 1 ≤ x.b0) ∧ ¬ (1 ≤ x.e1 ∧ 1 ≤ x.b1) ∧
  ¬ (1 ≤ x.e2 ∧ 1 ≤ x.b2) ∧ ¬ (1 ≤ x.e3 ∧ 1 ≤ x.b3) ∧
  ¬ (1 ≤ x.b0 ∧ 1 ≤ x.b1) ∧ ¬ (1 ≤ x.b0 ∧ 1 ≤ x.b2) ∧
  ¬ (1 ≤ x.b0 ∧ 1 ≤ x.b3) ∧ ¬ (1 ≤ x.b1 ∧ 1 ≤ x.b2) ∧
  ¬ (1 ≤ x.b1 ∧ 1 ≤ x.b3) ∧ ¬ (1 ≤ x.b2 ∧ 1 ≤ x.b3) ∧
  ¬ (2 ≤ x.a ∧ 1 ≤ x.c)

theorem irred_normal {x : Exp} (hx : Irred x) : Normal x := by
  unfold Normal
  refine ⟨?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · exact fun hc => nc hx (p := (add A B0, add (add E1 E2) E3)) (by simp [rules])
      (by simp only [Contains, add, A, B0]; omega)
  · exact fun hc => nc hx (p := (add A B1, add (add E0 E2) E3)) (by simp [rules])
      (by simp only [Contains, add, A, B1]; omega)
  · exact fun hc => nc hx (p := (add A B2, add (add E0 E1) E3)) (by simp [rules])
      (by simp only [Contains, add, A, B2]; omega)
  · exact fun hc => nc hx (p := (add A B3, add (add E0 E1) E2)) (by simp [rules])
      (by simp only [Contains, add, A, B3]; omega)
  · exact fun hc => nc hx (p := (add E0 B0, add A C)) (by simp [rules])
      (by simp only [Contains, add, E0, B0]; omega)
  · exact fun hc => nc hx (p := (add E1 B1, add A C)) (by simp [rules])
      (by simp only [Contains, add, E1, B1]; omega)
  · exact fun hc => nc hx (p := (add E2 B2, add A C)) (by simp [rules])
      (by simp only [Contains, add, E2, B2]; omega)
  · exact fun hc => nc hx (p := (add E3 B3, add A C)) (by simp [rules])
      (by simp only [Contains, add, E3, B3]; omega)
  · exact fun hc => nc hx (p := (add B0 B1, add (add C E2) E3)) (by simp [rules])
      (by simp only [Contains, add, B0, B1]; omega)
  · exact fun hc => nc hx (p := (add B0 B2, add (add C E1) E3)) (by simp [rules])
      (by simp only [Contains, add, B0, B2]; omega)
  · exact fun hc => nc hx (p := (add B0 B3, add (add C E1) E2)) (by simp [rules])
      (by simp only [Contains, add, B0, B3]; omega)
  · exact fun hc => nc hx (p := (add B1 B2, add (add C E0) E3)) (by simp [rules])
      (by simp only [Contains, add, B1, B2]; omega)
  · exact fun hc => nc hx (p := (add B1 B3, add (add C E0) E2)) (by simp [rules])
      (by simp only [Contains, add, B1, B3]; omega)
  · exact fun hc => nc hx (p := (add B2 B3, add (add C E0) E1)) (by simp [rules])
      (by simp only [Contains, add, B2, B3]; omega)
  · exact fun hc => nc hx (p := (add (add A A) C, add (add E0 E1) (add E2 E3)))
      (by simp [rules]) (by simp only [Contains, add, A, C]; omega)

end Aqarion.P2Endpoint

#print axioms Aqarion.P2Endpoint.irred_normal
