"""Tree of Thoughts (arXiv:2305.10601v2), Table table:results_crosswords:
three cells are GRIM-impossible -- no integer success count exists for the
printed percentages under the paper's own denominators.

Sec. 5.1 (Task setup) fixes the denominators: 20 test games, each a 5x5 board
with 25 letters and 10 words, i.e. 500 letters, 200 words, and 20 games in
total, and "we consider three levels of success: the portion of correct letters
(25 per game), words (10 per game), and games".

The table prints (Letter %, Word %, Game %):
    IO:          38.7, 14,   0
    CoT:         40.6, 15.6, 1
    ToT (ours):  78,   60,   20
    +best state: 82.4, 67.5, 35
    -prune:      65.4, 41.5, 5
    -backtrack:  54.6, 20,   5

A cell printed at 1 decimal place p must correspond to an integer count k with
p - 0.05 <= 100k/denominator <= p + 0.05. Three cells admit NO such integer:
    IO   letter 38.7 -> 193.5/500 letters
    CoT  word   15.6 -> 31.2/200 words
    CoT  game   1    -> 0.2/20 games
while the other 15 cells are exact integer counts (e.g. CoT letter 40.6 = 203,
ToT game 20 = 4 games, which the text confirms: "solving 4 out of 20 games" and
"+best state ... solves 7/20 games").

All arithmetic is exact (fractions.Fraction); no floats.
"""
from fractions import Fraction as F

GAMES, WORDS, LETTERS = 20, 200, 500
HALF = F(1, 20)  # 1-dp rounding window: printed p covers [p - 0.05, p + 0.05]

ROWS = [
    ("IO", "38.7", "14", "0"),
    ("CoT", "40.6", "15.6", "1"),
    ("ToT (ours)", "78", "60", "20"),
    ("+best state", "82.4", "67.5", "35"),
    ("-prune", "65.4", "41.5", "5"),
    ("-backtrack", "54.6", "20", "5"),
]


def attainable(pct: F, denom: int) -> tuple[bool, F | None]:
    """Is there an integer count k in [0, denom] with pct - 0.05 <= 100k/denom <= pct + 0.05?"""
    lo = (pct - HALF) * denom / 100
    hi = (pct + HALF) * denom / 100
    k_lo = lo.numerator // lo.denominator if lo > 0 else 0
    for k in range(k_lo, min(denom, int(hi) + 1) + 1):
        if lo <= F(k) and F(k) <= hi:
            return True, F(k)
    return False, None


def main() -> None:
    print("=== GRIM check of all 18 cells under the paper's denominators ===")
    print(f"denominators (Sec. 5.1): {GAMES} games, {WORDS} words (10/game), {LETTERS} letters (25/game)")
    impossible = []
    attainable_cells = []
    for label, letter, word, game in ROWS:
        for kind, printed, denom in (("letter", letter, LETTERS), ("word", word, WORDS),
                                     ("game", game, GAMES)):
            pct = F(printed)
            ok, k = attainable(pct, denom)
            if ok:
                attainable_cells.append((label, kind, printed, k))
                print(f"  {label:12s} {kind:6s} {printed:>5s}% -> exact count {k}/{denom}  OK")
            else:
                exact = pct * denom / 100
                impossible.append((label, kind, printed, exact, denom))
                print(f"  {label:12s} {kind:6s} {printed:>5s}% -> {float(exact):.1f}/{denom}"
                      f"  IMPOSSIBLE (no integer count in [{float(pct-HALF):.2f}%,"
                      f" {float(pct+HALF):.2f}%])")
    print(f"cells: {len(ROWS) * 3}, attainable: {len(attainable_cells)}, impossible: {len(impossible)}")
    assert len(impossible) == 3 and len(attainable_cells) == 15

    print()
    print("=== The three impossible cells (exact fractional counts) ===")
    for label, kind, printed, exact, denom in impossible:
        print(f"  {label} {kind}: printed {printed}% = {exact} = {float(exact):.1f}/{denom}"
              f" (non-integer count, denominator {exact.denominator} after reduction)")
    assert (impossible[0][3] == F(387, 2) and impossible[1][3] == F(156, 5)
            and impossible[2][3] == F(1, 5))
    assert [(r[0], r[1]) for r in impossible] == [("IO", "letter"), ("CoT", "word"), ("CoT", "game")]

    print()
    print("=== Controls: the other 15 cells are exact integer counts ===")
    byk = {(label, kind): (printed, k) for label, kind, printed, k in attainable_cells}
    checks = [
        ("CoT", "letter", F("40.6"), 203), ("ToT (ours)", "letter", F("78"), 390),
        ("+best state", "letter", F("82.4"), 412), ("-prune", "letter", F("65.4"), 327),
        ("-backtrack", "letter", F("54.6"), 273), ("IO", "word", F("14"), 28),
        ("ToT (ours)", "word", F("60"), 120), ("+best state", "word", F("67.5"), 135),
        ("-prune", "word", F("41.5"), 83), ("-backtrack", "word", F("20"), 40),
        ("IO", "game", F("0"), 0), ("ToT (ours)", "game", F("20"), 4),
        ("+best state", "game", F("35"), 7), ("-prune", "game", F("5"), 1),
        ("-backtrack", "game", F("5"), 1),
    ]
    for label, kind, pct, k in checks:
        printed, kk = byk[(label, kind)]
        assert F(printed) == pct and kk == k, (label, kind)
        assert F(100 * k) / ({ "letter": LETTERS, "word": WORDS, "game": GAMES }[kind]) == pct
    print("  all 15 verified: count/denominator reproduces the printed percentage exactly,")
    print("  e.g. ToT game 4/20 = 20% (text: 'solving 4 out of 20 games'),")
    print("  +best state 7/20 = 35% (text: 'solves 7/20 games'), +best state word 135/200 = 67.5%")
    print()
    print("ALL ASSERTIONS PASSED: exactly three GRIM-impossible cells")
    print("(IO letter 38.7, CoT word 15.6, CoT game 1); the other 15 cells are")
    print("exact integer counts under the paper's own 500/200/20 denominators.")


if __name__ == "__main__":
    main()
