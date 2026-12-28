(* DeepSeek-V3 (arXiv:2412.19437, eqs. 16-20): tokens are dispatched by
   score + bias, while the auxiliary loss counts selections from the unbiased
   scores. With scores (51/100, 49/100) and (49/100, 51/100), a bias of 3/100
   on expert A sends both tokens to A, yet the auxiliary loss still sees one
   token per expert and keeps its balanced value 1. *)

From Coq Require Import QArith Lqa List Lia Bool.
Import ListNotations.
Local Open Scope Q_scope.

(* A token is its pair of routing scores for experts A and B. *)
Definition token : Type := (Q * Q)%type.

(* Expert A wins only with a strictly larger biased score. *)
Definition picks_A (bias : Q) (t : token) : bool :=
  negb (Qle_bool (fst t + bias) (snd t)).

Definition count (f : token -> bool) (ts : list token) : nat :=
  length (filter f ts).

(* Loads (A, B) under a given bias on expert A. *)
Definition loads (bias : Q) (ts : list token) : nat * nat :=
  (count (picks_A bias) ts, count (fun t => negb (picks_A bias t)) ts).

(* Eq. 16: actual dispatch uses the biased scores. *)
Definition dispatch (bias : Q) (ts : list token) : nat * nat := loads bias ts.

(* Eq. 18: the auxiliary count uses the original scores only. *)
Definition aux_count (ts : list token) : nat * nat :=
  (count (fun t => negb (Qle_bool (fst t) (snd t))) ts,
   count (fun t => Qle_bool (fst t) (snd t)) ts).

Definition qn (n : nat) : Q := Qmake (Z.of_nat n) 1%positive.
Definition qsum (xs : list Q) : Q := fold_right Qplus 0 xs.

(* Eq. 17 for two experts and alpha = 1: 2 * sum_i f_i * mean(p_i). *)
Definition aux_loss (ts : list token) : Q :=
  let n := qn (length ts) in
  2 * (qn (fst (aux_count ts)) / n * (qsum (map fst ts) / n)
       + qn (snd (aux_count ts)) / n * (qsum (map snd ts) / n)).

Definition batch : list token := [(51#100, 49#100); (49#100, 51#100)].

(* Both tokens go to expert A under bias 3/100. *)
Lemma biased_dispatch_witness : dispatch (3#100) batch = (2%nat, 0%nat).
Proof. vm_compute. reflexivity. Qed.
Print Assumptions biased_dispatch_witness.

(* The auxiliary count of the same batch is balanced. *)
Lemma aux_count_witness : aux_count batch = (1%nat, 1%nat).
Proof. vm_compute. reflexivity. Qed.
Print Assumptions aux_count_witness.

(* The auxiliary loss of the same batch is 1, its balanced value. *)
Lemma aux_loss_witness : aux_loss batch == 1.
Proof. vm_compute. reflexivity. Qed.
Print Assumptions aux_loss_witness.

(* Negative statement: aux loss 1 does not imply a balanced dispatch. *)
Theorem aux_loss_blind_to_bias :
  ~ (forall (bias : Q) (ts : list token),
       aux_loss ts == 1 -> fst (dispatch bias ts) = snd (dispatch bias ts)).
Proof.
  intro H. specialize (H (3#100) batch aux_loss_witness).
  rewrite biased_dispatch_witness in H. discriminate H.
Qed.
Print Assumptions aux_loss_blind_to_bias.

Lemma count_ext :
  forall (f g : token -> bool) (ts : list token),
    (forall t, f t = g t) -> count f ts = count g ts.
Proof.
  intros f g ts H. unfold count. rewrite (filter_ext f g H ts). reflexivity.
Qed.
Print Assumptions count_ext.

Lemma picks_A_zero_bias :
  forall (bias : Q) (t : token),
    bias == 0 -> picks_A bias t = negb (Qle_bool (fst t) (snd t)).
Proof.
  intros bias t Hb. unfold picks_A.
  assert (E : fst t + bias == fst t) by (rewrite Hb; ring).
  rewrite E. reflexivity.
Qed.
Print Assumptions picks_A_zero_bias.

(* Corrected statement: with zero bias, dispatch equals the auxiliary count
   for every batch and every score. *)
Theorem zero_bias_dispatch_eq_aux :
  forall (bias : Q) (ts : list token),
    bias == 0 -> dispatch bias ts = aux_count ts.
Proof.
  intros bias ts Hb. unfold dispatch, loads, aux_count. f_equal.
  - apply count_ext. intros t. apply picks_A_zero_bias. exact Hb.
  - apply count_ext. intros t. rewrite (picks_A_zero_bias bias t Hb).
    apply negb_involutive.
Qed.
Print Assumptions zero_bias_dispatch_eq_aux.
