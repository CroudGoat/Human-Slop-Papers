import itertools
import numpy as np
from scipy.optimize import quadratic_assignment


def main() -> None:
    a = np.array([[0, 20, 30], [20, 0, 10], [30, 10, 0]], dtype=np.uint8)
    b = np.array([[0, 40, 20], [40, 0, 50], [20, 50, 0]], dtype=np.uint8)
    af, bf = a.astype(np.float64), b.astype(np.float64)

    res_u8 = quadratic_assignment(a, b, method="2opt", options={"maximize": True, "rng": 0})
    res_f64 = quadratic_assignment(af, bf, method="2opt", options={"maximize": True, "rng": 0})
    true_u8_score = float(np.sum(af * bf[res_u8.col_ind][:, res_u8.col_ind]))
    brute_best = max(
        float(np.sum(af * bf[list(p)][:, list(p)])) for p in itertools.permutations(range(3))
    )

    # Scale check: 200 random 7x7 uint8 problems.
    rng = np.random.default_rng(0)
    worse = 0
    for i in range(200):
        ra = rng.integers(0, 50, size=(7, 7), dtype=np.uint8)
        rb = rng.integers(0, 50, size=(7, 7), dtype=np.uint8)
        ru = quadratic_assignment(ra, rb, method="2opt", options={"maximize": True, "rng": i})
        rf = quadratic_assignment(ra.astype(float), rb.astype(float), method="2opt", options={"maximize": True, "rng": i})
        su = float(np.sum(ra.astype(float) * rb.astype(float)[ru.col_ind][:, ru.col_ind]))
        sf = float(rf.fun)
        if su < sf:
            worse += 1

    assert float(res_u8.fun) != true_u8_score
    assert float(res_f64.fun) == brute_best
    assert true_u8_score < brute_best
    assert worse == 200

    print(f"3x3_uint8_bug : perm={res_u8.col_ind.tolist()} reported_fun={res_u8.fun} true_fun={true_u8_score:.1f}")
    print(f"3x3_float_ctrl: perm={res_f64.col_ind.tolist()} reported_fun={res_f64.fun:.1f} brute_opt={brute_best:.1f}")
    print(f"7x7_uint8_worse_than_float={worse}/200")


if __name__ == "__main__":
    main()
