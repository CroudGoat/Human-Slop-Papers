import Std

/- # Classifier-Free Guidance for LLMs (arXiv:2306.17806v1) Eq.(6)
Verdict: COUNTEREXAMPLE PROVEN (the per-step renormaliser `Z_i` is prefix-dependent,
so sampled CFG is NOT proportional to the sequence tilt `p_c^2/p_u` at gamma = 2). -/

namespace LLMCFG

/-- Per-step CFG ratio at guidance gamma = 2: `r(v) = p_c(v)^2 / p_u(v)`. -/
def tilt (a b : Rat) : Rat := a * a / b

/- Counterexample A. Binary two-step model:
step 1:  conditional (a: 4/5, b: 1/5),  unconditional (1/2, 1/2);
prefix a: conditional (a: 1/10, b: 9/10), unconditional (9/10, 1/10);
prefix b: both conditional and unconditional uniform on {a, b}. -/

/-- Renormaliser of step 1. -/
def z1 : Rat := tilt (4/5) (1/2) + tilt (1/5) (1/2)

/-- Renormaliser of step 2 after prefix 'a'. -/
def zA : Rat := tilt (1/10) (9/10) + tilt (9/10) (1/10)

/-- Renormaliser of step 2 after prefix 'b'. -/
def zB : Rat := tilt (1/2) (1/2) + tilt (1/2) (1/2)

def cfgAA : Rat := (tilt (4/5) (1/2) / z1) * (tilt (1/10) (9/10) / zA)
def cfgAB : Rat := (tilt (4/5) (1/2) / z1) * (tilt (9/10) (1/10) / zA)
def cfgBA : Rat := (tilt (1/5) (1/2) / z1) * (tilt (1/2) (1/2) / zB)
def cfgBB : Rat := (tilt (1/5) (1/2) / z1) * (tilt (1/2) (1/2) / zB)

/-- Sequence-level tilt of Eq.(6): `p_c(w)^2 / p_u(w)`. -/
def tiltAA : Rat := tilt (4/5 * 1/10) (1/2 * 9/10)
def tiltAB : Rat := tilt (4/5 * 9/10) (1/2 * 1/10)
def tiltBA : Rat := tilt (1/5 * 1/2) (1/2 * 1/2)
def tiltBB : Rat := tilt (1/5 * 1/2) (1/2 * 1/2)

theorem renormalisers_differ : zA ≠ zB := by decide +kernel

/-- The prefix-'a' renormaliser equals 73/9; it is the source of the ratio spread. -/
theorem zA_value : zA = 73/9 := by decide +kernel

theorem ratio_AA : cfgAA / tiltAA = 225/2482 := by decide +kernel
theorem ratio_BA : cfgBA / tiltBA = 25/34 := by decide +kernel

/-- If a single constant of proportionality existed, this cross-equality would hold. -/
theorem proportionality_cross (k : Rat) (h1 : cfgAA = k * tiltAA)
    (h2 : cfgBA = k * tiltBA) : cfgAA * tiltBA = cfgBA * tiltAA := by
  rw [h1, h2]; grind

theorem cross_inequality : cfgAA * tiltBA ≠ cfgBA * tiltAA := by decide +kernel

/-- Main counterexample: no constant `k` makes Eq.(6) exact for both sequences. -/
theorem no_proportionality_constant :
    ¬ ∃ k : Rat, cfgAA = k * tiltAA ∧ cfgBA = k * tiltBA := by
  rintro ⟨k, h1, h2⟩
  exact cross_inequality (proportionality_cross k h1 h2)

/-- The spread of the ratio is exactly the prefix-'a' renormaliser 73/9. -/
theorem spread_is_renormaliser :
    cfgBA * tiltAA = zA * (cfgAA * tiltBA) := by decide +kernel

/- Counterexample B. Rank reversal between Eq.(6) tilt and sampled CFG. -/

def z1' : Rat := tilt (1/2) (3/10) + tilt (1/2) (7/10)
def zA' : Rat := tilt (3/10) (3/10) + tilt (7/10) (7/10)
def zB' : Rat := tilt (1/10) (9/10) + tilt (9/10) (1/10)

def cfgAB' : Rat := (tilt (1/2) (3/10) / z1') * (tilt (7/10) (7/10) / zA')
def cfgBB' : Rat := (tilt (1/2) (7/10) / z1') * (tilt (9/10) (1/10) / zB')

def tiltAB' : Rat := tilt (1/2 * 7/10) (3/10 * 7/10)
def tiltBB' : Rat := tilt (1/2 * 9/10) (7/10 * 1/10)

/-- Eq.(6) ranks bb (81/28 normalized 0.7755) strictly above ab (7/12, 0.1564). -/
theorem eq6_ranks_bb_above_ab : tiltAB' < tiltBB' := by decide +kernel

/-- Sampled CFG ranks ab (49/100) strictly above bb (2187/7300). -/
theorem sampling_ranks_ab_above_bb : cfgBB' < cfgAB' := by decide +kernel

/-- Rank reversal: the Eq.(6) ordering and the sampling ordering disagree. -/
theorem rank_reversal : tiltAB' < tiltBB' ∧ cfgBB' < cfgAB' := by decide +kernel

/- Control: at gamma = 1 the per-step ratio is `p_c` itself, so every `Z_i = 1`. -/

/-- At gamma = 1 the per-step ratio is `p_c` itself, so the renormaliser is 1. -/
theorem inv_one_rat : ((1 : Rat))⁻¹ = 1 :=
  Rat.inv_eq_of_mul_eq_one (Rat.mul_one (1 : Rat))

/-- At gamma = 1 the sampled per-step weight equals the plain conditional probability. -/
theorem gamma1_step_exact (ca cb : Rat) (h : ca + cb = 1) :
    ca / (ca + cb) = ca := by
  rw [h, Rat.div_def, inv_one_rat, Rat.mul_one]

/-- At gamma = 1 the sequence tilt `p_c(w)^1 / p_u(w)^0` equals `p_c(w)` as well. -/
theorem gamma1_tilt_exact (pc pu : Rat) : pc / pu ^ (0 : Nat) = pc := by
  rw [Rat.pow_zero, Rat.div_def, inv_one_rat, Rat.mul_one]

#print axioms tilt
#print axioms z1
#print axioms zA
#print axioms zB
#print axioms cfgAA
#print axioms cfgAB
#print axioms cfgBA
#print axioms cfgBB
#print axioms tiltAA
#print axioms tiltAB
#print axioms tiltBA
#print axioms tiltBB
#print axioms renormalisers_differ
#print axioms zA_value
#print axioms ratio_AA
#print axioms ratio_BA
#print axioms proportionality_cross
#print axioms cross_inequality
#print axioms no_proportionality_constant
#print axioms spread_is_renormaliser
#print axioms z1'
#print axioms zA'
#print axioms zB'
#print axioms cfgAB'
#print axioms cfgBB'
#print axioms tiltAB'
#print axioms tiltBB'
#print axioms eq6_ranks_bb_above_ab
#print axioms sampling_ranks_ab_above_bb
#print axioms rank_reversal
#print axioms inv_one_rat
#print axioms gamma1_step_exact
#print axioms gamma1_tilt_exact

end LLMCFG
