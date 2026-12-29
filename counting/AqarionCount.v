Require Import Arith Lia.
Theorem criterion_iff : forall N E Y q,
  q = E + Y - 1 -> 1 <= E -> 1 <= Y -> (N <= q + E <-> N <= 2*E + Y - 1).
Proof. intros; lia. Qed.
Theorem necessity_arith : forall N E Y m,
  N + Y - 1 <= 2*m -> m = E + Y - 1 -> 1 <= E -> 1 <= Y -> N <= 2*E + Y - 1.
Proof. intros; lia. Qed.
Theorem class_times_lt : forall E X rho s q,
  rho < E -> s + 2 <= X -> E*X <= q + E -> rho + E*s < q.
Proof.
  intros E X rho s q H1 H2 H3.
  assert (E*(s+2) <= E*X) by (apply Nat.mul_le_mono_l; exact H2).
  nia.
Qed.
Print Assumptions class_times_lt.
