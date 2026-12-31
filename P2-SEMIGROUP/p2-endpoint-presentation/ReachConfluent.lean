import NormalFormExists

namespace Aqarion.P2Endpoint

theorem reach_confluent
    {x y z : Exp}
    (hxy : Reach x y)
    (hxz : Reach x z) :
    ∃ w, Reach y w ∧ Reach z w := by
  have hd : degree y = degree z :=
    (reach_degree hxy).symm.trans (reach_degree hxz)
  obtain ⟨w, hyw, hzw, _⟩ := common_normal_form hd
  exact ⟨w, hyw, hzw⟩

#print axioms reach_confluent

end Aqarion.P2Endpoint
