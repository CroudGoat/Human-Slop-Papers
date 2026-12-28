import Std

/- # PEFT OFT/PSoft Cayley-Neumann Expansion Off-By-One
Verdict: IMPLEMENTATION MISMATCH (`range(3, t-1)` computes t-1 terms instead of t terms). -/

namespace PEFTCayleyOffByOne

/-- Number of total terms summed: 3 base terms (I + Q + Q^2) plus loop `range(3, stop)`. -/
def buggyTermCount (t : Nat) : Nat := 3 + ((t - 1) - 3)
def fixedTermCount (t : Nat) : Nat := 3 + (t - 3)

def BuggyMatchesRequested : Prop :=
  ∀ t : Nat, 3 ≤ t → buggyTermCount t = t

theorem off_by_one_at_t5 : ¬ BuggyMatchesRequested := by
  intro h
  have h5 := h 5 (by omega)
  simp [buggyTermCount] at h5

theorem fixed_matches_requested (t : Nat) (ht : 3 ≤ t) :
    fixedTermCount t = t := by
  simp only [fixedTermCount]; omega

#print axioms off_by_one_at_t5
#print axioms fixed_matches_requested

end PEFTCayleyOffByOne
