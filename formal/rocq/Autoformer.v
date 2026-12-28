(* Autoformer (arXiv:2106.13008) delay selection. Training takes the top-k of
   the batch-averaged correlation scores; inference takes the top-k of each
   series separately. Averaging a heterogeneous batch can select a delay that
   a series would not select alone. *)

From Coq Require Import QArith Lqa List Lia Bool.
Local Open Scope Q_scope.

Definition qlt_bool (x y : Q) : bool := negb (Qle_bool y x).

(* Query-key cross-correlation R_QK(tau) of one series at delays 0, 1, 2,
   already averaged over heads and channels. It is an autocorrelation only
   when query and key come from the same signal. *)
Definition corr_scores := nat -> Q.

Definition u_scores : corr_scores :=
  fun tau => match tau with 0%nat => 2 | 1%nat => 1 | _ => 0 end.
Definition v_scores : corr_scores :=
  fun tau => match tau with 1%nat => 4 | _ => 0 end.

(* Training path: mean of the scores over a batch of two series. *)
Definition batch_mean (x y : corr_scores) : corr_scores :=
  fun tau => (x tau + y tau) * (1#2).

(* Top-1 delay among 0, 1, 2; ties go to the smaller delay. *)
Definition delay (x : corr_scores) : nat :=
  if qlt_bool (x 0%nat) (x 1%nat) && negb (qlt_bool (x 1%nat) (x 2%nat)) then 1%nat
  else if qlt_bool (x 0%nat) (x 2%nat) && qlt_bool (x 1%nat) (x 2%nat) then 2%nat
  else 0%nat.

(* The selected delay attains the maximum score. *)
Theorem delay_is_argmax :
  forall (x : corr_scores) (tau : nat), (tau < 3)%nat -> x tau <= x (delay x).
Proof.
  intros x tau Ht.
  assert (Hlt : forall a b : Q, qlt_bool a b = true -> a < b).
  { intros a b H. unfold qlt_bool in H. apply negb_true_iff in H.
    apply Qnot_le_lt. intro Hle. apply Qle_bool_iff in Hle. congruence. }
  assert (Hge : forall a b : Q, qlt_bool a b = false -> b <= a).
  { intros a b H. unfold qlt_bool in H. apply negb_false_iff in H.
    apply Qle_bool_iff. exact H. }
  unfold delay.
  destruct (qlt_bool (x 0%nat) (x 1%nat)) eqn:H01;
    destruct (qlt_bool (x 1%nat) (x 2%nat)) eqn:H12;
    destruct (qlt_bool (x 0%nat) (x 2%nat)) eqn:H02; cbn [andb negb];
    repeat match goal with
    | H : qlt_bool _ _ = true |- _ => apply Hlt in H
    | H : qlt_bool _ _ = false |- _ => apply Hge in H
    end;
    destruct tau as [| [| [| tau]]]; try lia; lra.
Qed.
Print Assumptions delay_is_argmax.

Theorem batch_mean_symmetric :
  forall (x y : corr_scores) (tau : nat), batch_mean x y tau == batch_mean y x tau.
Proof. intros x y tau. unfold batch_mean. ring. Qed.
Print Assumptions batch_mean_symmetric.

(* Witness: the batch mean of u and v is (1, 5/2, 0). *)
Lemma batch_mean_values :
  batch_mean u_scores v_scores 0%nat == 1 /\
  batch_mean u_scores v_scores 1%nat == 5#2 /\
  batch_mean u_scores v_scores 2%nat == 0.
Proof. repeat split; vm_compute; reflexivity. Qed.
Print Assumptions batch_mean_values.

(* Alone, u selects delay 0; batched with v, it is given delay 1. *)
Lemma witness_delays :
  delay u_scores = 0%nat /\ delay (batch_mean u_scores v_scores) = 1%nat.
Proof. split; vm_compute; reflexivity. Qed.
Print Assumptions witness_delays.

(* Negative statement: the batch-averaged delay is not always the per-series
   delay. *)
Theorem batch_mean_delay_differs :
  ~ (forall x y : corr_scores, delay (batch_mean x y) = delay x).
Proof.
  intro H. specialize (H u_scores v_scores). vm_compute in H. discriminate H.
Qed.
Print Assumptions batch_mean_delay_differs.

(* The mean of a homogeneous batch is the per-series correlation. *)
Theorem batch_mean_idempotent :
  forall (u : corr_scores) (tau : nat), batch_mean u u tau == u tau.
Proof. intros u tau. unfold batch_mean. ring. Qed.
Print Assumptions batch_mean_idempotent.

(* The delay depends on scores only up to rational equality. *)
Lemma delay_ext :
  forall x y : corr_scores, (forall tau, x tau == y tau) -> delay x = delay y.
Proof.
  intros x y H. unfold delay, qlt_bool.
  assert (E : forall a b : nat, Qle_bool (x a) (x b) = Qle_bool (y a) (y b)).
  { intros a b. rewrite (H a), (H b). reflexivity. }
  rewrite !E. reflexivity.
Qed.
Print Assumptions delay_ext.

(* Corrected statement: every homogeneous batch (u, u) preserves the delay. *)
Theorem homogeneous_batch_preserves_delay :
  forall u : corr_scores, delay (batch_mean u u) = delay u.
Proof. intros u. apply delay_ext. apply batch_mean_idempotent. Qed.
Print Assumptions homogeneous_batch_preserves_delay.
