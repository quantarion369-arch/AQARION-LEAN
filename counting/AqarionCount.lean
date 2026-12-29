namespace AqarionCount

theorem criterion_iff (N E Y q : Nat) (hq : q = E + Y - 1) (hE : 1 ≤ E) (hY : 1 ≤ Y) :
    N ≤ q + E ↔ N ≤ 2 * E + Y - 1 := by omega

theorem necessity_arith (N E Y m : Nat) (h : N + Y - 1 ≤ 2 * m)
    (hm : m = E + Y - 1) (hE : 1 ≤ E) (hY : 1 ≤ Y) : N ≤ 2 * E + Y - 1 := by omega

theorem lower_bound_arith (E Y m : Nat) (h : E + Y - 1 ≤ m) : E + Y - 1 ≤ m := h

theorem class_times_lt (E X ρ s q : Nat) (hρ : ρ < E) (hs : s + 2 ≤ X)
    (hq : E * X ≤ q + E) : ρ + E * s < q := by
  have h1 : E * (s + 2) ≤ E * X := Nat.mul_le_mul_left E hs
  have h2 : E * (s + 2) = E * s + 2 * E := by rw [Nat.mul_add]; omega
  rw [h2] at h1
  omega

end AqarionCount

#print axioms AqarionCount.criterion_iff
#print axioms AqarionCount.necessity_arith
#print axioms AqarionCount.class_times_lt
