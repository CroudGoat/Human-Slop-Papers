#!/usr/bin/env python3
"""6ND audit of the printed FLOPs columns in arXiv:2203.15556v1 (Chinchilla).

Read out of the pinned source, not from memory:

  * Table 3 (``tab:compute``, Approach 1), section 3.2
  * Table 3 of appendix C.2 (``tab:compute23``, Approaches 2 and 3)
  * page 8 prose for the 175B and 280B compute-optimal points

Every printed cell is compared against its own 6ND estimate, using exact
fractions.Fraction arithmetic on the printed decimals. A cell that agrees with
its (parameters, tokens) pair lands at ratio 1.000.
"""
from fractions import Fraction as F


def parse_sci(text):
    """Parse a printed value such as ``1.26e+24`` into an exact Fraction."""
    mantissa, exponent = text.split("e")
    return F(mantissa) * F(10) ** int(exponent)


def sci(value, sig=3):
    """Render a Fraction in the printed ``d.dde+nn`` scientific style."""
    if value == 0:
        return "0"
    sign = "-" if value < 0 else ""
    value = abs(value)
    exponent = 0
    while value >= 10:
        value /= 10
        exponent += 1
    while value < 1:
        value *= 10
        exponent -= 1
    scale = F(10) ** (sig - 1)
    scaled = value * scale
    rounded = (2 * scaled.numerator + scaled.denominator) // (2 * scaled.denominator)
    mantissa = F(rounded, 1) / scale
    if mantissa >= 10:
        mantissa /= 10
        exponent += 1
    return "%s%.*fe%s%02d" % (sign, sig - 1, float(mantissa),
                             "+" if exponent >= 0 else "-", abs(exponent))


def six_nd(params_billions, tokens_trillions):
    """6 * N * D with N in parameters (1e9 units) and D in tokens (1e12 units)."""
    return 6 * params_billions * tokens_trillions * F(10) ** 21


# (label, parameters in billions, printed FLOPs, tokens in trillions)
APPROACH_1 = [
    ("400 Million", F("0.4"), "1.92e+19", F("0.008")),
    ("1 Billion", F("1"), "1.21e+20", F("0.0202")),
    ("10 Billion", F("10"), "1.23e+22", F("0.2051")),
    ("67 Billion", F("67"), "5.76e+23", F("1.5")),
    ("175 Billion", F("175"), "3.85e+24", F("3.7")),
    ("280 Billion", F("280"), "9.90e+24", F("5.9")),
    ("520 Billion", F("520"), "3.43e+25", F("11.0")),
    ("1 Trillion", F("1000"), "1.27e+26", F("21.2")),
    ("10 Trillion", F("10000"), "1.30e+28", F("216.2")),
]

APPROACH_2 = [
    ("400 Million", F("0.4"), "1.84e+19", F("0.0077")),
    ("1 Billion", F("1"), "1.20e+20", F("0.0200")),
    ("10 Billion", F("10"), "1.32e+22", F("0.2195")),
    ("67 Billion", F("67"), "6.88e+23", F("1.7")),
    ("175 Billion", F("175"), "4.54e+24", F("4.3")),
    ("280 Billion", F("280"), "1.18e+25", F("7.1")),
    ("520 Billion", F("520"), "4.19e+25", F("13.4")),
    ("1 Trillion", F("1000"), "1.59e+26", F("26.5")),
    ("10 Trillion", F("10000"), "1.75e+28", F("292.0")),
]

APPROACH_3 = [
    ("400 Million", F("0.4"), "2.21e+19", F("0.0092")),
    ("1 Billion", F("1"), "1.62e+20", F("0.0271")),
    ("10 Billion", F("10"), "2.46e+22", F("0.4101")),
    ("67 Billion", F("67"), "1.71e+24", F("4.1")),
    ("175 Billion", F("175"), "1.26e+24", F("12.0")),
    ("280 Billion", F("280"), "3.52e+25", F("20.1")),
    ("520 Billion", F("520"), "1.36e+26", F("43.5")),
    ("1 Trillion", F("1000"), "5.65e+26", F("94.1")),
    ("10 Trillion", F("10000"), "8.55e+28", F("1425.5")),
]


