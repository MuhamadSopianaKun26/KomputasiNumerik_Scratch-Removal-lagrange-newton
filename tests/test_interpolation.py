"""
Unit Tests untuk Modul Komputasi Numerik Topik 06 (From Scratch).

Menjalankan verifikasi:
1. Akurasi Polinomial Lagrange dan Newton pada fungsi polinomial eksak.
2. Kesetaraan matematis hasil Lagrange dan Newton pada simpul yang sama.
3. Validasi tabel beda terbagi Newton.
4. Rekonstruksi 1D inpainting dan metrik galat.
"""

from __future__ import annotations

import os
import sys
import unittest

import numpy as np

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.inpainting import reconstruct_1d_signal, restore_image, select_valid_neighbors
from src.interpolation import (
    lagrange_interpolate,
    newton_divided_diff_table,
    newton_interpolate,
)
from src.metrics import compute_mse, compute_psnr, compute_rmse
from src.scratch_detector import detect_scratch_mask, generate_synthetic_scratch


class TestInterpolationAndInpainting(unittest.TestCase):
    def test_exact_quadratic_polynomial(self) -> None:
        # f(x) = 2x^2 - 3x + 5 -> interpolasi derajat 2 harus eksak
        x_nodes = np.array([0.0, 2.0, 5.0])
        y_nodes = 2.0 * x_nodes ** 2 - 3.0 * x_nodes + 5.0

        x_eval = np.array([1.0, 3.0, 4.0])
        expected = 2.0 * x_eval ** 2 - 3.0 * x_eval + 5.0

        y_lag = lagrange_interpolate(x_nodes, y_nodes, x_eval)
        y_newt = newton_interpolate(x_nodes, y_nodes, x_eval)

        np.testing.assert_allclose(y_lag, expected, atol=1e-10)
        np.testing.assert_allclose(y_newt, expected, atol=1e-10)

    def test_lagrange_equals_newton_degree_5(self) -> None:
        x_nodes = np.array([10.0, 11.0, 12.0, 18.0, 19.0, 20.0])
        y_nodes = np.array([45.0, 52.0, 61.0, 140.0, 155.0, 168.0])
        x_eval = np.array([13.0, 14.0, 15.0, 16.0, 17.0])

        y_lag = lagrange_interpolate(x_nodes, y_nodes, x_eval)
        y_newt = newton_interpolate(x_nodes, y_nodes, x_eval)
        np.testing.assert_allclose(y_lag, y_newt, atol=1e-8)

    def test_newton_divided_diff_coefficients(self) -> None:
        # Untuk f(x) = x^3, beda terbagi orde-3 harus konstan = 1.0
        x_nodes = np.array([0.0, 1.0, 2.0, 4.0])
        y_nodes = x_nodes ** 3
        coeffs, _ = newton_divided_diff_table(x_nodes, y_nodes)
        self.assertAlmostEqual(coeffs[3], 1.0, places=10)

    def test_neighbor_selection_near_border(self) -> None:
        mask = np.zeros(10, dtype=bool)
        mask[1:4] = True  # gap di indeks 1, 2, 3 (sisi kiri cuma ada indeks 0)
        neighbors = select_valid_neighbors(mask, gap_start=1, gap_end=3, degree=3)
        self.assertEqual(len(neighbors), 4)
        self.assertTrue(np.all(~mask[neighbors]))
        self.assertIn(0, neighbors)

    def test_1d_linear_signal_reconstruction(self) -> None:
        # Sinyal linier sempurna I(x) = 10 + 5x
        x = np.arange(20, dtype=np.float64)
        signal = 10.0 + 5.0 * x
        mask = np.zeros(20, dtype=bool)
        mask[8:12] = True

        corrupted = signal.copy()
        corrupted[mask] = 255.0

        rec = reconstruct_1d_signal(corrupted, mask, method="newton", degree=1)
        np.testing.assert_allclose(rec, signal, atol=1e-10)

    def test_image_restore_and_metrics(self) -> None:
        # Buat citra gradasi linier horizontal 32x32
        row = np.linspace(20, 220, 32, dtype=np.uint8)
        img = np.tile(row, (32, 1))
        scratched, mask = generate_synthetic_scratch(
            img,
            scratches=[{"orientation": "vertical", "pos": 16, "width": 4, "start": 4, "end": 28}],
            scratch_value=255,
        )
        detected = detect_scratch_mask(scratched, high_thresh=252, detect_white=True)
        self.assertTrue(np.all(detected[mask]))

        restored = restore_image(scratched, mask, method="newton", degree=1, axis="horizontal")
        mse = compute_mse(img, restored, mask=mask)
        rmse = compute_rmse(img, restored, mask=mask)
        psnr = compute_psnr(img, restored, mask=mask)

        self.assertLess(mse, 1.0)
        self.assertLess(rmse, 1.0)
        self.assertGreater(psnr, 45.0)


if __name__ == "__main__":
    unittest.main()
