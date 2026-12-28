(* Auxiliary-loss-free load balancing: per-step sign-based bias updates on a
   two-expert router. With near-tied scores (51/100 vs 49/100) and update
   rate u = 2/100, the router oscillates: each step is fully imbalanced
   ((2,0) then (0,2)) while the cumulative load (2,2) looks balanced, so the
   cumulative-balance statistic masks the per-step imbalance. *)

From Coq Require Import QArith Lqa List Lia Bool.
Local Open Scope Q_scope.

Definition qlt_bool (x y : Q) : bool := Qle_bool x y && negb (Qeq_bool x y).

Lemma qlt_false : forall x y : Q, x == y -> qlt_bool x y = false.
Proof.
  intros x y H. unfold qlt_bool.
  rewrite (Qeq_eq_bool _ _ H). destruct (Qle_bool x y); reflexivity.
Qed.
Print Assumptions qlt_false.

(* Rational embedding of a count. *)
Definition qn (n : nat) : Q := Qmake (Z.of_nat n) 1%positive.

Definition update_rate : Q := 2#100.
Definition score1 : Q := 51#100.
Definition score2 : Q := 49#100.

(* One step: two tokens are sent to the argmax expert; a tie splits them. *)
Definition route_step (s1 s2 b1 b2 : Q) : nat * nat :=
  if qlt_bool (s2 + b2) (s1 + b1) then (2%nat, 0%nat)
  else if qlt_bool (s1 + b1) (s2 + b2) then (0%nat, 2%nat)
  else (1%nat, 1%nat).

(* Load skew towards expert A. *)
Definition skew (l : nat * nat) : Q := qn (fst l) - qn (snd l).

(* Sign of a rational, used by the bias update. *)
Definition qsign (x : Q) : Q :=
  if qlt_bool x 0 then -1 else if qlt_bool 0 x then 1 else 0.

(* Per-step update: the expert overloaded during the step is pushed down. *)
Definition update_bias (b1 b2 : Q) (l : nat * nat) : Q * Q :=
  (b1 - update_rate * qsign (skew l),
   b2 - update_rate * qsign (- skew l)).

(* Two-step trajectory with the near-tied scores. *)
Definition step1_load : nat * nat := route_step score1 score2 0 0.
Definition biases2 : Q * Q := update_bias 0 0 step1_load.
Definition step2_load : nat * nat :=
  route_step score1 score2 (fst biases2) (snd biases2).
Definition cum_load : nat * nat :=
  ((fst step1_load + fst step2_load)%nat, (snd step1_load + snd step2_load)%nat).
Definition biases3 : Q * Q :=
  update_bias (fst biases2) (snd biases2) step2_load.

(* Basic property: each step dispatches exactly two tokens. *)
Theorem tokens_conserved :
  forall s1 s2 b1 b2 : Q,
    (fst (route_step s1 s2 b1 b2) + snd (route_step s1 s2 b1 b2))%nat = 2%nat.
Proof.
  intros s1 s2 b1 b2. unfold route_step.
  destruct (qlt_bool (s2+b2) (s1+b1)); destruct (qlt_bool (s1+b1) (s2+b2));
  reflexivity.
Qed.
Print Assumptions tokens_conserved.

(* Step 1 is fully imbalanced: both tokens go to expert A. *)
Lemma step1_imbalanced : step1_load = (2%nat, 0%nat).
Proof. vm_compute. reflexivity. Qed.
Print Assumptions step1_imbalanced.

(* Step 2 flips: both tokens go to expert B. *)
Lemma step2_imbalanced : step2_load = (0%nat, 2%nat).
Proof. vm_compute. reflexivity. Qed.
Print Assumptions step2_imbalanced.

(* The cumulative load after two steps is nevertheless balanced. *)
Lemma cumulative_balanced : cum_load = (2%nat, 2%nat).
Proof. vm_compute. reflexivity. Qed.
Print Assumptions cumulative_balanced.

(* The oscillation has period two: the biases reset after the second step. *)
Lemma oscillation_period_two :
  route_step score1 score2 (fst biases3) (snd biases3) = step1_load.
Proof. vm_compute. reflexivity. Qed.
Print Assumptions oscillation_period_two.

(* Negative statement: cumulative balance does NOT imply step balance.
   The witness trajectory has skew cum_load == 0 but skew step1_load == 2. *)
Theorem cumulative_balance_masks_imbalance :
  ~ (skew cum_load == 0 -> skew step1_load == 0).
Proof.
  intro H.
  assert (Hc : skew cum_load == 0) by (vm_compute; reflexivity).
  specialize (H Hc).
  vm_compute in H. discriminate H.
Qed.
Print Assumptions cumulative_balance_masks_imbalance.

(* Corrected statement: with equal scores and equal biases the step load
   is balanced, i.e. the per-step skew is zero. *)
Theorem equal_scores_step_balanced :
  forall s b1 b2 : Q, b1 == b2 -> route_step s s b1 b2 = (1%nat, 1%nat).
Proof.
  intros s b1 b2 H.
  assert (He : s + b1 == s + b2) by (rewrite H; reflexivity).
  assert (Hf1 : qlt_bool (s + b2) (s + b1) = false)
    by (apply qlt_false; apply Qeq_sym; exact He).
  assert (Hf2 : qlt_bool (s + b1) (s + b2) = false)
    by (apply qlt_false; exact He).
  unfold route_step.
  rewrite Hf1, Hf2.
  reflexivity.
Qed.
Print Assumptions equal_scores_step_balanced.

Corollary equal_scores_zero_skew :
  forall s b1 b2 : Q, b1 == b2 -> skew (route_step s s b1 b2) == 0.
Proof.
  intros s b1 b2 H. rewrite (equal_scores_step_balanced s b1 b2 H).
  vm_compute. reflexivity.
Qed.
Print Assumptions equal_scores_zero_skew.
