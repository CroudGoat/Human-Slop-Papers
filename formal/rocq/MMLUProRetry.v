(* MMLU-Pro evaluation with a retry option gated on the gold label
   (MMLU-Pro@f418b116). A content-blind mock API answers A, B, C on calls 1,
   2, 3 for every question. With golds A, B, C, D, zero retries save AAAA
   (1 of 4 correct) and two retries save ABCC (3 of 4 correct). *)

From Coq Require Import List Lia Bool Arith.
Import ListNotations.

Inductive option_letter : Type := A | B | C | D.

Definition opt_eqb (x y : option_letter) : bool :=
  match x, y with
  | A, A => true | B, B => true | C, C => true | D, D => true
  | _, _ => false
  end.

Lemma opt_eqb_refl : forall x : option_letter, opt_eqb x x = true.
Proof. intros x. destruct x; reflexivity. Qed.
Print Assumptions opt_eqb_refl.

(* The mock answer depends on the call index only, never on the question. *)
Definition mock_api (call : nat) : option_letter :=
  match call with 0 => A | 1 => B | _ => C end.

(* Saved answer: stop at the gold label, otherwise use a remaining retry. *)
Fixpoint run (api : nat -> option_letter) (gold : option_letter)
    (call retries : nat) : option_letter :=
  match retries with
  | 0 => api call
  | S r => if opt_eqb (api call) gold then api call else run api gold (S call) r
  end.

Definition saved (api : nat -> option_letter) (retries : nat)
    (golds : list option_letter) : list option_letter :=
  map (fun g => run api g 0 retries) golds.

Definition score (api : nat -> option_letter) (retries : nat)
    (golds : list option_letter) : nat :=
  length (filter (fun g => opt_eqb (run api g 0 retries) g) golds).

Definition golds : list option_letter := [A; B; C; D].

(* Recorded trace at retries = 0. *)
Lemma saved_without_retries : saved mock_api 0 golds = [A; A; A; A].
Proof. reflexivity. Qed.
Print Assumptions saved_without_retries.

(* Recorded trace at retries = 2. *)
Lemma saved_with_two_retries : saved mock_api 2 golds = [A; B; C; C].
Proof. reflexivity. Qed.
Print Assumptions saved_with_two_retries.

Lemma score_without_retries : score mock_api 0 golds = 1.
Proof. reflexivity. Qed.
Print Assumptions score_without_retries.

Lemma score_with_two_retries : score mock_api 2 golds = 3.
Proof. reflexivity. Qed.
Print Assumptions score_with_two_retries.

(* Negative statement: gold-gated retries change the score of an API that
   never reads the question. *)
Theorem retry_inflates_blind_api :
  ~ (forall gs : list option_letter, score mock_api 2 gs = score mock_api 0 gs).
Proof.
  intro H. specialize (H golds).
  rewrite score_with_two_retries, score_without_retries in H. discriminate H.
Qed.
Print Assumptions retry_inflates_blind_api.

(* A correct first answer is kept for any retry budget. *)
Lemma first_correct_kept :
  forall (api : nat -> option_letter) (gold : option_letter) (call retries : nat),
    opt_eqb (api call) gold = true -> run api gold call retries = api call.
Proof.
  intros api gold call retries H. destruct retries as [| r]; simpl.
  - reflexivity.
  - rewrite H. reflexivity.
Qed.
Print Assumptions first_correct_kept.

(* Retries never lower the score, for any API and any gold labels. *)
Theorem retry_never_lowers :
  forall (api : nat -> option_letter) (retries : nat) (gs : list option_letter),
    score api 0 gs <= score api retries gs.
Proof.
  intros api retries gs. unfold score.
  induction gs as [| g gs IH]; [apply Nat.le_refl |].
  cbn [filter]. change (run api g 0 0) with (api 0).
  destruct (opt_eqb (api 0) g) eqn:H.
  - rewrite (first_correct_kept api g 0 retries H), H. cbn [length]. lia.
  - destruct (opt_eqb (run api g 0 retries) g); cbn [length]; lia.
Qed.
Print Assumptions retry_never_lowers.

(* Corrected statement: with zero retries the saved answers are the first
   answer for every question, independent of the gold labels. *)
Theorem zero_retries_ignore_gold :
  forall (api : nat -> option_letter) (gs : list option_letter),
    saved api 0 gs = repeat (api 0) (length gs).
Proof.
  intros api gs. unfold saved. induction gs as [| g gs IH]; [reflexivity |].
  cbn [map length repeat]. rewrite IH. reflexivity.
Qed.
Print Assumptions zero_retries_ignore_gold.
