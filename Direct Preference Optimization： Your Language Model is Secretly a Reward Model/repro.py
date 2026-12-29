"""arXiv:2305.18290v3 Appendix A.4 vs Eq.(7)/(8): inverted preference direction.

Appendix A.4 restates the DPO gradient with the preference direction flipped:
it differentiates -log sigmoid(r_l - r_w) (Eq. 7 with y_l - y_w) and ends with
the weight sigma(r_w - r_l), while the main text Eq.(8) and the actual
derivative of the Eq.(7) loss -log sigmoid(r_w - r_l) carry sigma(r_l - r_w).

Model: two completions {y_w, y_l} for one prompt; 1-parameter logistic policy
pi_theta(y_w|x) = sigmoid(z), pi_theta(y_l|x) = 1 - sigmoid(z); pi_ref fixed.
Gradient identity sigma(x) + sigma(-x) = 1 makes the two weights complements.
"""
import math


def sig(x):
    if x >= 0:
        return 1.0 / (1.0 + math.exp(-x))
    e = math.exp(x)
    return e / (1.0 + e)


def logsig(x):
    if x >= 0:
        return -math.log1p(math.exp(-x))
    return x - math.log1p(math.exp(x))


def setup(z, beta, pref_w, pref_l):
    pw = sig(z)
    pl = 1.0 - pw
    a = beta * math.log(pw / pref_w)      # r_w = beta log(pi_w / pi_ref_w)
    b = beta * math.log(pl / pref_l)      # r_l = beta log(pi_l / pi_ref_l)
    gw = 1.0 - pw                          # d log pi_w / dz
    gl = -pw                                # d log pi_l / dz
    return a, b, gw, gl


def L_dpo(z, beta, pref_w, pref_l):
    """Eq.(7): the actual DPO loss -log sigmoid(r_w - r_l)."""
    a, b, _, _ = setup(z, beta, pref_w, pref_l)
    return -logsig(a - b)


def fd(f, z, h=1e-6):
    return (f(z + h) - f(z - h)) / (2 * h)


BETA, PW, PL = 0.1, 0.6, 0.4
print("=== Eq.(7) loss gradient vs the two formulas, beta=0.1, pi_ref=0.6/0.4 ===\n")
print(f"{'z':>6} {'fd d/dz Eq.(7)':>15} {'Eq.(8) main text':>17} {'Appendix A.4':>14}")
for z in (-6.0, -3.0, 0.0, 3.0, 6.0):
    a, b, gw, gl = setup(z, BETA, PW, PL)
    f = lambda zz: L_dpo(zz, BETA, PW, PL)
    g_fd = fd(f, z)
    eq8 = -BETA * sig(b - a) * (gw - gl)        # main text Eq.(8)
    app = -BETA * sig(a - b) * (gw - gl)        # appendix A.4 final line
    print(f"{z:>6.1f} {g_fd:>+15.9f} {eq8:>+17.9f} {app:>+14.9f}")
    assert abs(g_fd - eq8) < 1e-8, (z, g_fd, eq8)
    assert abs((g_fd - app) - 0.0) > 1e-3       # appendix formula disagrees
print("\n  finite differences match Eq.(8) to <1e-8 at every z;")
print("  the Appendix A.4 formula disagrees at every z (except the sign flip z where a=b).")

print("\n=== The two weights are exact complements: sigma(x) + sigma(-x) = 1 ===\n")
worst = 0.0
for x in [x * 0.25 for x in range(-40, 41)]:
    worst = max(worst, abs(sig(x) + sig(-x) - 1.0))
    assert abs(sig(x) + sig(-x) - 1.0) < 1e-12
print(f"  max |sigma(x) + sigma(-x) - 1| over x in [-10, 10] step 0.25: {worst:.2e}")
print("  so Appendix A.4's weight sigma(r_w - r_l) = 1 - Eq.(8)'s sigma(r_l - r_w).")

print("\n=== Limiting behaviour as the model learns the preference (a - b grows) ===\n")
print(f"{'a-b':>8} {'Eq.(8) sigma(b-a)':>18} {'App. sigma(a-b)':>16}")
prev_eq8 = None
for m in (0.0, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0, 32.0):
    w_eq8 = sig(-m)
    w_app = sig(m)
    print(f"{m:>8.1f} {w_eq8:>18.9f} {w_app:>16.9f}")
    if prev_eq8 is not None:
        assert w_eq8 < prev_eq8          # Eq.(8) weight vanishes
    prev_eq8 = w_eq8
print("\n  Eq.(8): gradient weight -> 0 as the policy matches the preference (correct).")
print("  Appendix A.4: retains the leading minus sign (still pushes toward y_w),")
print("  but attaches the inverted complement weight sigma(r_w - r_l) -> 1 instead of 0,")
print("  contradicting both Sec. 4 Eq.(8) and its own inverted opening loss -log sigma(r_l - r_w)")
print("  (whose true gradient has a + sign).")
assert sig(-32.0) < 1e-13 and sig(32.0) > 1 - 1e-13
