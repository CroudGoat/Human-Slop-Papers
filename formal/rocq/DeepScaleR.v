(* DeepScaleR: averaging per-group advantage values. The same two groups
   (sum -4 over 4 effective tokens; sum 2 over 1 effective token) aggregate
   to a negative token-weighted (combined) mean but a positive unweighted
   mean of group means, flipping the sign of the aggregate. *)

From Coq Require Import QArith Lqa List Lia Bool.
Import ListNotations.
Local Open Scope Q_scope.

(* A group is (sum of per-token values, number of effective tokens). *)
Definition group : Type := (Q * Q)%type.

Definition qn (n : nat) : Q := Qmake (Z.of_nat n) 1%positive.

Fixpoint group_total (gs : list group) : Q :=
  match gs with [] => 0 | g :: rest => fst g + group_total rest end.
Fixpoint group_count (gs : list group) : Q :=
  match gs with [] => 0 | g :: rest => snd g + group_count rest end.

(* Combined average: total sum weighted by total effective tokens. *)
Definition combined_avg (gs : list group) : Q :=
  group_total gs / group_count gs.

(* Split average: unweighted mean of the per-group means. *)
Definition group_mean (g : group) : Q := fst g / snd g.
Fixpoint split_sum (gs : list group) : Q :=
  match gs with [] => 0 | g :: rest => group_mean g + split_sum rest end.
Definition split_avg (gs : list group) : Q := split_sum gs / qn (length gs).

(* The two witness groups. *)
Definition witness_groups : list group :=
  [((-4)#1, 4#1); (2#1, 1#1)].

(* Division normalization helpers (sum folds introduce trailing zeros). *)
Lemma div_add_zero : forall a b : Q, (a + 0) / (b + 0) == a / b.
Proof.
  intros a b.
  assert (H1 : a + 0 == a) by ring.
  assert (H2 : b + 0 == b) by ring.
  unfold Qdiv. rewrite H1, H2. reflexivity.
Qed.
Print Assumptions div_add_zero.

Lemma plus_div_zero : forall a b : Q, a / b + 0 == a / b.
Proof. intros a b. unfold Qdiv. ring. Qed.
Print Assumptions plus_div_zero.

Lemma div_one : forall a : Q, a / 1 == a.
Proof. intros a. unfold Qdiv. cbn. ring. Qed.
Print Assumptions div_one.

(* Basic property: on a single group both aggregations agree. *)
Theorem single_group_agrees :
  forall g : group, combined_avg [g] == split_avg [g].
Proof.
  intros g. unfold combined_avg, split_avg.
  cbn [group_total group_count split_sum length qn].
  unfold group_mean.
  rewrite div_add_zero.
  rewrite plus_div_zero.
  rewrite div_one.
  reflexivity.
Qed.
Print Assumptions single_group_agrees.

(* Witness computations: the combined mean is -2/5, the split mean 1/2. *)
Lemma combined_witness : combined_avg witness_groups == (-2)#5.
Proof. vm_compute. reflexivity. Qed.
Print Assumptions combined_witness.

Lemma split_witness : split_avg witness_groups == 1#2.
Proof. vm_compute. reflexivity. Qed.
Print Assumptions split_witness.

(* The two aggregates even have opposite signs. *)
Lemma combined_negative : (combined_avg witness_groups < 0).
Proof. vm_compute. exact eq_refl. Qed.
Print Assumptions combined_negative.

Lemma split_positive : (0 < split_avg witness_groups).
Proof. vm_compute. exact eq_refl. Qed.
Print Assumptions split_positive.

(* Negative statement: the two aggregations disagree on the witness, so
   neither can be substituted for the other in a sign-sensitive pipeline. *)
Theorem aggregation_disagrees :
  ~ (combined_avg witness_groups == split_avg witness_groups).
Proof.
  intro H. vm_compute in H. discriminate H.
Qed.
Print Assumptions aggregation_disagrees.

(* Corrected statement: the token-weighted average is invariant under any
   regrouping that preserves sums and effective-token counts. *)
Lemma total_split_eq :
  forall (gs : list group) (s1 s2 c1 c2 : Q),
    group_total (gs ++ [(s1 + s2, c1 + c2)])
    == group_total (gs ++ [(s1, c1); (s2, c2)]).
Proof.
  induction gs as [| g gs IH]; intros s1 s2 c1 c2; simpl.
  - ring.
  - rewrite IH. ring.
Qed.
Print Assumptions total_split_eq.

Lemma count_split_eq :
  forall (gs : list group) (s1 s2 c1 c2 : Q),
    group_count (gs ++ [(s1 + s2, c1 + c2)])
    == group_count (gs ++ [(s1, c1); (s2, c2)]).
Proof.
  induction gs as [| g gs IH]; intros s1 s2 c1 c2; simpl.
  - ring.
  - rewrite IH. ring.
Qed.
Print Assumptions count_split_eq.

Theorem token_weighted_split_invariant :
  forall (gs : list group) (s1 s2 c1 c2 : Q),
    combined_avg (gs ++ [(s1 + s2, c1 + c2)])
    == combined_avg (gs ++ [(s1, c1); (s2, c2)]).
Proof.
  intros gs s1 s2 c1 c2. unfold combined_avg.
  rewrite (total_split_eq gs s1 s2 c1 c2).
  rewrite (count_split_eq gs s1 s2 c1 c2).
  reflexivity.
Qed.
Print Assumptions token_weighted_split_invariant.
