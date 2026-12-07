"""
Modul Pembuat Goresan Sintetis dan Deteksi Masking Goresan (From Scratch).

Mendukung:
1. Pembuatan goresan buatan (synthetic scratch) untuk eksperimen terukur (ground-truth tersedia).
2. Deteksi piksel rusak otomatis pada citra arsip tergores (intensitas ekstrem 0 atau 255).
"""

from __future__ import annotations

import numpy as np


def generate_synthetic_scratch(
    image: np.ndarray,
    scratches: list[dict] | None = None,
    scratch_value: int = 255,
) -> tuple[np.ndarray, np.ndarray]:
    """
    Menambahkan goresan buatan pada citra untuk pengujian terukur.

    Args:
        image: Citra asli (2D grayscale atau 3D RGB, uint8/float).
        scratches: Daftar spesifikasi goresan, contoh:
            [{"orientation": "vertical", "pos": 120, "width": 5, "start": 20, "end": 220}]
            Jika None, dibuat 2 goresan vertikal default selebar 5 dan 7 piksel.
        scratch_value: Nilai intensitas goresan (0 = hitam, 255 = putih).

    Returns:
        (scratched_image, mask): Citra tergores (uint8) dan mask boolean (True = rusak).
    """
    scratched = np.array(image, dtype=np.uint8, copy=True)
    h, w = scratched.shape[:2]
    mask = np.zeros((h, w), dtype=bool)

    if scratches is None:
        scratches = [
            {"orientation": "vertical", "pos": w // 3, "width": 5, "start": int(h * 0.1), "end": int(h * 0.9)},
            {"orientation": "vertical", "pos": (2 * w) // 3, "width": 7, "start": int(h * 0.15), "end": int(h * 0.85)},
        ]

    for spec in scratches:
        orientation = spec.get("orientation", "vertical")
        pos = int(spec["pos"])
        width = int(spec.get("width", 5))
        half_w = width // 2

        if orientation == "vertical":
            y0 = max(0, int(spec.get("start", 0)))
            y1 = min(h, int(spec.get("end", h)))
            x0 = max(0, pos - half_w)
            x1 = min(w, x0 + width)
            mask[y0:y1, x0:x1] = True
        elif orientation == "horizontal":
            x0 = max(0, int(spec.get("start", 0)))
            x1 = min(w, int(spec.get("end", w)))
            y0 = max(0, pos - half_w)
            y1 = min(h, y0 + width)
            mask[y0:y1, x0:x1] = True
        else:
            raise ValueError(f"Orientasi tidak dikenal: {orientation}")

    if scratched.ndim == 2:
        scratched[mask] = scratch_value
    else:
        scratched[mask, :] = scratch_value

    return scratched, mask


def detect_scratch_mask(
    image: np.ndarray,
    low_thresh: int = 3,
    high_thresh: int = 252,
    detect_white: bool = True,
    detect_black: bool = False,
) -> np.ndarray:
    """
    Mendeteksi piksel goresan pada citra berdasarkan nilai intensitas ekstrem.

    Pada foto arsip, goresan fisik umumnya muncul sebagai garis putih terang
    (intensitas mendekati 255) atau garis hitam permanen (mendekati 0).
    """
    arr = np.asarray(image, dtype=np.float64)
    if arr.ndim == 3:
        # Gunakan intensitas rata-rata kanal warna untuk deteksi
        gray = arr.mean(axis=2)
    else:
        gray = arr

    mask = np.zeros(gray.shape, dtype=bool)
    if detect_white:
        mask |= gray >= high_thresh
    if detect_black:
        mask |= gray <= low_thresh

    return mask
