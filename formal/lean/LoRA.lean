import Std

/- # LoRA First-Step Orientation Dependence (arXiv:2106.09685, §4.1)
Verdict: MATHEMATICAL PROPERTY (identical zero init and unit ||A|| yield orientation-dependent step 1). -/

namespace LoRA

abbrev Vec2 := Rat × Rat

def dot (a b : Vec2) : Rat := a.1 * b.1 + a.2 * b.2

/-- First-step effective weight update `-G A^T A` when `B = 0`, scale = 1, lr = 1. -/
def firstUpdate (a g : Vec2) : Vec2 :=
  let proj := dot a g
  (-(proj * a.1), -(proj * a.2))

def sqNorm (v : Vec2) : Rat := dot v v

/-- Exact squared-norm identity: `||ΔW₁||² = (a·g)² * ||a||²`. -/
theorem firstUpdate_sqNorm (a g : Vec2) :
    sqNorm (firstUpdate a g) = (dot a g) * (dot a g) * sqNorm a := by
  simp only [sqNorm, firstUpdate, dot]; grind

def UpdateDependsOnlyOnNorm : Prop :=
  ∀ a1 a2 g : Vec2, sqNorm a1 = sqNorm a2 → firstUpdate a1 g = firstUpdate a2 g

theorem orthogonal_stalls_update : ¬ UpdateDependsOnlyOnNorm := by
  intro h
  have h1 := h (1, 0) (0, 1) (1, 0) (by simp only [sqNorm, dot]; grind)
  simp only [firstUpdate, dot] at h1
  have := congrArg Prod.fst h1
  grind

/-- Corrected theorem: aligning unit vector `a` with `g` recovers the full negative gradient. -/
theorem aligned_unit_recovers_grad (g : Vec2) (hg : sqNorm g = 1) :
    firstUpdate g g = (-g.1, -g.2) := by
  simp only [firstUpdate, sqNorm, dot] at *
  have h1 : g.1 * g.1 + g.2 * g.2 = 1 := hg
  grind

#print axioms firstUpdate_sqNorm
#print axioms orthogonal_stalls_update
#print axioms aligned_unit_recovers_grad

end LoRA
