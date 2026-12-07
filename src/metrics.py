"""
Modul Evaluasi Galat Kuantitatif Citra (From Scratch).

Menghitung metrik MSE, RMSE, MAE, PSNR, dan Galat Relatif L2 baik untuk
keseluruhan citra maupun terfokus pada area goresan (mask).
"""

from __future__ import annotations

import math
import numpy as np


def _extract_target_pixels(
    original: np.ndarray,
    restored: np.ndarray,
    mask: np.ndarray | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    orig = np.asarray(original, dtype=np.float64)
    rest = np.asarray(restored, dtype=np.float64)

    if orig.shape != rest.shape:
        raise ValueError("Dimensi citra original dan restored harus sama.")

    if mask is None:
        return orig.ravel(), rest.ravel()

    if orig.ndim == 2:
        return orig[mask], rest[mask]
    return orig[mask, :].ravel(), rest[mask, :].ravel()


def compute_mse(
    original: np.ndarray,
    restored: np.ndarray,
    mask: np.ndarray | None = None,
) -> float:
    """Menghitung Mean Squared Error (MSE)."""
    orig_vals, rest_vals = _extract_target_pixels(original, restored, mask)
    if len(orig_vals) == 0:
        return 0.0
    diff = orig_vals - rest_vals
    return float(np.mean(diff * diff))


def compute_rmse(
    original: np.ndarray,
    restored: np.ndarray,
    mask: np.ndarray | None = None,
) -> float:
    """Menghitung Root Mean Squared Error (RMSE)."""
    return math.sqrt(compute_mse(original, restored, mask))


def compute_mae(
    original: np.ndarray,
    restored: np.ndarray,
    mask: np.ndarray | None = None,
) -> float:
    """Menghitung Mean Absolute Error (MAE)."""
    orig_vals, rest_vals = _extract_target_pixels(original, restored, mask)
    if len(orig_vals) == 0:
        return 0.0
    return float(np.mean(np.abs(orig_vals - rest_vals)))


def compute_psnr(
    original: np.ndarray,
    restored: np.ndarray,
    mask: np.ndarray | None = None,
    max_pixel: float = 255.0,
) -> float:
    """Menghitung Peak Signal-to-Noise Ratio (PSNR) dalam satuan dB."""
    mse = compute_mse(original, restored, mask)
    if mse == 0.0:
        return float("inf")
    return 10.0 * math.log10((max_pixel * max_pixel) / mse)


def compute_relative_error(
    original: np.ndarray,
    restored: np.ndarray,
    mask: np.ndarray | None = None,
) -> float:
    """Menghitung galat relatif L2: ||restored - original||_2 / ||original||_2."""
    orig_vals, rest_vals = _extract_target_pixels(original, restored, mask)
    norm_orig = float(np.linalg.norm(orig_vals))
    if norm_orig == 0.0:
        return 0.0
    return float(np.linalg.norm(rest_vals - orig_vals) / norm_orig)


def evaluate_all(
    original: np.ndarray,
    restored: np.ndarray,
    mask: np.ndarray | None = None,
) -> dict[str, float]:
    """Mengembalikan ringkasan seluruh metrik galat dalam satu dictionary."""
    return {
        "mse": compute_mse(original, restored, mask),
        "rmse": compute_rmse(original, restored, mask),
        "mae": compute_mae(original, restored, mask),
        "psnr_db": compute_psnr(original, restored, mask),
        "rel_error": compute_relative_error(original, restored, mask),
    }
