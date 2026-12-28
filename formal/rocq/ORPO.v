(* ORPO: monolithic preference optimization. The implementation subtracts
   token masks elementwise and multiplies token probabilities over whole
   padded rows, so PAD positions survive in the differenced tensor and PAD
   probabilities enter the preference product, reversing the preference
   order. Removing right PADs before the product restores the order. *)

From Coq Require Import QArith Lqa List Lia Bool.
Import ListNotations.
Local Open Scope Q_scope.

(* Product of a list of token probabilities. *)
Definition qprod (xs : list Q) : Q := fold_right Qmult 1 xs.

(* Elementwise mask subtraction (truncated subtraction on 0/1 masks). *)
Fixpoint mask_difference (a b : list nat) : list nat :=
  match a, b with
  | x :: a', y :: b' => (x - y)%nat :: mask_difference a' b'
  | _, _ => []
  end.

(* Attention/response masks of the chosen and rejected rows: the last
   position is PAD in the chosen row, positions 2-4 are PAD in the
   rejected row. *)
Definition mask_c : list nat := [1%nat; 1%nat; 1%nat; 0%nat].
Definition mask_r : list nat := [1%nat; 0%nat; 0%nat; 0%nat].

(* Token probabilities of the padded rows; the trailing PAD token has
   probability 1/1000 in the chosen row and 9/10 in the rejected row. *)
Definition pc_full : list Q := [99#100; 5#10; 1#1; 1#1000].
Definition pr_full : list Q := [315#1000; 1#1; 1#1; 9#10].

(* Token probabilities restricted to the mask-supported (non-PAD) prefix. *)
Definition pc_tokens : list Q := [99#100; 5#10; 1#1].
Definition pr_tokens : list Q := [315#1000].

(* Basic property: subtracting a mask from itself zeroes every entry. *)
Theorem difference_self_zero :
  forall m : list nat, mask_difference m m = repeat 0%nat (length m).
Proof.
  induction m as [| x m IH]; simpl.
  - reflexivity.
  - rewrite Nat.sub_diag. rewrite IH. reflexivity.
Qed.
Print Assumptions difference_self_zero.

(* Basic property: on equal-length rows the difference keeps every position,
   including PAD positions. *)
Theorem difference_keeps_all_positions :
  forall m1 m2 : list nat, length m1 = length m2 ->
    length (mask_difference m1 m2) = length m1.
Proof.
  intros m1 m2. revert m2.
  induction m1 as [| x m1 IH]; intros m2 Hlen.
  - destruct m2; simpl in *; [reflexivity | discriminate].
  - destruct m2 as [| y m2]; simpl in *.
    + discriminate.
    + injection Hlen as Hlen'.
      rewrite IH by exact Hlen'. reflexivity.
Qed.
Print Assumptions difference_keeps_all_positions.

(* Witness: the differenced mask is [0;1;1;0]; the PAD slot (position 4)
   survives as a zero entry rather than being removed. *)
Lemma difference_witness :
  mask_difference mask_c mask_r = [0%nat; 1%nat; 1%nat; 0%nat].
Proof. vm_compute. reflexivity. Qed.
Print Assumptions difference_witness.

Lemma pad_slot_remains :
  nth 3%nat (mask_difference mask_c mask_r) 0%nat = 0%nat /\
  length (mask_difference mask_c mask_r) = 4%nat.
Proof.
  split.
  - rewrite difference_witness. reflexivity.
  - rewrite difference_witness. reflexivity.
Qed.
Print Assumptions pad_slot_remains.

(* The ground-truth preference order on the token-only products:
   315/1000 < 495/1000. *)
Lemma real_preference : (qprod pr_tokens < qprod pc_tokens).
Proof. vm_compute. exact eq_refl. Qed.
Print Assumptions real_preference.

(* Negative statement: multiplying over the padded rows (chosen PAD factor
   1/1000, rejected PAD factor 9/10) reverses the preference, so the buggy
   product ordering no longer certifies the preference. *)
Theorem pad_reverses_preference :
  ~ (qprod pr_full < qprod pc_full).
Proof.
  intro H. vm_compute in H. discriminate H.
Qed.
Print Assumptions pad_reverses_preference.

(* Corrected statement: trimming each row to its mask-supported prefix
   (removing right PADs) recovers the token-only products and hence the
   true preference order. *)
Lemma trim_c : firstn 3%nat pc_full = pc_tokens.
Proof. reflexivity. Qed.
Print Assumptions trim_c.

Lemma trim_r : firstn 1%nat pr_full = pr_tokens.
Proof. reflexivity. Qed.
Print Assumptions trim_r.

Theorem pad_stripped_preserves_order :
  (qprod (firstn 1%nat pr_full) < qprod (firstn 3%nat pc_full)).
Proof.
  rewrite trim_r. rewrite trim_c. exact real_preference.
Qed.
Print Assumptions pad_stripped_preserves_order.
