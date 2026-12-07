"""
Modul Rekonstruksi Citra Tergores (1D Inpainting From Scratch).

Memodelkan area goresan pada setiap baris (atau kolom) sebagai gap 1D yang
diisi kembali menggunakan Polinomial Lagrange atau Beda Terbagi Newton.
"""

from __future__ import annotations

import numpy as np

from src.interpolation import lagrange_interpolate, newton_interpolate


def find_contiguous_gaps(mask_1d: np.ndarray) -> list[tuple[int, int]]:
    """
    Menemukan seluruh segmen goresan yang bersebelahan pada array 1D.

    Returns:
        Daftar tuple (start_idx, end_idx) inklusif untuk setiap segmen True.
    """
    gaps: list[tuple[int, int]] = []
    n = len(mask_1d)
    i = 0

    while i < n:
        if mask_1d[i]:
            start = i
            while i + 1 < n and mask_1d[i + 1]:
                i += 1
            gaps.append((start, i))
        i += 1

    return gaps


def select_valid_neighbors(
    mask_1d: np.ndarray,
    gap_start: int,
    gap_end: int,
    degree: int,
) -> np.ndarray:
    """
    Memilih (degree + 1) koordinat piksel sehat terdekat di kiri dan kanan goresan.

    Pembagian dilakukan seimbang antara sisi kiri dan kanan agar simpul
    mengapit area interpolasi (menghindari ekstrapolasi sepihak jika memungkinkan).
    """
    num_nodes = degree + 1
    n = len(mask_1d)

    left_needed = (num_nodes + 1) // 2
    right_needed = num_nodes - left_needed

    left_candidates: list[int] = []
    idx = gap_start - 1
    while idx >= 0 and len(left_candidates) < num_nodes:
        if not mask_1d[idx]:
            left_candidates.append(idx)
        idx -= 1

    right_candidates: list[int] = []
    idx = gap_end + 1
    while idx < n and len(right_candidates) < num_nodes:
        if not mask_1d[idx]:
            right_candidates.append(idx)
        idx += 1

    # Ambil seimbang, lalu pinjam dari sisi lawan jika salah satu sisi di tepi citra
    left_take = min(len(left_candidates), left_needed)
    right_take = min(len(right_candidates), right_needed)

    remaining = num_nodes - (left_take + right_take)
    if remaining > 0 and len(left_candidates) > left_take:
        extra = min(remaining, len(left_candidates) - left_take)
        left_take += extra
        remaining -= extra
    if remaining > 0 and len(right_candidates) > right_take:
        extra = min(remaining, len(right_candidates) - right_take)
        right_take += extra

    selected = sorted(left_candidates[:left_take]) + sorted(right_candidates[:right_take])
    return np.asarray(selected, dtype=np.int64)


def reconstruct_1d_signal(
    signal_1d: np.ndarray,
    mask_1d: np.ndarray,
    method: str = "newton",
    degree: int = 3,
    clip_range: tuple[float, float] | None = (0.0, 255.0),
) -> np.ndarray:
    """
    Merekonstruksi satu baris/kolom sinyal 1D pada posisi mask_1d == True.
    """
    reconstructed = np.array(signal_1d, dtype=np.float64, copy=True)
    gaps = find_contiguous_gaps(mask_1d)

    if not gaps:
        return reconstructed

    interpolator = _get_interpolator(method)

    for gap_start, gap_end in gaps:
        x_nodes = select_valid_neighbors(mask_1d, gap_start, gap_end, degree)
        if len(x_nodes) < 2:
            continue

        y_nodes = reconstructed[x_nodes]
        x_eval = np.arange(gap_start, gap_end + 1, dtype=np.float64)
        y_eval = interpolator(x_nodes.astype(np.float64), y_nodes, x_eval)

        if clip_range is not None:
            y_eval = np.clip(y_eval, clip_range[0], clip_range[1])

        reconstructed[gap_start : gap_end + 1] = y_eval

    return reconstructed


def _get_interpolator(method: str):
    key = method.strip().lower()
    if key == "lagrange":
        return lagrange_interpolate
    if key == "newton":
        return newton_interpolate
    raise ValueError(f"Metode interpolasi tidak dikenal: '{method}'. Gunakan 'lagrange' atau 'newton'.")


def restore_image(
    image: np.ndarray,
    mask: np.ndarray,
    method: str = "newton",
    degree: int = 3,
    axis: str = "horizontal",
) -> np.ndarray:
    """
    Merestorasi citra 2D (grayscale) atau 3D (RGB) yang memiliki goresan.

    Args:
        image: Citra tergores.
        mask: Mask boolean (True = piksel rusak).
        method: 'lagrange' atau 'newton'.
        degree: Derajat polinomial interpolasi (n). Menggunakan n+1 titik simpul.
        axis: 'horizontal' (interpolasi per baris, cocok untuk goresan vertikal)
              atau 'vertical' (interpolasi per kolom, cocok untuk goresan horizontal).

    Returns:
        Citra hasil restorasi (uint8).
    """
    arr = np.asarray(image, dtype=np.float64)
    if arr.shape[:2] != mask.shape:
        raise ValueError("Dimensi spasial image dan mask harus sama.")

    is_color = arr.ndim == 3
    channels = arr.shape[2] if is_color else 1
    work = arr if is_color else arr[:, :, np.newaxis]
    out = np.array(work, dtype=np.float64, copy=True)

    height, width = mask.shape

    if axis == "horizontal":
        for y in range(height):
            if not np.any(mask[y, :]):
                continue
            for c in range(channels):
                out[y, :, c] = reconstruct_1d_signal(work[y, :, c], mask[y, :], method=method, degree=degree)
    elif axis == "vertical":
        for x in range(width):
            if not np.any(mask[:, x]):
                continue
            for c in range(channels):
                out[:, x, c] = reconstruct_1d_signal(work[:, x, c], mask[:, x], method=method, degree=degree)
    else:
        raise ValueError("axis harus 'horizontal' atau 'vertical'.")

    restored = np.rint(np.clip(out, 0.0, 255.0)).astype(np.uint8)
    return restored if is_color else restored[:, :, 0]
