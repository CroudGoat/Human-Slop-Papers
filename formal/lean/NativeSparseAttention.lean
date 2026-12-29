import Std

/- # Native Sparse Attention (arXiv:2502.11089v1), Eq.(7)-(9) compression aggregation
Verdict: COUNTEREXAMPLE PROVEN (Eq.(7)'s printed range `1 <= i` leaves the first `d` tokens
in no compression window; Eq.(9)'s index `(l'/d)j + m + n` leaves the `p^cmp` range
(`floor((t-l)/d)` entries) and repeats windows with multiplicities `1,2,3,4,3,2,1` — the
importance of block 0 at `t=32, l=l'=8, d=2` is `16/12 = 4/3 > 1` against the correct
overlap aggregation `4/12 = 1/3`, and `3` instead of `0` for a provably disjoint window;
the v2 `-m-n` variant indexes negatively for `j = 0` and still counts a disjoint window
three times while never counting the overlapping windows `5, 6, 7`.) -/

namespace NativeSparseAttention

/-! ## Eq.(7): the printed bound `1 <= i` drops the first `d` tokens -/

/-- Token `p` lies in Eq.(7)'s compression window `i = [i*d+1, i*d+l]`. -/
def inWin (d l i p : Nat) : Prop := i * d + 1 ≤ p ∧ p ≤ i * d + l

