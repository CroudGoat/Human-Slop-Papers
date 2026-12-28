(* Root mean square layer normalization: a scalar "squared normalization"
   out = x^2 / (x^2 + eps). The epsilon term inside the squared denominator
   breaks scale invariance whenever eps <> 0; it disappears only at eps = 0. *)

From Coq Require Import QArith Lqa List Lia Bool.
Local Open Scope Q_scope.

Definition sq_norm_out (x eps : Q) : Q := (x * x) / (x * x + eps).

(* Total division: division by zero yields zero. *)
Lemma Qdiv_0 : forall a : Q, a / 0 == 0.
Proof. intros a. unfold Qdiv. cbn. ring. Qed.
Print Assumptions Qdiv_0.

(* A rational is its own unit: a/a = 1 when a <> 0. *)
Lemma Qdiv_same : forall a : Q, ~ a == 0 -> a / a == 1.
Proof. intros a H. unfold Qdiv. apply Qmult_inv_r. exact H. Qed.
Print Assumptions Qdiv_same.

(* Basic property: the output is even in x (sign invariance). *)
Theorem sq_norm_even :
  forall x eps : Q, sq_norm_out (- x) eps == sq_norm_out x eps.
Proof.
  intros x eps. unfold sq_norm_out.
  assert (H : (- x) * (- x) == x * x) by ring.
  rewrite H. reflexivity.
Qed.
Print Assumptions sq_norm_even.

(* Scale identity: scaling the input by c rescales the effective epsilon
   by 1/c^2. Requires c <> 0 (for c = 0 the left side collapses to 0 while
   the right side is 1 for x <> 0). *)
Theorem scale_identity :
  forall x c eps : Q, ~ c == 0 ->
    sq_norm_out (c * x) eps == sq_norm_out x (eps / (c * c)).
Proof.
  intros x c eps Hc.
  assert (Hcc : ~ (c * c) == 0) by
    (intro H0; apply Qmult_integral in H0; destruct H0 as [E1|E2]; apply Hc; assumption).
  assert (H3 : (eps / (c * c)) * (c * c) == eps)
    by (rewrite Qmult_comm; apply Qmult_div_r; exact Hcc).
  assert (H2 : x * x * (c * c) + eps / (c * c) * (c * c)
               == (c * x) * (c * x) + eps)
    by (rewrite H3; ring).
  unfold sq_norm_out.
  destruct (Qeq_dec ((c * x) * (c * x) + eps) 0) as [Hz|Hnz].
  - assert (H4 : (x * x + eps / (c * c)) * (c * c) == 0).
    { apply Qeq_trans with (x * x * (c * c) + eps / (c * c) * (c * c));
        [ring |].
      apply Qeq_trans with ((c * x) * (c * x) + eps); [exact H2 | exact Hz]. }
    assert (H5 := H4). apply Qmult_integral in H5. destruct H5 as [H5|H5].
    + rewrite Hz. rewrite H5.
      apply Qeq_trans with 0; [apply Qdiv_0 | apply Qeq_sym; apply Qdiv_0].
    + exfalso. apply Hcc. exact H5.
  - assert (Hd0 : ~ (x * x + eps / (c * c)) == 0).
    { intro Hd.
      assert (H4 : (x * x + eps / (c * c)) * (c * c) == 0)
        by (rewrite Hd; ring).
      assert (H5 : (c * x) * (c * x) + eps == 0).
      { apply Qeq_trans with (x * x * (c * c) + eps / (c * c) * (c * c));
          [apply Qeq_sym; exact H2 |].
        apply Qeq_trans with ((x * x + eps / (c * c)) * (c * c));
          [ring | exact H4]. }
      apply Hnz. exact H5. }
    field.
    split.
    + exact Hc.
    + intro HC. apply Hnz.
      apply Qeq_trans with (x * x * (c * c) + eps); [ring | exact HC].
Qed.
Print Assumptions scale_identity.

(* Witness values for x = 1/1000 and eps = 1/1000000. *)
Lemma witness_half : sq_norm_out (1#1000) (1#1000000) == 1#2.
Proof. vm_compute. reflexivity. Qed.
Print Assumptions witness_half.

Lemma witness_four_fifths : sq_norm_out ((2#1) * (1#1000)) (1#1000000) == 4#5.
Proof. vm_compute. reflexivity. Qed.
Print Assumptions witness_four_fifths.

(* Negative statement: the squared normalization is NOT scale invariant.
   Doubling x changes the output from 1/2 to 4/5. *)
Theorem scale_invariance_fails :
  ~ (sq_norm_out ((2#1) * (1#1000)) (1#1000000)
     == sq_norm_out (1#1000) (1#1000000)).
Proof.
  intro H. vm_compute in H. discriminate H.
Qed.
Print Assumptions scale_invariance_fails.

(* Corrected statement: at eps = 0 every nonzero input normalizes to 1. *)
Theorem eps_zero_unit_output :
  forall x : Q, ~ x == 0 -> sq_norm_out x 0 == 1.
Proof.
  intros x Hx.
  assert (Hxx : ~ x * x == 0) by
    (intro H; apply Qmult_integral in H; destruct H as [E1|E2]; apply Hx; assumption).
  unfold sq_norm_out.
  assert (Hz : x * x + 0 == x * x) by ring.
  rewrite Hz.
  apply Qdiv_same. exact Hxx.
Qed.
Print Assumptions eps_zero_unit_output.
