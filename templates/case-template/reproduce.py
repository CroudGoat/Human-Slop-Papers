"""Minimal self-contained counterexample template using exact arithmetic."""

from fractions import Fraction


def main() -> None:
    # Replace with a minimal counterexample and matched control assertion.
    unweighted = (Fraction(1, 2) + Fraction(1, 4)) / 2
    weighted = Fraction(1 + 1, 2 + 4)
    assert unweighted != weighted
    print(f"unweighted={unweighted} weighted={weighted}")


if __name__ == "__main__":
    main()
