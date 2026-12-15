import P2EndpointCore

set_option autoImplicit false

namespace Aqarion.P2Endpoint

-- Family I: A * B_i = product of E_j for j != i

theorem degree_AB1 :
    degree (add A B1) = degree (add (add E0 E2) E3) := by decide

theorem weight_AB1 :
    weight (add A B1) > weight (add (add E0 E2) E3) := by decide

theorem degree_AB2 :
    degree (add A B2) = degree (add (add E0 E1) E3) := by decide

theorem weight_AB2 :
    weight (add A B2) > weight (add (add E0 E1) E3) := by decide

theorem degree_AB3 :
    degree (add A B3) = degree (add (add E0 E1) E2) := by decide

theorem weight_AB3 :
    weight (add A B3) > weight (add (add E0 E1) E2) := by decide

-- Family II: E_i * B_i = A * C

theorem degree_E1B1 :
    degree (add E1 B1) = degree (add A C) := by decide

theorem weight_E1B1 :
    weight (add E1 B1) > weight (add A C) := by decide

theorem degree_E2B2 :
    degree (add E2 B2) = degree (add A C) := by decide

theorem weight_E2B2 :
    weight (add E2 B2) > weight (add A C) := by decide

theorem degree_E3B3 :
    degree (add E3 B3) = degree (add A C) := by decide

theorem weight_E3B3 :
    weight (add E3 B3) > weight (add A C) := by decide

-- Family III: B_i * B_j = C * product of E_l
-- for l outside {i,j}.

theorem degree_B0B1 :
    degree (add B0 B1) = degree (add (add C E2) E3) := by decide

theorem weight_B0B1 :
    weight (add B0 B1) > weight (add (add C E2) E3) := by decide

theorem degree_B0B2 :
    degree (add B0 B2) = degree (add (add C E1) E3) := by decide

theorem weight_B0B2 :
    weight (add B0 B2) > weight (add (add C E1) E3) := by decide

theorem degree_B0B3 :
    degree (add B0 B3) = degree (add (add C E1) E2) := by decide

theorem weight_B0B3 :
    weight (add B0 B3) > weight (add (add C E1) E2) := by decide

theorem degree_B1B2 :
    degree (add B1 B2) = degree (add (add C E0) E3) := by decide

theorem weight_B1B2 :
    weight (add B1 B2) > weight (add (add C E0) E3) := by decide

theorem degree_B1B3 :
    degree (add B1 B3) = degree (add (add C E0) E2) := by decide

theorem weight_B1B3 :
    weight (add B1 B3) > weight (add (add C E0) E2) := by decide

theorem degree_B2B3 :
    degree (add B2 B3) = degree (add (add C E0) E1) := by decide

theorem weight_B2B3 :
    weight (add B2 B3) > weight (add (add C E0) E1) := by decide

end Aqarion.P2Endpoint
#print axioms Aqarion.P2Endpoint.degree_AB1
#print axioms Aqarion.P2Endpoint.weight_AB1
#print axioms Aqarion.P2Endpoint.degree_AB2
#print axioms Aqarion.P2Endpoint.weight_AB2
#print axioms Aqarion.P2Endpoint.degree_AB3
#print axioms Aqarion.P2Endpoint.weight_AB3
#print axioms Aqarion.P2Endpoint.degree_E1B1
#print axioms Aqarion.P2Endpoint.weight_E1B1
#print axioms Aqarion.P2Endpoint.degree_E2B2
#print axioms Aqarion.P2Endpoint.weight_E2B2
#print axioms Aqarion.P2Endpoint.degree_E3B3
#print axioms Aqarion.P2Endpoint.weight_E3B3
#print axioms Aqarion.P2Endpoint.degree_B0B1
#print axioms Aqarion.P2Endpoint.weight_B0B1
#print axioms Aqarion.P2Endpoint.degree_B0B2
#print axioms Aqarion.P2Endpoint.weight_B0B2
#print axioms Aqarion.P2Endpoint.degree_B0B3
#print axioms Aqarion.P2Endpoint.weight_B0B3
#print axioms Aqarion.P2Endpoint.degree_B1B2
#print axioms Aqarion.P2Endpoint.weight_B1B2
#print axioms Aqarion.P2Endpoint.degree_B1B3
#print axioms Aqarion.P2Endpoint.weight_B1B3
#print axioms Aqarion.P2Endpoint.degree_B2B3
#print axioms Aqarion.P2Endpoint.weight_B2B3
