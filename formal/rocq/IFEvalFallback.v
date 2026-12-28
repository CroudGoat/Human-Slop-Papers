(* IFEval strict-instruction checking. The language detector returns an
   option; the implementation maps a detection failure (None) to "passes",
   so any text that defeats detection clears the English-only check. The
   corrected check maps None to "fails". *)

From Coq Require Import QArith Lqa List Lia Bool.
Import ListNotations.
Local Open Scope Q_scope.

(* Symbols making up a text: ASCII letters, kanji, digits. *)
Inductive symbol : Type := Ascii | Kanji | Digit.
Definition text := list symbol.

Inductive lang : Type := English | Japanese.

(* Language detection: only leading-letter and leading-kanji texts are
   classified; empty and digit-leading texts return None (failure). *)
Definition detect (s : text) : option lang :=
  match s with
  | [] => None
  | Ascii :: _ => Some English
  | Kanji :: _ => Some Japanese
  | Digit :: _ => None
  end.

(* The implementation's check: the None fallback passes the text. *)
Definition english_ok (s : text) : bool :=
  match detect s with
  | Some English => true
  | Some Japanese => false
  | None => true
  end.

(* Basic property: texts detected as English pass the check. *)
Theorem detected_english_passes :
  forall s : text, detect s = Some English -> english_ok s = true.
Proof.
  intros s H. unfold english_ok. rewrite H. reflexivity.
Qed.
Print Assumptions detected_english_passes.

(* Basic property: texts that defeat detection pass the None fallback. *)
Lemma undetected_pass_fallback :
  forall s : text, detect s = None -> english_ok s = true.
Proof.
  intros s H. unfold english_ok. rewrite H. reflexivity.
Qed.
Print Assumptions undetected_pass_fallback.

(* Witness: a digit-only string defeats detection yet passes. *)
Lemma digit_text_undetected : detect [Digit] = None.
Proof. reflexivity. Qed.
Print Assumptions digit_text_undetected.

Lemma digit_text_passes : english_ok [Digit] = true.
Proof. reflexivity. Qed.
Print Assumptions digit_text_passes.

(* Negative statement: passing the check does NOT imply the text was
   detected as English; the fallback makes the check unsound (witness: a
   digit-only string). *)
Theorem check_not_sound :
  ~ (forall s : text, english_ok s = true -> detect s = Some English).
Proof.
  intro H.
  assert (Hd : english_ok [Digit] = true) by reflexivity.
  specialize (H [Digit] Hd).
  vm_compute in H. discriminate H.
Qed.
Print Assumptions check_not_sound.

(* Corrected check: a detection failure fails the instruction check. *)
Definition english_ok_strict (s : text) : bool :=
  match detect s with
  | Some English => true
  | _ => false
  end.

(* Corrected statement: the strict check is sound - passing implies the
   text was detected as English. *)
Theorem strict_check_sound :
  forall s : text, english_ok_strict s = true -> detect s = Some English.
Proof.
  intros s H. unfold english_ok_strict in H.
  destruct (detect s) as [l|]; [|discriminate H].
  destruct l; [reflexivity | discriminate H].
Qed.
Print Assumptions strict_check_sound.

(* Undetected texts no longer pass under the corrected check. *)
Lemma undetected_rejected :
  forall s : text, detect s = None -> english_ok_strict s = false.
Proof.
  intros s H. unfold english_ok_strict. rewrite H. reflexivity.
Qed.
Print Assumptions undetected_rejected.
