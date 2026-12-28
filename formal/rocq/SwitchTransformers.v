(* Switch Transformers: consistency of the router balance loss.
   Two experts; fA is the fraction of tokens routed to expert A, pA the
   target fraction for the same expert. The balance loss is the scaled
   agreement term between the two routing distributions. *)

From Coq Require Import QArith Lqa List Lia Bool.
Local Open Scope Q_scope.

(* Balance loss between realized fraction fA and target fraction pA. *)
Definition switch_loss (fA pA : Q) : Q :=
  2 * (fA * pA + (1 - fA) * (1 - pA)).

(* Identity: the loss is the balanced value 1 shifted by the product of the
   two deviations from 1/2. Holds unconditionally. *)
Theorem loss_shift_identity :
  forall fA pA : Q,
    switch_loss fA pA == 1 + 4 * (fA - (1#2)) * (pA - (1#2)).
Proof.
  intros fA pA. unfold switch_loss. ring.
Qed.
Print Assumptions loss_shift_identity.

(* Witness computation: the counterexample pair (3/4, 77/200) yields
   loss 177/200, strictly below 1. *)
Lemma witness_loss_value : switch_loss (3#4) (77#200) == 177#200.
Proof. vm_compute. reflexivity. Qed.
Print Assumptions witness_loss_value.

(* Negative statement: the loss is NOT bounded below by 1 in general.
   The pair (3/4, 77/200) is an explicit witness. *)
Theorem loss_below_one : ~ (1 <= switch_loss (3#4) (77#200)).
Proof.
  intro H. vm_compute in H. exact (H eq_refl).
Qed.
Print Assumptions loss_below_one.

(* Corrected statement: if the realized and target fractions agree, the
   loss is at least 1. By the identity above, the loss equals 1 whenever
   fA = 1/2 or pA = 1/2, not only when both do. *)
Theorem matched_loss_ge_one :
  forall fA pA : Q, fA == pA -> 1 <= switch_loss fA pA.
Proof.
  intros fA pA H.
  assert (Hq : forall y : Q, 0 <= y * y) by (intros; nra).
  unfold switch_loss. rewrite H.
  assert (E : 2 * (pA * pA + (1 - pA) * (1 - pA))
              == (2*pA - 1)*(2*pA - 1) + 1) by ring.
  rewrite E.
  assert (Hs : 0 <= (2*pA - 1)*(2*pA - 1)) by (apply (Hq (2*pA - 1))).
  revert Hs. generalize ((2*pA - 1)*(2*pA - 1)) as s. intros s Hs. lra.
Qed.
Print Assumptions matched_loss_ge_one.