def audit(rows, heading):
    print(heading)
    print("%-13s %12s %14s %14s %8s %10s" %
          ("parameters", "FLOPs", "tokens", "6ND", "ratio", "deviation"))
    ratios = []
    for label, params, flops_text, tokens in rows:
        flops = parse_sci(flops_text)
        estimate = six_nd(params, tokens)
        ratio = flops / estimate
        ratios.append((label, ratio, flops))
        print("%-13s %12s %11s T %14s %8.4f %+9.2f%%%s" %
              (label, flops_text, str(float(tokens)), sci(estimate),
               float(ratio), float(ratio - 1) * 100,
               "  <-- 10x low" if abs(ratio - 1) > 0.05 else ""))
    print()
    return ratios


audit(APPROACH_1, "Table 3 (Approach 1, tab:compute) - 6ND check")
a2 = audit(APPROACH_2, "Table A3, Approach 2 block (tab:compute23) - 6ND check")
a3 = audit(APPROACH_3, "Table A3, Approach 3 block (tab:compute23) - 6ND check")

worst_a2 = max(a2, key=lambda r: abs(r[1] - 1))
worst_a3_others = max((r for r in a3 if r[0] != "175 Billion"),
                      key=lambda r: abs(r[1] - 1))
print("Largest deviation in the other eight Approach-3 rows: %s at %+.2f%%"
      % (worst_a3_others[0], float(worst_a3_others[1] - 1) * 100))
print("Largest deviation in the nine Approach-2 rows:        %s at %+.2f%%"
      % (worst_a2[0], float(worst_a2[1] - 1) * 100))
print()

print("Monotonicity of the Approach-3 FLOPs column (parameters are increasing):")
for (label_a, _, flops_a, _), (label_b, _, flops_b, _) in zip(APPROACH_3, APPROACH_3[1:]):
    print("  %13s -> %-13s %12s -> %-12s %s" %
          (label_a, label_b, flops_a, flops_b,
           "DECREASE (monotonicity violated)" if parse_sci(flops_b) <= parse_sci(flops_a)
           else "increases"))
print()

print("Requirement implied by the printed 175B Approach-3 token count:")
required = six_nd(F("175"), F("12.0"))
printed = parse_sci("1.26e+24")
print("  12.0 Trillion tokens at 175B need 6ND = %s FLOPs; the cell prints %s."
      % (sci(required), sci(printed)))
print("  printed / 6ND = %s, i.e. the cell understates the requirement 10-fold."
      % (printed / required))
print()

print("Page 8 prose versus Table 3 for the same model sizes:")
prose = [
    ("175 Billion", F("175"), parse_sci("4.41e+24"), F("4.2"),
     parse_sci("3.85e+24"), F("3.7"), False),
    ("280 Billion", F("280"), parse_sci("1.00e+25"), F("6.8"),
     parse_sci("9.90e+24"), F("5.9"), True),
]
for label, params, prose_flops, prose_tokens, table_flops, table_tokens, approx in prose:
    print("  %s: prose %s%s FLOPs / %s T tokens; Table 3 %s FLOPs / %s T tokens"
          % (label, "~" if approx else "", sci(prose_flops), str(float(prose_tokens)),
             sci(table_flops), str(float(table_tokens))))
    print("    token count %+.2f%%, FLOPs %+.2f%%; prose 6ND ratio %.4f, "
          "Table 3 6ND ratio %.4f"
          % (float((prose_tokens / table_tokens - 1) * 100),
             float((prose_flops / table_flops - 1) * 100),
             float(prose_flops / six_nd(params, prose_tokens)),
             float(table_flops / six_nd(params, table_tokens))))
print("  (the 280B prose FLOP budget is given only as ``approximately 10^25``;")
print("   the token counts are the sharp comparison at both sizes)")
print()

violations = [label for label, ratio, _ in a3 if abs(ratio - 1) > 0.05]
assert violations == ["175 Billion"], violations
assert worst_a3_others[1] > F("0.95") and worst_a2[1] > F("0.98")
print("Verdict: one printed cell (175B, Approach 3) is 10x below its own 6ND estimate")
print("and breaks the monotone FLOPs column; the other 17 rows printed next to it stay")
print("within 4.6% of 6ND, and the page-8 prose pairs sit 13.5-15.3% above Table 3.")
