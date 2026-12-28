(* ORPO compute_logps (orpo@208d2d64): the response mask is
   attention_mask[:-1] - prompt_mask[1:]. Only the prompt mask is shifted to
   prediction targets, so the PAD after EOS is scored. Shifting both masks
   removes it and restores the preference order. *)

From Coq Require Import QArith Lqa List Lia Bool.
Import ListNotations.
Local Open Scope Q_scope.

(* Elementwise subtraction of 0/1 masks. *)
Fixpoint mask_sub (a b : list nat) : list nat :=
  match a, b with
  | x :: a', y :: b' => (x - y)%nat :: mask_sub a' b'
  | _, _ => []
  end.

(* total[:-1] - prompt[1:] *)
Definition buggy_mask (total prompt : list nat) : list nat :=
  mask_sub (removelast total) (tl prompt).

(* total[1:] - prompt[1:] *)
Definition fixed_mask (total prompt : list nat) : list nat :=
  mask_sub (tl total) (tl prompt).

(* Row layout: prompt, response, EOS, PAD. *)
Definition total_mask : list nat := [1%nat; 1%nat; 1%nat; 0%nat].
Definition prompt_mask : list nat := [1%nat; 0%nat; 0%nat; 0%nat].

(* Product of target probabilities at positions with a nonzero mask. *)
Fixpoint masked_prod (mask : list nat) (ps : list Q) : Q :=
  match mask, ps with
  | O :: m, _ :: ps' => masked_prod m ps'
  | S _ :: m, p :: ps' => p * masked_prod m ps'
  | _, _ => 1
  end.

(* Target probabilities (response, EOS, PAD) for responses A and B. *)
Definition probs_a : list Q := [55#100; 9#10; 1#1000].
Definition probs_b : list Q := [35#100; 9#10; 9#10].

(* The buggy mask scores three targets; the fixed mask drops the PAD. *)
Lemma mask_witness :
  buggy_mask total_mask prompt_mask = [1%nat; 1%nat; 1%nat] /\
  fixed_mask total_mask prompt_mask = [1%nat; 1%nat; 0%nat].
Proof. split; reflexivity. Qed.
Print Assumptions mask_witness.

(* Without the PAD: A = 495/1000 and B = 315/1000. *)
Lemma fixed_products :
  masked_prod (fixed_mask total_mask prompt_mask) probs_a == 495#1000 /\
  masked_prod (fixed_mask total_mask prompt_mask) probs_b == 315#1000.
Proof. split; vm_compute; reflexivity. Qed.
Print Assumptions fixed_products.

(* With the PAD: A = 495/1000000 and B = 2835/10000. *)
Lemma buggy_products :
  masked_prod (buggy_mask total_mask prompt_mask) probs_a == 495#1000000 /\
  masked_prod (buggy_mask total_mask prompt_mask) probs_b == 2835#10000.
Proof. split; vm_compute; reflexivity. Qed.
Print Assumptions buggy_products.

(* Negative statement: the buggy mask does not keep the preference order
   given by the response and EOS targets. *)
Theorem pad_reverses_preference :
  ~ (forall pa pb : list Q,
       masked_prod (fixed_mask total_mask prompt_mask) pb
         < masked_prod (fixed_mask total_mask prompt_mask) pa ->
       masked_prod (buggy_mask total_mask prompt_mask) pb
         < masked_prod (buggy_mask total_mask prompt_mask) pa).
Proof.
  intro H. specialize (H probs_a probs_b).
  assert (Hreal : masked_prod (fixed_mask total_mask prompt_mask) probs_b
                  < masked_prod (fixed_mask total_mask prompt_mask) probs_a)
    by (vm_compute; reflexivity).
  specialize (H Hreal). vm_compute in H. discriminate H.
Qed.
Print Assumptions pad_reverses_preference.

(* A zero total mask gives a zero difference at the same position. *)
Lemma mask_sub_zero :
  forall (a b : list nat) (j : nat), nth j a 0%nat = 0%nat ->
    nth j (mask_sub a b) 0%nat = 0%nat.
Proof.
  induction a as [| x a IH]; intros b j H.
  - destruct j; reflexivity.
  - destruct b as [| y b]; [destruct j; reflexivity |].
    destruct j as [| j]; simpl in *.
    + rewrite H. reflexivity.
    + apply IH. exact H.
Qed.
Print Assumptions mask_sub_zero.

(* Corrected statement: the fixed mask excludes every PAD target. *)
Theorem fixed_mask_excludes_pad :
  forall (total prompt : list nat) (j : nat),
    nth (S j) total 0%nat = 0%nat -> nth j (fixed_mask total prompt) 0%nat = 0%nat.
Proof.
  intros total prompt j H. unfold fixed_mask. apply mask_sub_zero.
  destruct total as [| x total]; [destruct j; reflexivity | exact H].
Qed.
Print Assumptions fixed_mask_excludes_pad.

(* The masked product ignores probabilities at positions with mask 0. *)
Lemma masked_prod_ignores_unmasked :
  forall (mask : list nat) (ps qs : list Q),
    length ps = length qs ->
    (forall j, nth j mask 0%nat <> 0%nat -> nth j ps 0 = nth j qs 0) ->
    masked_prod mask ps = masked_prod mask qs.
Proof.
  induction mask as [| m mask IH]; intros ps qs Hlen H; [reflexivity |].
  destruct ps as [| p ps]; destruct qs as [| q qs]; try discriminate Hlen;
    [destruct m; reflexivity |].
  injection Hlen as Hlen.
  assert (Htl : masked_prod mask ps = masked_prod mask qs).
  { apply IH; [exact Hlen |]. intros j Hj. exact (H (S j) Hj). }
  destruct m as [| m]; simpl.
  - exact Htl.
  - assert (Hhd : p = q) by (apply (H 0%nat); discriminate).
    rewrite Hhd, Htl. reflexivity.
Qed.
Print Assumptions masked_prod_ignores_unmasked.

(* Corrected statement: changing PAD probabilities never changes the score
   under the fixed mask. *)
Theorem fixed_score_ignores_pad :
  forall (total prompt : list nat) (ps qs : list Q),
    length ps = length qs ->
    (forall j, nth (S j) total 0%nat <> 0%nat -> nth j ps 0 = nth j qs 0) ->
    masked_prod (fixed_mask total prompt) ps
      = masked_prod (fixed_mask total prompt) qs.
Proof.
  intros total prompt ps qs Hlen H.
  apply masked_prod_ignores_unmasked; [exact Hlen |].
  intros j Hj. apply H. intro H0. apply Hj.
  apply fixed_mask_excludes_pad. exact H0.
Qed.
Print Assumptions fixed_score_ignores_pad.
