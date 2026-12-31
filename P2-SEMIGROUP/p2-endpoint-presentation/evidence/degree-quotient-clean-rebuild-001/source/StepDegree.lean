import P2EndpointCore
import WeightTermination

set_option autoImplicit false

namespace Aqarion.P2Endpoint

theorem degree_add_congr (m x y : Exp) (h : degree x = degree y) :
    degree (add m x) = degree (add m y) := by
  simp only [degree, add, Prod.mk.injEq, Int.ofNat_eq_coe] at h ⊢
  omega

theorem step_degree {x y : Exp} (h : Step x y) : degree x = degree y := by
  obtain ⟨p, hp, m, rfl, rfl⟩ := h
  exact degree_add_congr m p.1 p.2 (rules_degree p hp)

end Aqarion.P2Endpoint

#print axioms Aqarion.P2Endpoint.degree_add_congr
#print axioms Aqarion.P2Endpoint.step_degree
