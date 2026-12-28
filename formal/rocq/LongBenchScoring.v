(* LongBench code_sim_score (LongBench@2e00731f): the first prediction line
   without '#', '//' or a backtick is scored against the unfiltered gold.
   A gold line such as "x = 1  # comment" is dropped from the prediction, so
   the exact gold answer mismatches itself. *)

From Coq Require Import List Lia Bool Arith.
Import ListNotations.

(* Characters that matter to the filter, plus any other character. *)
Inductive char : Type := Hash | Slash | Backtick | Other (n : nat).

Definition char_eq_dec : forall x y : char, {x = y} + {x <> y}.
Proof. decide equality. apply Nat.eq_dec. Defined.

Definition line : Type := list char.
Definition line_eq_dec : forall x y : line, {x = y} + {x <> y} :=
  list_eq_dec char_eq_dec.
Definition lines_eq_dec : forall x y : list line, {x = y} + {x <> y} :=
  list_eq_dec line_eq_dec.

(* Substring test: a marker counts at any position in the line. *)
Fixpoint has_marker (l : line) : bool :=
  match l with
  | [] => false
  | Hash :: _ => true
  | Backtick :: _ => true
  | Slash :: ((Slash :: _) as _r) => true
  | _ :: r => has_marker r
  end.

Definition code_lines (ls : list line) : list line :=
  filter (fun l => negb (has_marker l)) ls.

(* The scorer keeps the first unmarked line, or the empty line if none. *)
Definition buggy_prediction (pred : list line) : line := hd [] (code_lines pred).

(* Exact-match reading of the scorer: the gold is not filtered. *)
Definition buggy_match (pred gold : list line) : bool :=
  if lines_eq_dec [buggy_prediction pred] gold then true else false.

(* Corrected scorer: filter both sides, and compare raw lines when the gold
   has no code line. *)
Definition fixed_match (pred gold : list line) : bool :=
  match code_lines gold with
  | [] => if lines_eq_dec pred gold then true else false
  | g => if lines_eq_dec (code_lines pred) g then true else false
  end.

(* A marker is found after any prefix, so trailing comments count. *)
Lemma marker_after_prefix :
  forall pre l : line, has_marker l = true -> has_marker (pre ++ l) = true.
Proof.
  induction pre as [| c pre IH]; intros l H.
  - exact H.
  - specialize (IH l H). simpl.
    destruct c; try reflexivity; try exact IH.
    destruct (pre ++ l) as [| [] r]; try reflexivity; exact IH.
Qed.
Print Assumptions marker_after_prefix.

(* A code token followed by a trailing comment. *)
Definition code_with_comment : line := [Other 1; Hash; Other 2].

Lemma commented_line_dropped : code_lines [code_with_comment] = [].
Proof. reflexivity. Qed.
Print Assumptions commented_line_dropped.

(* Negative statement: a nonempty gold line does not always match itself. *)
Theorem gold_code_can_score_zero :
  ~ (forall gold : line, gold <> [] -> buggy_match [gold] [gold] = true).
Proof.
  intro H.
  assert (Hne : code_with_comment <> []) by discriminate.
  specialize (H code_with_comment Hne). vm_compute in H. discriminate H.
Qed.
Print Assumptions gold_code_can_score_zero.

(* Every marked line fails against itself, whatever its other content. *)
Theorem marked_gold_never_matches_itself :
  forall gold : line, has_marker gold = true -> buggy_match [gold] [gold] = false.
Proof.
  intros gold H. unfold buggy_match, buggy_prediction, code_lines.
  cbn [filter]. rewrite H. cbn [negb hd].
  match goal with
  | |- context [lines_eq_dec ?p ?g] => destruct (lines_eq_dec p g) as [E | _]
  end; [| reflexivity].
  injection E as E. rewrite <- E in H. discriminate H.
Qed.
Print Assumptions marked_gold_never_matches_itself.

(* Control: an unmarked gold line matches itself. *)
Theorem unmarked_gold_matches_itself :
  forall gold : line, has_marker gold = false -> buggy_match [gold] [gold] = true.
Proof.
  intros gold H. unfold buggy_match, buggy_prediction, code_lines.
  cbn [filter]. rewrite H. cbn [negb hd].
  match goal with
  | |- context [lines_eq_dec ?p ?g] => destruct (lines_eq_dec p g) as [_ | N]
  end; [reflexivity |].
  exfalso. apply N. reflexivity.
Qed.
Print Assumptions unmarked_gold_matches_itself.

(* Corrected statement: every gold answer matches itself. *)
Theorem symmetric_filter_matches_gold :
  forall gold : list line, fixed_match gold gold = true.
Proof.
  intros gold. unfold fixed_match.
  destruct (code_lines gold) as [| g gs].
  - destruct (lines_eq_dec gold gold) as [_ | N]; [reflexivity |].
    exfalso. apply N. reflexivity.
  - destruct (lines_eq_dec (g :: gs) (g :: gs)) as [_ | N]; [reflexivity |].
    exfalso. apply N. reflexivity.
Qed.
Print Assumptions symmetric_filter_matches_gold.

(* Corrected statement: a gold answer with no code line is matched only by
   itself, so distinct comment-only answers are not scored as equal. *)
Theorem comment_only_gold_needs_equality :
  forall pred gold : list line,
    code_lines gold = [] -> (fixed_match pred gold = true <-> pred = gold).
Proof.
  intros pred gold H. unfold fixed_match. rewrite H.
  destruct (lines_eq_dec pred gold) as [E | N]; split; intro A;
    try reflexivity; try exact E; try discriminate A.
  exfalso. exact (N A).
Qed.
Print Assumptions comment_only_gold_needs_equality.
