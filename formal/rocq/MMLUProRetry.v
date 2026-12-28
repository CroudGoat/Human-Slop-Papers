(* MMLU-Pro style evaluation with "retry until correct" scoring. The grader
   appends a fixed, content-independent answer sequence (A, B, C) to the
   model's own answer and stops at the first candidate matching the gold.
   With four questions whose gold answers are A, B, C, D and first answers
   A, D, D, C, only one first answer is correct, yet the retry mechanism
   scores three of the four. *)

From Coq Require Import QArith Lqa List Lia Bool.
Import ListNotations.
Local Open Scope Q_scope.

Inductive option_letter : Type := A | B | C | D.

Definition opt_eqb (x y : option_letter) : bool :=
  match x, y with
  | A, A => true | B, B => true | C, C => true | D, D => true
  | _, _ => false
  end.

Lemma opt_eqb_refl : forall x : option_letter, opt_eqb x x = true.
Proof. intros x. destruct x; reflexivity. Qed.
Print Assumptions opt_eqb_refl.

Lemma opt_eqb_eq : forall x y : option_letter, opt_eqb x y = true -> x = y.
Proof.
  intros x y H. destruct x; destruct y; try discriminate H; reflexivity.
Qed.
Print Assumptions opt_eqb_eq.

Lemma opt_eqb_sym :
  forall x y : option_letter, opt_eqb x y = opt_eqb y x.
Proof. intros x y. destruct x; destruct y; reflexivity. Qed.
Print Assumptions opt_eqb_sym.

(* Four questions; gold answers and the model's first answers. *)
Definition golds : list option_letter := [A; B; C; D].
Definition raw_answers : list option_letter := [A; D; D; C].
Definition questions : list nat := [0%nat; 1%nat; 2%nat; 3%nat].

(* The content-independent retry sequence appended by the grader. *)
Definition retry_sequence : list option_letter := [A; B; C].

(* First-try correctness: the raw answer matches the gold answer. *)
Definition first_try_correct (q : nat) : bool :=
  opt_eqb (nth q raw_answers A) (nth q golds A).

(* Retry correctness: some candidate in (raw answer, then A, B, C) matches
   the gold answer - "stop at the first correct candidate". *)
Definition retry_correct (q : nat) : bool :=
  existsb (opt_eqb (nth q golds A)) (nth q raw_answers A :: retry_sequence).

(* Parametric version: k extra candidates (k = 0 means no retries). *)
Definition retry_correct_k (k : nat) (q : nat) : bool :=
  existsb (opt_eqb (nth q golds A))
          (nth q raw_answers A :: firstn k retry_sequence).

(* Number of correct answers over a question list. *)
Definition count_true (f : nat -> bool) (qs : list nat) : nat :=
  fold_right (fun q acc => ((if f q then 1%nat else 0%nat) + acc)%nat) 0%nat qs.

(* Basic property: counting correct answers is monotone under pointwise
   implication of the per-question correctness flags. *)
Lemma count_true_le :
  forall (f g : nat -> bool) (qs : list nat),
    (forall q, f q = true -> g q = true) ->
      (count_true f qs <= count_true g qs)%nat.
Proof.
  intros f g qs H. induction qs as [| q qs IH]; simpl.
  - lia.
  - assert (Hq := H q).
    destruct (f q) eqn:Hf; destruct (g q) eqn:Hg; simpl.
    + lia.
    + exfalso. specialize (Hq eq_refl). discriminate Hq.
    + lia.
    + lia.
Qed.
Print Assumptions count_true_le.

(* Retrying with additional candidates never un-scores a question that the
   first answer already got right. *)
Lemma first_implies_retry :
  forall q : nat, first_try_correct q = true -> retry_correct q = true.
Proof.
  intros q H. unfold first_try_correct in H.
  apply opt_eqb_eq in H.
  unfold retry_correct. rewrite <- H.
  cbn [existsb]. rewrite opt_eqb_refl. apply orb_true_l.
Qed.
Print Assumptions first_implies_retry.

(* Basic property: the retry score is an upper bound of the first-try
   score. *)
Theorem retry_never_lowers :
  (count_true first_try_correct questions
   <= count_true retry_correct questions)%nat.
Proof.
  apply count_true_le. exact first_implies_retry.
Qed.
Print Assumptions retry_never_lowers.

Definition first_try_score : nat := count_true first_try_correct questions.
Definition retry_score : nat := count_true retry_correct questions.

(* Witness computations: 1 of 4 first answers is correct; the retry
   mechanism scores 3 of 4. *)
Lemma first_try_score_one : first_try_score = 1%nat.
Proof. vm_compute. reflexivity. Qed.
Print Assumptions first_try_score_one.

Lemma retry_score_three : retry_score = 3%nat.
Proof. vm_compute. reflexivity. Qed.
Print Assumptions retry_score_three.

(* Negative statement: the content-independent retry sequence changes the
   reported score (1 -> 3 out of 4), so the retry protocol does not measure
   the model's first answers. *)
Theorem retry_inflates_score : ~ (first_try_score = retry_score).
Proof.
  intro H. vm_compute in H. discriminate H.
Qed.
Print Assumptions retry_inflates_score.

(* Corrected statement: with zero retries the per-question flags coincide
   with the first-try flags, so only first answers are scored. *)
Theorem zero_retries_first_try_only :
  forall q : nat, retry_correct_k 0%nat q = first_try_correct q.
Proof.
  intros q. unfold retry_correct_k, first_try_correct.
  cbn [firstn existsb]. rewrite orb_false_r. apply opt_eqb_sym.
Qed.
Print Assumptions zero_retries_first_try_only.

Lemma count_true_ext :
  forall (f g : nat -> bool) (qs : list nat),
    (forall q, f q = g q) -> count_true f qs = count_true g qs.
Proof.
  intros f g qs H. induction qs as [| q qs IH]; simpl.
  - reflexivity.
  - rewrite (H q), IH. reflexivity.
Qed.
Print Assumptions count_true_ext.

Corollary zero_retries_score_unchanged :
  count_true (fun q => retry_correct_k 0%nat q) questions = first_try_score.
Proof.
  unfold first_try_score. apply count_true_ext.
  intros q. apply zero_retries_first_try_only.
Qed.
Print Assumptions zero_retries_score_unchanged.
