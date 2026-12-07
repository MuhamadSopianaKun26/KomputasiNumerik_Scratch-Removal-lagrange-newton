"""
Modul Interpolasi Polinomial (From Scratch).

Mengimplementasikan dua metode interpolasi numerik klasik tanpa library instan:
1. Polinomial Interpolasi Lagrange
2. Polinomial Beda Terbagi Newton (Newton Divided Difference)
"""

from __future__ import annotations

import numpy as np


def _validate_nodes(x_nodes: np.ndarray, y_nodes: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Memvalidasi simpul interpolasi agar berdimensi sama dan unik pada sumbu x."""
    x = np.asarray(x_nodes, dtype=np.float64)
    y = np.asarray(y_nodes, dtype=np.float64)

    if x.ndim != 1 or y.ndim != 1:
        raise ValueError("x_nodes dan y_nodes harus berupa array 1D.")
    if len(x) == 0 or len(x) != len(y):
        raise ValueError("x_nodes dan y_nodes harus tidak kosong dan memiliki panjang yang sama.")
    if len(np.unique(x)) != len(x):
        raise ValueError("Nilai x_nodes harus unik (tidak boleh ada simpul duplikat).")

    return x, y


def lagrange_basis(x_nodes: np.ndarray, i: int, x_eval: np.ndarray) -> np.ndarray:
    """
    Menghitung polinomial basis Lagrange L_i(x) pada titik evaluasi x_eval.

    L_i(x) = prod_{j=0, j!=i}^{n} (x - x_j) / (x_i - x_j)
    """
    n = len(x_nodes)
    basis = np.ones_like(x_eval, dtype=np.float64)

    for j in range(n):
        if j != i:
            basis *= (x_eval - x_nodes[j]) / (x_nodes[i] - x_nodes[j])

    return basis


def lagrange_interpolate(
    x_nodes: np.ndarray | list[float],
    y_nodes: np.ndarray | list[float],
    x_eval: np.ndarray | list[float] | float,
) -> np.ndarray | float:
    """
    Mengevaluasi Polinomial Interpolasi Lagrange derajat n pada titik x_eval.

    P_n(x) = sum_{i=0}^{n} y_i * L_i(x)
    """
    x, y = _validate_nodes(np.asarray(x_nodes), np.asarray(y_nodes))
    is_scalar = np.isscalar(x_eval)
    x_arr = np.atleast_1d(np.asarray(x_eval, dtype=np.float64))

    result = np.zeros_like(x_arr, dtype=np.float64)
    n = len(x)

    for i in range(n):
        result += y[i] * lagrange_basis(x, i, x_arr)

    return float(result[0]) if is_scalar else result


def newton_divided_diff_table(
    x_nodes: np.ndarray | list[float],
    y_nodes: np.ndarray | list[float],
) -> tuple[np.ndarray, np.ndarray]:
    """
    Menyusun tabel beda terbagi Newton (Newton Divided Difference Table).

    f[x_i, ..., x_{i+k}] = (f[x_{i+1}, ..., x_{i+k}] - f[x_i, ..., x_{i+k-1}]) / (x_{i+k} - x_i)

    Returns:
        coeffs: Koefisien polinomial Newton (baris pertama tiap kolom: f[x_0, ..., x_k]).
        table: Matriks segitiga bawah lengkap berukuran (n+1) x (n+1).
    """
    x, y = _validate_nodes(np.asarray(x_nodes), np.asarray(y_nodes))
    m = len(x)
    table = np.zeros((m, m), dtype=np.float64)
    table[:, 0] = y

    for k in range(1, m):
        for i in range(m - k):
            numerator = table[i + 1, k - 1] - table[i, k - 1]
            denominator = x[i + k] - x[i]
            table[i, k] = numerator / denominator

    coeffs = table[0, :].copy()
    return coeffs, table


def newton_interpolate(
    x_nodes: np.ndarray | list[float],
    y_nodes: np.ndarray | list[float],
    x_eval: np.ndarray | list[float] | float,
) -> np.ndarray | float:
    """
    Mengevaluasi Polinomial Beda Terbagi Newton derajat n pada titik x_eval
    menggunakan skema bersarang (Horner's method) agar lebih stabil dan efisien.

    P_n(x) = c_0 + (x - x_0)(c_1 + (x - x_1)(c_2 + ... ))
    """
    x, y = _validate_nodes(np.asarray(x_nodes), np.asarray(y_nodes))
    coeffs, _ = newton_divided_diff_table(x, y)

    is_scalar = np.isscalar(x_eval)
    x_arr = np.atleast_1d(np.asarray(x_eval, dtype=np.float64))

    n = len(coeffs) - 1
    result = np.full_like(x_arr, coeffs[n], dtype=np.float64)

    for k in range(n - 1, -1, -1):
        result = result * (x_arr - x[k]) + coeffs[k]

    return float(result[0]) if is_scalar else result
