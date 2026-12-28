(* LongBench token-level F1 scoring. The harness strips comment lines
   (starting with #, //, or a backtick) from the prediction only. A gold
   answer consisting entirely of comment lines is reproduced exactly, yet
   the prediction side is emptied and scores 0; symmetric preprocessing
   keeps the perfect-match score. *)

From Coq Require Import QArith Lqa List Lia Bool.
Import ListNotations.
Local Open Scope Q_scope.

(* Line marks: the three comment prefixes and plain code. *)
Inductive mark : Type := Hash | Slash | Backtick | Plain.

(* A document: a list of lines, each with a mark and its tokens. *)
Definition document : Type := list (mark * list nat).

(* The sanitizer drops lines carrying a comment prefix. *)
Definition is_comment (m : mark) : bool :=
  match m with Plain => false | _ => true end.

Definition sanitize (d : document) : document :=
  filter (fun l => negb (is_comment (fst l))) d.

(* Token sequence of a document (comment text included). *)
Definition doc_tokens (d : document) : list nat := concat (map snd d).

(* Multiset intersection size: walk the gold tokens, consuming one matched
   prediction occurrence per gold token. *)
Fixpoint rem1 (t : nat) (xs : list nat) : list nat :=
  match xs with
  | [] => []
  | x :: xs' => if Nat.eqb t x then xs' else x :: rem1 t xs'
  end.

Fixpoint overlap (p g : list nat) : nat :=
  match g with
  | [] => 0%nat
  | t :: g' => (if existsb (fun x => Nat.eqb t x) p then 1%nat else 0%nat)
               + overlap (rem1 t p) g'
  end.

Definition qn (n : nat) : Q := Qmake (Z.of_nat n) 1%positive.

(* Token-level F1; two empty token lists count as perfect agreement. *)
Definition f1_score (p g : list nat) : Q :=
  if andb (Nat.eqb (length p) 0%nat) (Nat.eqb (length g) 0%nat) then 1
  else qn ((2 * overlap p g)%nat) / qn ((length p + length g)%nat).

Lemma Qeq_le : forall x y : Q, x == y -> x <= y.
Proof.
  intros x y H. unfold Qle, Qeq in *. rewrite H. lia.
Qed.
Print Assumptions Qeq_le.

Lemma Qdiv_same : forall x : Q, ~ x == 0 -> x / x == 1.
Proof.
  intros x H. unfold Qdiv. apply Qmult_inv_r. exact H.
Qed.
Print Assumptions Qdiv_same.

Lemma qn_nonzero : forall a : nat, a <> 0%nat -> ~ (qn a == 0).
Proof.
  intros a Ha H0. unfold qn, Qeq in H0. cbn in H0. lia.
Qed.
Print Assumptions qn_nonzero.

(* Multiset self-overhead: the intersection of a multiset with itself is
   its full size. *)
Lemma overlap_self : forall p : list nat, overlap p p = length p.
Proof.
  induction p as [| t p IH].
  - reflexivity.
  - simpl. rewrite (Nat.eqb_refl t). simpl. rewrite IH. reflexivity.
Qed.
Print Assumptions overlap_self.

(* Basic property: an exact match scores 1, whatever the tokens. *)
Theorem exact_match_scores_one : forall p : list nat, f1_score p p == 1.
Proof.
  intros p. destruct p as [| t p'].
  - vm_compute. reflexivity.
  - unfold f1_score. cbn [length Nat.eqb andb].
    rewrite overlap_self.
    change (length (t :: p')) with (S (length p')).
    assert (Hlen : (2 * S (length p'))%nat = (S (length p') + S (length p'))%nat)
      by lia.
    rewrite Hlen.
    apply Qdiv_same.
    assert (H2 : (S (length p') + S (length p'))%nat <> 0%nat) by lia.
    apply qn_nonzero. exact H2.
Qed.
Print Assumptions exact_match_scores_one.

(* A gold answer made entirely of comment lines. *)
Definition witness_doc : document :=
  [(Hash, [1%nat]); (Slash, [2%nat])].

Lemma sanitize_empties : sanitize witness_doc = [].
Proof. reflexivity. Qed.
Print Assumptions sanitize_empties.

Lemma buggy_prediction_tokens : doc_tokens (sanitize witness_doc) = [].
Proof. reflexivity. Qed.
Print Assumptions buggy_prediction_tokens.

Lemma gold_tokens_nonempty : doc_tokens witness_doc <> [].
Proof.
  intro H. vm_compute in H. discriminate H.
Qed.
Print Assumptions gold_tokens_nonempty.

(* The unsanitized exact copy of the gold would score 1. *)
Lemma exact_copy_scores_one :
  f1_score (doc_tokens witness_doc) (doc_tokens witness_doc) == 1.
Proof. apply exact_match_scores_one. Qed.
Print Assumptions exact_copy_scores_one.

(* Negative statement: under the asymmetric sanitize-the-prediction-only
   pipeline, the exact copy of the gold answer scores 0, not 1. *)
Theorem asymmetric_sanitize_zeroes_score :
  ~ (f1_score (doc_tokens (sanitize witness_doc)) (doc_tokens witness_doc) == 1).
Proof.
  intro H. vm_compute in H. discriminate H.
Qed.
Print Assumptions asymmetric_sanitize_zeroes_score.

(* Corrected statement: with the same sanitization applied to both sides,
   every document still agrees perfectly with itself. *)
Theorem symmetric_sanitize_preserves_perfect :
  forall d : document,
    f1_score (doc_tokens (sanitize d)) (doc_tokens (sanitize d)) == 1.
Proof.
  intros d. apply exact_match_scores_one.
Qed.
Print Assumptions symmetric_sanitize_preserves_perfect.
