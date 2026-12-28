(* DeepSeek-V3 style auxiliary-loss-free routing: a constant additive bias
   on expert A's score. Two experts with equal scores; a two-token batch is
   dispatched by argmax of (score + bias), with round-robin tie-breaking.
   A nonzero constant bias collapses the batch onto one expert even though
   the auxiliary-loss-based reference dispatch is balanced. *)

From Coq Require Import QArith Lqa List Lia Bool.
Import ListNotations.
Local Open Scope Q_scope.

Definition qlt_bool (x y : Q) : bool := Qle_bool x y && negb (Qeq_bool x y).

Lemma qlt_false : forall x y : Q, x == y -> qlt_bool x y = false.
Proof.
  intros x y H. unfold qlt_bool.
  rewrite (Qeq_eq_bool _ _ H). destruct (Qle_bool x y); reflexivity.
Qed.
Print Assumptions qlt_false.

(* Expert scores (equal) and the constant bias added to expert A. *)
Definition score_A : Q := 1#2.
Definition score_B : Q := 1#2.
Definition bias : Q := 3#100.

(* Batch of two tokens; token i routes to expert 0 if score_A + b wins,
   to expert 1 if score_B wins, and alternates on a tie. *)
Definition route_expert (b : Q) (i : nat) : nat :=
  if qlt_bool score_B (score_A + b) then 0%nat
  else if qlt_bool (score_A + b) score_B then 1%nat
  else match i with 0%nat => 0%nat | 1%nat => 1%nat | _ => 0%nat end.

Definition batch : list nat := [0%nat; 1%nat].

Definition dispatch (b : Q) : nat * nat :=
  let routes := map (route_expert b) batch in
  (count_occ Nat.eq_dec routes 0%nat, count_occ Nat.eq_dec routes 1%nat).

(* Reference: the auxiliary-loss-balanced dispatch splits the batch. *)
Definition aux_balanced : nat * nat := (1%nat, 1%nat).

(* Rational embedding of the load counts. *)
Definition qn (n : nat) : Q := Qmake (Z.of_nat n) 1%positive.

(* Fraction of tokens sent to expert A; its squared deviation from 1/2 is
   the auxiliary balance loss. *)
Definition frac_A (d : nat * nat) : Q := qn (fst d) / (qn (fst d) + qn (snd d)).
Definition aux_loss (f : Q) : Q := (2*f - 1) * (2*f - 1).

(* Basic property: the balance loss is symmetric in the two experts. *)
Theorem aux_loss_symmetry : forall f : Q, aux_loss f == aux_loss (1 - f).
Proof. intros f. unfold aux_loss. ring. Qed.
Print Assumptions aux_loss_symmetry.

(* Witness: with bias = 3/100 every token goes to expert A. *)
Lemma biased_dispatch_witness : dispatch (3#100) = (2%nat, 0%nat).
Proof. vm_compute. reflexivity. Qed.
Print Assumptions biased_dispatch_witness.

(* The biased dispatch realizes the maximal auxiliary loss 1. *)
Lemma biased_aux_loss : aux_loss (frac_A (dispatch (3#100))) == 1.
Proof.
  rewrite biased_dispatch_witness. vm_compute. reflexivity.
Qed.
Print Assumptions biased_aux_loss.

(* The balanced dispatch realizes auxiliary loss 0. *)
Lemma balanced_aux_loss : aux_loss (frac_A aux_balanced) == 0.
Proof. vm_compute. reflexivity. Qed.
Print Assumptions balanced_aux_loss.

(* Negative statement: a nonzero constant bias does NOT reproduce the
   auxiliary-loss-balanced dispatch (witness: bias = 3/100). *)
Theorem biased_dispatch_not_balanced :
  ~ (dispatch (3#100) = aux_balanced).
Proof.
  intro H. vm_compute in H. discriminate H.
Qed.
Print Assumptions biased_dispatch_not_balanced.

(* Corrected statement: with zero bias the dispatch is balanced. *)
Theorem zero_bias_dispatch_balanced :
  forall b : Q, b == 0 -> dispatch b = aux_balanced.
Proof.
  intros b Hb.
  assert (He : score_A + b == score_A) by (unfold score_A; rewrite Hb; ring).
  assert (H1 : qlt_bool score_B (score_A + b) = false)
    by (apply qlt_false; apply Qeq_sym; exact He).
  assert (H2 : qlt_bool (score_A + b) score_B = false)
    by (apply qlt_false; exact He).
  unfold dispatch, route_expert, aux_balanced, batch.
  rewrite H1, H2. reflexivity.
Qed.
Print Assumptions zero_bias_dispatch_balanced.