/-- With the printed lower bound `1 <= i`, every token `p <= d` (in particular the first
token) lies in no compression window, so the claim that `d < l` mitigates information
loss is false as stated. (v2 silently changed the bound to `0 <= i`.) -/
theorem eq7_drops_first_d (d l i p : Nat) (_hd : 0 < d) (hi : 1 ≤ i) (hp : p ≤ d) :
    ¬ inWin d l i p := by
  unfold inWin
  have hmul : d ≤ i * d := by
    rcases i with _ | i'
    · omega
    · have hsd : (i' + 1) * d = i' * d + d := Nat.succ_mul i' d
      omega
  omega

/-- Concrete instance (`t=16, l=8, d=2`, windows `i = 1..floor((t-l)/d) = 4`):
token 1 lies in none of the four windows `(3,10), (5,12), (7,14), (9,16)`. -/
theorem eq7_t16_witness : ∀ i : Nat, 1 ≤ i → i ≤ 4 → ¬ inWin 2 8 i 1 :=
  fun i hi _ => eq7_drops_first_d 2 8 i 1 (by omega) hi (by omega)

/-! ## Eq.(9) v1: the index leaves the `p^cmp` range -/

/-- Eq.(9) v1 index for selection block `j` at sub-block offsets `m < l'/d`, `n < l/d`:
`k = (l'/d)j + m + n`, with `p^cmp` of length `floor((t-l)/d)`. -/
def idx9 (lpd j m n : Nat) : Nat := lpd * j + m + n

/-- At `t = 2*l, l' = l` the compressed attention has length `L = l/d`; the v1 index at
`(m, n) = (L-1, L-1)` is `L*j + 2L - 2 >= L`, outside the 0-based range `0..L-1`
for every block `j` once `L >= 2`. -/
theorem idx9_out_of_bounds (L j : Nat) (h2 : 2 ≤ L) : L ≤ idx9 L j (L - 1) (L - 1) := by
  unfold idx9; omega

/-- Same under the 1-based reading (valid indices `1..L`): the index plus one is
`L*j + 2L - 1 > L`. -/
theorem idx9_out_of_bounds_1based (L j : Nat) (h2 : 2 ≤ L) :
    L < idx9 L j (L - 1) (L - 1) + 1 := by
  unfold idx9; omega

/-! ## Eq.(9) v1 double counting: importance 4/3 > 1 -/

/-- Sum of `f` over the Eq.(9) grid `m, n < l/d = 4` (l' = l = 8, d = 2): 16 terms. -/
def sum44 (f : Nat → Nat → Rat) : Rat :=
  (f 0 0 + f 0 1 + f 0 2 + f 0 3)
    + (f 1 0 + f 1 1 + f 1 2 + f 1 3)
    + (f 2 0 + f 2 1 + f 2 2 + f 2 3)
    + (f 3 0 + f 3 1 + f 3 2 + f 3 3)

/-- Sum of `f` over the 12 compressed windows (`t = 32, l = 8, d = 2`). -/
def sum12 (f : Nat → Rat) : Rat :=
  (f 0 + f 1 + f 2 + f 3) + (f 4 + f 5 + f 6 + f 7) + (f 8 + f 9 + f 10 + f 11)

/-- Eq.(9) importance of block 0 with uniform `p^cmp = 1/12`: all 16 grid terms
contribute, total `16/12 = 4/3`, exceeding the total probability mass 1. -/
def eq9Uniform : Rat := sum44 (fun _ _ => (1 : Rat) / 12)

theorem eq9_uniform_value : eq9Uniform = 4 / 3 := by unfold eq9Uniform sum44; grind

theorem gt_total_mass : (4 : Rat) / 3 > 1 := by grind

/-- The correct spatial-overlap aggregation: window `c = [2c+1, 2c+8]` (d = 2, l = 8)
overlaps block 0 = tokens `[1, 8]` iff `2c+1 <= 8`, and each overlapping window is
counted once: `4/12 = 1/3`. -/
def trueUniform : Rat := sum12 (fun c => if 2 * c + 1 ≤ 8 then (1 : Rat) else 0) / 12

theorem true_uniform_value : trueUniform = 1 / 3 := by unfold trueUniform sum12; grind

/-- Contrast: Eq.(9) gives `4/3` where the overlap aggregation gives `1/3`. -/
theorem eq9_wrong : eq9Uniform ≠ trueUniform := by
  rw [eq9_uniform_value, true_uniform_value]; grind

/-- Window `c = 4` covers tokens `[9, 16]`, disjoint from block 0 = tokens `[1, 8]`. -/
theorem window4_disjoint : ∀ p : Nat, p ≤ 8 → ¬ inWin 2 8 4 p := by
  intro p hp; unfold inWin; omega

/-- With `p^cmp = e_4` (all mass on the window disjoint from block 0) Eq.(9) still
returns `3`, not the correct `0`. -/
def eq9E4 : Rat := sum44 (fun m n => if m + n = 4 then (1 : Rat) else 0)

theorem eq9_e4_value : eq9E4 = 3 := by unfold eq9E4 sum44; grind

theorem eq9_e4_wrong : eq9E4 ≠ 0 := by rw [eq9_e4_value]; grind

/-! ## The v2 `-m-n` variant is still wrong -/

/-- v2 Eq.(9) index for block `j`: `(l'/d)j - m - n`, read as an integer. -/
def idx9v2 (lpd j m n : Nat) : Int := (lpd * j : Int) - m - n

/-- For `j = 0` every v2 index is `<= 0`, so at most the single 0-based entry `0` exists
(the printed formula references seven entries), and `(m, n) = (3, 3)` gives `-6`. -/
theorem v2_j0_nonpositive (m n : Nat) : idx9v2 4 0 m n ≤ 0 := by unfold idx9v2; omega

theorem v2_j0_negative : idx9v2 4 0 3 3 = -6 ∧ idx9v2 4 0 3 3 < 0 := by
  unfold idx9v2; omega

/-- For `j = 1` the v2 index equals `0` three times — counting the disjoint window 0
(tokens `[1, 8]`; block 1 = tokens `[9, 16]`) with multiplicity 3 — and never exceeds 4,
so the overlapping windows 5, 6, 7 are never counted. -/
def v2Count0 : Rat := sum44 (fun m n => if idx9v2 4 1 m n = 0 then (1 : Rat) else 0)

theorem v2_count0_value : v2Count0 = 3 := by unfold v2Count0 sum44 idx9v2; grind

theorem v2_j1_max (m n : Nat) : idx9v2 4 1 m n ≤ 4 := by unfold idx9v2; omega

theorem window0_disjoint_block1 : ∀ p : Nat, 9 ≤ p → p ≤ 16 → ¬ inWin 2 8 0 p := by
  intro p hp1 hp2; unfold inWin; omega

#print axioms eq7_drops_first_d
#print axioms eq7_t16_witness
#print axioms idx9_out_of_bounds
#print axioms idx9_out_of_bounds_1based
#print axioms eq9_uniform_value
#print axioms gt_total_mass
#print axioms true_uniform_value
#print axioms eq9_wrong
#print axioms window4_disjoint
#print axioms eq9_e4_value
#print axioms eq9_e4_wrong
#print axioms v2_j0_nonpositive
#print axioms v2_j0_negative
#print axioms v2_count0_value
#print axioms v2_j1_max
#print axioms window0_disjoint_block1

end NativeSparseAttention
