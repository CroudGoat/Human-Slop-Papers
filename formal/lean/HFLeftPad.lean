import Std

/- # HuggingFace Transformers Left-Padding Bans EOS (transformers@aeedfcfe)
Verdict: IMPLEMENTATION MISMATCH (`encoder_no_repeat_ngram_size=1` bans left PAD when PAD==EOS). -/

namespace HFLeftPad

def bannedBuggy (inputIds : List Nat) (tok : Nat) : Bool := inputIds.contains tok

def bannedFixed (inputIds : List Nat) (padId tok : Nat) : Bool :=
  (inputIds.filter (· != padId)).contains tok

def LeftPadNeverBansEOS : Prop :=
  ∀ (eosId : Nat) (prompt : List Nat),
    !prompt.contains eosId → !bannedBuggy (eosId :: prompt) eosId

theorem left_pad_bans_eos_when_equal : ¬ LeftPadNeverBansEOS := by
  intro h
  have h1 := h 0 [5, 6] (by decide)
  simp [bannedBuggy] at h1

theorem filtering_pad_preserves_eos (eosId : Nat) (prompt : List Nat)
    (habs : ¬ prompt.contains eosId = true) :
    bannedFixed (eosId :: prompt) eosId eosId = false := by
  have aux : ∀ (l : List Nat), ¬ l.contains eosId = true →
      (l.filter (· != eosId)).contains eosId = false := by
    intro l
    induction l with
    | nil => intro _; rfl
    | cons x rest ih =>
      intro h
      simp only [List.contains_cons] at h
      have hx : x ≠ eosId := fun heq => h (by simp [heq])
      have hrest : ¬ rest.contains eosId = true := by
        intro hr
        apply h
        simp only [Bool.or_eq_true, hr, or_true]
      have hbx : (x != eosId) = true := by simp [hx]
      simp only [List.filter_cons, hbx, ↓reduceIte, List.contains_cons]
      have hbeq : (eosId == x) = false := by simp [Ne.symm hx]
      simp only [hbeq, Bool.false_or]
      exact ih hrest
  simp only [bannedFixed, List.filter_cons]
  have hne : (eosId != eosId) = false := by simp
  simp only [hne, Bool.false_eq_true, ↓reduceIte]
  exact aux prompt habs

#print axioms left_pad_bans_eos_when_equal
#print axioms filtering_pad_preserves_eos

end HFLeftPad
