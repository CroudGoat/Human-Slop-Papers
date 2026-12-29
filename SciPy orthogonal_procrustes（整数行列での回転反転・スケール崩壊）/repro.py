import numpy as np
from scipy.linalg import orthogonal_procrustes


def main() -> None:
    m_i8 = np.array([[20, 1], [1, 20]], dtype=np.int8)
    m_f64 = m_i8.astype(np.float64)

    r_i8, scale_i8 = orthogonal_procrustes(m_i8, m_i8)
    r_f64, scale_f64 = orthogonal_procrustes(m_f64, m_f64)

    diag_i8 = [round(float(x), 4) for x in np.diag(r_i8)]
    diag_f64 = [round(float(x), 4) for x in np.diag(r_f64)]

    assert np.allclose(r_i8, -np.eye(2), atol=1e-6)
    assert np.allclose(r_f64, np.eye(2), atol=1e-6)
    assert abs(scale_i8 - 222.0) < 1e-6
    assert abs(scale_f64 - 802.0) < 1e-6

    print(f"int8_bug   : diag(R)={diag_i8} scale={scale_i8:.1f}")
    print(f"float64_ctrl: diag(R)={diag_f64} scale={scale_f64:.1f}")


if __name__ == "__main__":
    main()
