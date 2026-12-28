(* Differential Transformer: keys are duplicated across paired heads. The
   flat duplication (each key repeated k times in place) and the paired
   duplication (the whole key list repeated k times) have the same shape but
   differ as soon as adjacent keys differ; they agree only at k = 1. *)

From Coq Require Import QArith Lqa List Lia Bool.
Import ListNotations.
Local Open Scope Q_scope.

(* Flat duplication: each key repeated k consecutive times. *)
Definition flat_duplicate (k : nat) (xs : list Q) : list Q :=
  concat (map (fun x => repeat x k) xs).

(* Paired duplication: the whole key list repeated k times. *)
Definition pair_duplicate (k : nat) (xs : list Q) : list Q :=
  concat (repeat xs k).

Lemma length_flat :
  forall (k : nat) (xs : list Q),
    length (flat_duplicate k xs) = (k * length xs)%nat.
Proof.
  intros k xs. unfold flat_duplicate. induction xs as [| x xs IH]; simpl.
  - rewrite Nat.mul_0_r. reflexivity.
  - rewrite app_length, repeat_length, IH. lia.
Qed.
Print Assumptions length_flat.

Lemma length_pair :
  forall (k : nat) (xs : list Q),
    length (pair_duplicate k xs) = (k * length xs)%nat.
Proof.
  intros k xs. unfold pair_duplicate. induction k as [| k IH]; simpl.
  - reflexivity.
  - rewrite app_length, IH. lia.
Qed.
Print Assumptions length_pair.

(* Basic property: both duplication schemes preserve the key count, so the
   shape alone cannot detect the difference. *)
Theorem duplication_lengths_agree :
  forall (k : nat) (xs : list Q),
    length (flat_duplicate k xs) = length (pair_duplicate k xs).
Proof.
  intros k xs. rewrite length_flat, length_pair. reflexivity.
Qed.
Print Assumptions duplication_lengths_agree.

(* Witness: for the key pair (a,b) = (0,1) the two schemes give
   (a,a,b,b) and (a,b,a,b). *)
Lemma flat_witness : flat_duplicate 2%nat [0; 1] = [0; 0; 1; 1].
Proof. reflexivity. Qed.
Print Assumptions flat_witness.

Lemma pair_witness : pair_duplicate 2%nat [0; 1] = [0; 1; 0; 1].
Proof. reflexivity. Qed.
Print Assumptions pair_witness.

(* Negative statement: the flat and paired duplications are NOT the same
   tensor (witness: k = 2 on the key list [0;1]). *)
Theorem duplication_schemes_differ :
  ~ (flat_duplicate 2%nat [0; 1] = pair_duplicate 2%nat [0; 1]).
Proof.
  intro H. vm_compute in H. discriminate H.
Qed.
Print Assumptions duplication_schemes_differ.

(* Corrected statement: with duplication count 1 both schemes reduce to the
   identity, hence agree. *)
Lemma flat_dup_one : forall xs : list Q, flat_duplicate 1%nat xs = xs.
Proof.
  intros xs. unfold flat_duplicate. induction xs as [| x xs IH].
  - reflexivity.
  - simpl. f_equal. exact IH.
Qed.
Print Assumptions flat_dup_one.

Lemma pair_dup_one : forall xs : list Q, pair_duplicate 1%nat xs = xs.
Proof.
  intros xs. unfold pair_duplicate. simpl. apply app_nil_r.
Qed.
Print Assumptions pair_dup_one.

Theorem single_duplication_agrees :
  forall xs : list Q, flat_duplicate 1%nat xs = pair_duplicate 1%nat xs.
Proof.
  intros xs. rewrite flat_dup_one, pair_dup_one. reflexivity.
Qed.
Print Assumptions single_duplication_agrees.
