#!/usr/bin/env python3
"""The Llama 3 Herd of Models (arXiv:2407.21783v3), Table 5 (Sec. 3.3.4, p.12).

Prose: "466 job interruptions ... 47 planned ... the remaining 419 were
unexpected interruptions, which are classified in Table 5".

The printed Interruption Count column sums to exactly 419, and 17 of 18 rows
satisfy printed% = count/419 to the printed 0.1 precision -- but the Faulty
GPU row prints 30.1% instead of 148/419 = 35.322%. Consequently the % column
sums to 94.9% (not 100%), and the prose claim "GPU issues ... accounting for
58.7% of all unexpected issues" equals the sum of the (wrong) printed GPU
percentages, while the GPU counts give 268/419 = 63.962%.

Exact fractions.Fraction arithmetic only.
"""
from fractions import Fraction as F

ROWS = [  # component, category, interruption count, printed % of interruptions
    ("Faulty GPU", "GPU", 148, F("30.1")),
    ("GPU HBM3 Memory", "GPU", 72, F("17.2")),
    ("Software Bug", "Dependency", 54, F("12.9")),
    ("Network Switch/Cable", "Network", 35, F("8.4")),
    ("Host Maintenance", "Unplanned Maintenance", 32, F("7.6")),
    ("GPU SRAM Memory", "GPU", 19, F("4.5")),
    ("GPU System Processor", "GPU", 17, F("4.1")),
    ("NIC", "Host", 7, F("1.7")),
    ("NCCL Watchdog Timeouts", "Unknown", 7, F("1.7")),
    ("Silent Data Corruption", "GPU", 6, F("1.4")),
    ("GPU Thermal Interface + Sensor", "GPU", 6, F("1.4")),
    ("SSD", "Host", 3, F("0.7")),
    ("Power Supply", "Host", 3, F("0.7")),
    ("Server Chassis", "Host", 2, F("0.5")),
    ("IO Expansion Board", "Host", 2, F("0.5")),
    ("Dependency", "Dependency", 2, F("0.5")),
    ("CPU", "Host", 2, F("0.5")),
    ("System Memory", "Host", 2, F("0.5")),
]


def main() -> None:
    total = sum(r[2] for r in ROWS)
    print("Llama 3 Herd of Models (arXiv:2407.21783v3), Table 5 (Sec. 3.3.4, p.12)")
    print(f"sum of printed Interruption Count column = {total} (== 419 : {total == 419})")
    pct_sum = sum(r[3] for r in ROWS)
    print(f"sum of printed '% of Interruptions' column = {float(pct_sum)}% (should be 100)")
    print()
    tol = F(5, 100)  # printed percentages are rounded to 0.1
    bad = []
    print(f"{'component':32s}{'count':>6}  {'printed':>8}  {'count/419':>10}  verdict")
    for name, cat, n, pct in ROWS:
        exact = F(100 * n, total)
        ok = abs(exact - pct) <= tol
        if not ok:
            bad.append((name, n, pct, exact))
        print(f"{name:32s}{n:6d}  {float(pct):7.1f}%  {float(exact):9.3f}%  "
              f"{'ok' if ok else 'MISMATCH'}")
    print()
    print(f"exactly {len(bad)} of {len(ROWS)} rows violate % = count/419: "
          f"{[b[0] for b in bad]}")
    for name, n, pct, exact in bad:
        print(f"  {name}: {n}/419 = {exact} = {float(exact):.4f}% != printed {float(pct)}%"
              f" (delta {float(pct - exact):+.4f} pp)")
    print("17/18 rows match count/419 at the printed precision: "
          f"{len(ROWS) - len(bad) == 17}")

    gpu_rows = [r for r in ROWS if r[1] == "GPU"]
    gpu_c = sum(r[2] for r in gpu_rows)
    gpu_p = sum(r[3] for r in gpu_rows)
    print()
    print("prose: 'GPU issues ... accounting for 58.7% of all unexpected issues'")
    print(f"  sum of printed GPU percentages = {float(gpu_p)}% -> equals printed 58.7% : "
          f"{gpu_p == F('58.7')}")
    print(f"  sum of GPU counts = {gpu_c}; {gpu_c}/419 = {F(gpu_c, total)} = "
          f"{float(F(gpu_c, total) * 100):.4f}%")
    print("  => the prose figure is the sum of the (wrong) printed percentages,")
    print("     so the count column and the percentage column cannot both hold.")

    assert total == 419
    assert pct_sum == F("94.9")
    assert [b[0] for b in bad] == ["Faulty GPU"]
    assert bad[0][3] == F(14800, 419) and f"{float(bad[0][3]):.3f}" == "35.322"
    assert gpu_c == 268 and gpu_p == F("58.7")
    assert F(gpu_c, total) == F(268, 419) and f"{float(F(gpu_c, total) * 100):.3f}" == "63.962"
    print()
    print("PASS (< 1e-12)  [all assertions exact rational arithmetic]")


if __name__ == "__main__":
    main()
