(* Autoformer: autocorrelation delay (lag) selection computed on the
   batch-averaged series. Averaging heterogeneous series before selecting
   the lag can produce a lag different from every constituent series. *)

From Coq Require Import QArith Lqa List Lia Bool.
Local Open Scope Q_scope.

Definition qlt_bool (x y : Q) : bool := Qle_bool x y && negb (Qeq_bool x y).

(* A time series is a length-3 signal indexed by position. *)
Definition series := nat -> Q.

Definition u_series : series :=
  fun t => match t with 0%nat => 2 | 1%nat => 1 | _ => 0 end.
Definition v_series : series :=
  fun t => match t with 0%nat => 0 | 1%nat => 4 | _ => 0 end.

(* Batch dimension pooling: the batch mean series. *)
Definition avg_series (x y : series) : series :=
  fun t => (x t + y t) * (1#2).

(* The paper's delay score: the autocorrelation estimate collapses to the
   single first-position product x_0 * x_tau. *)
Definition acorr (x : series) (tau : nat) : Q := x 0%nat * x tau.

(* Delay selection: first argmax over candidate lags 0, 1, 2. *)
Definition delay (x : series) : nat :=
  if qlt_bool (acorr x 0) (acorr x 1) then 1%nat
  else if qlt_bool (acorr x 0) (acorr x 2) then 2%nat
  else 0%nat.

(* Basic property: batch averaging is symmetric in its two arguments. *)
Theorem batch_mean_symmetric :
  forall (x y : series) (t : nat), avg_series x y t == avg_series y x t.
Proof. intros x y t. unfold avg_series. ring. Qed.
Print Assumptions batch_mean_symmetric.

(* Basic property: batch averaging is idempotent on homogeneous batches. *)
Theorem batch_mean_idempotent :
  forall (x : series) (t : nat), avg_series x x t == x t.
Proof. intros x t. unfold avg_series. ring. Qed.
Print Assumptions batch_mean_idempotent.

(* Witness: the batch mean of u and v is (1, 5/2, 0). *)
Lemma batch_mean_values :
  avg_series u_series v_series 0%nat == 1 /\
  avg_series u_series v_series 1%nat == 5#2 /\
  avg_series u_series v_series 2%nat == 0.
Proof.
  split; [vm_compute; reflexivity |].
  split; vm_compute; reflexivity.
Qed.
Print Assumptions batch_mean_values.

(* The single series selects delay 0. *)
Lemma single_series_delay : delay u_series = 0%nat.
Proof. vm_compute. reflexivity. Qed.
Print Assumptions single_series_delay.

(* The batch mean selects delay 1. *)
Lemma batch_mean_delay : delay (avg_series u_series v_series) = 1%nat.
Proof. vm_compute. reflexivity. Qed.
Print Assumptions batch_mean_delay.

(* Negative statement: pooling over a heterogeneous batch before delay
   selection does NOT preserve the per-series delay (witness: u, v). *)
Theorem batch_mean_delay_differs :
  ~ (delay (avg_series u_series v_series) = delay u_series).
Proof.
  intro H. vm_compute in H. discriminate H.
Qed.
Print Assumptions batch_mean_delay_differs.

(* Corrected statement: a homogeneous batch preserves the delay. *)
Theorem homogeneous_batch_preserves_delay :
  delay (avg_series u_series u_series) = delay u_series.
Proof. vm_compute. reflexivity. Qed.
Print Assumptions homogeneous_batch_preserves_delay.
