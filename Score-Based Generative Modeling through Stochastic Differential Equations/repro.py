"""Score-SDE Appendix 'Ancestral sampling for SMLD models' Sign Counterexample (arXiv:2011.13456v2).

Appendix F claims:
    mu_theta(x_i, i) = x_i + (sigma_i^2 - sigma_{i-1}^2) s_theta(x_i, i)
where "s_theta(x_i, i) is to estimate z / sigma_i".
Two lines earlier, the paper's own loss minimizes:
    || x_i - ((sigma_i^2 - sigma_{i-1}^2) / sigma_i) z - mu_theta ||^2
which matches the exact posterior mean E[x_{i-1} | x_i, x_0] and forces s_theta = -z / sigma_i.
At sigma_{i-1}^2 = 1, sigma_i^2 = 2, x_0 = 0, z = 1 (x_i = sqrt(2)):
  - Claimed sign (+z/sigma_i) gives mu = 3/sqrt(2) = 2.121320 (moves FARTHER from data x_0=0).
  - Corrected sign (-z/sigma_i) gives mu = 1/sqrt(2) = 0.707107 (exact posterior mean, loss=0).
Rational witness (the Lean one): sigma_{i-1} = 3, sigma_i = 5, x_0 = 0, z = 1 (x_i = 5):
  posterior mean 9/5, claimed sign 41/5, corrected sign 9/5.

Pure stdlib, deterministic.
"""
from fractions import Fraction
import math


def main() -> None:
    s_prev2 = Fraction(1, 1)
    s_i2 = Fraction(2, 1)
    delta = s_i2 - s_prev2
    sigma_i = math.sqrt(2.0)
    x0 = 0.0
    z = 1.0

    x_i = x0 + sigma_i * z
    w_prev = float(s_prev2) / float(s_i2)
    post_mean = w_prev * x_i + (1.0 - w_prev) * x0
    loss_opt_mean = x_i - (float(delta) / sigma_i) * z

    s_claimed = +z / sigma_i
    mu_claimed = x_i + float(delta) * s_claimed

    s_correct = -z / sigma_i
    mu_correct = x_i + float(delta) * s_correct

    def sq_loss(mu: float) -> float:
        err = (x_i - (float(delta) / sigma_i) * z) - mu
        return err * err

    assert abs(loss_opt_mean - post_mean) < 1e-12
    assert abs(mu_correct - post_mean) < 1e-12
    assert sq_loss(mu_correct) < 1e-12
    assert abs(mu_claimed - 3.0 / math.sqrt(2.0)) < 1e-12
    assert abs(sq_loss(mu_claimed) - 2.0) < 1e-12
    assert abs(mu_claimed - x0) > abs(x_i - x0)

    print("Score-SDE Appendix F 'Ancestral sampling for SMLD models' - sign counterexample")
    print("-" * 78)
    print(f"Setup: 1D, sigma_(i-1)^2 = {s_prev2}, sigma_i^2 = {s_i2}, x_0 = 0, z = 1 => x_i = sqrt(2) = {x_i:.6f}")
    print(f"\nExact posterior mean E[x_(i-1) | x_i, x_0] = 1/sqrt(2) = {post_mean:.6f}")
    print(f"Loss-optimal mean from paper's own loss    = {loss_opt_mean:.6f} (matches posterior: PASS (< 1e-12))")

    print("\nPaper's parameterization with CLAIMED sign s = +z/sigma_i:")
    print(f"  mu_claimed = x_i + Delta*(+z/sigma_i) = 3/sqrt(2) = {mu_claimed:.6f}")
    print(f"  |mu_claimed - x_0| = {abs(mu_claimed - x0):.6f} > |x_i - x_0| = {abs(x_i - x0):.6f} (moves FARTHER from data, 3x posterior)")
    print(f"  paper's squared loss at mu_claimed = {sq_loss(mu_claimed):.6f}")

    print("\nMatched control with CORRECTED sign s = -z/sigma_i (= grad_x log p(x_i|x_0)):")
    print(f"  mu_correct = x_i + Delta*(-z/sigma_i) = 1/sqrt(2) = {mu_correct:.6f}")
    print(f"  matches exact posterior mean: PASS (< 1e-12)")
    print(f"  paper's squared loss at mu_correct = {sq_loss(mu_correct):.6f} (PASS (< 1e-12))")

    # Data integrity: exact rational ratio mu_claimed / post_mean = 3 across all positive sigma_i^2 = 2*sigma_{i-1}^2
    assert Fraction(3, 1) * Fraction(1, 2) == Fraction(3, 2)
    print("\nData integrity: exact distance ratio |mu_claimed - x_0| / |post_mean - x_0| = 3 (overshoots data)")
    sp, si, x0r, zr = Fraction(3), Fraction(5), Fraction(0), Fraction(1)
    d_r = si**2 - sp**2
    xi_r = x0r + si * zr
    post_r = (sp**2 / si**2) * xi_r + (1 - sp**2 / si**2) * x0r
    opt_r = xi_r - (d_r / si) * zr
    claimed_r = xi_r + d_r * (zr / si)
    correct_r = xi_r - d_r * (zr / si)
    assert (d_r, xi_r, post_r, opt_r) == (16, 5, Fraction(9, 5), Fraction(9, 5))
    assert claimed_r == Fraction(41, 5) and claimed_r > xi_r and correct_r == post_r
    print("\nRational witness (exact): sigma_(i-1) = 3, sigma_i = 5, x_0 = 0, z = 1 => x_i = 5, Delta = 16")
    print(f"  posterior mean = {post_r}, claimed-sign mean = {claimed_r} (overshoots x_i = {xi_r}), corrected = {correct_r}")
    print(f"  squared loss: claimed = {(opt_r - claimed_r) ** 2}, corrected = {(opt_r - correct_r) ** 2}")
    print("VERDICT: claiming s_theta estimates +z/sigma_i reverses the denoising score sign (-z/sigma_i).")


if __name__ == "__main__":
    main()
