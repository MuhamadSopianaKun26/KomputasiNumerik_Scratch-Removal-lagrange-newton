"""
Script Pembuat Citra Uji Standar untuk Eksperimen Topik 06 (Scratch Removal).

Menghasilkan citra uji di data/raw/ dan citra arsip tergores di data/scratched/
jika pengguna belum menyediakan foto pribadi. Pengguna juga dapat menambahkan
foto wajah/pemandangan (.png/.jpg) ke folder data/raw/.
"""

from __future__ import annotations

import os
import sys

import numpy as np
from PIL import Image

# Pastikan root proyek ada di sys.path
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.scratch_detector import generate_synthetic_scratch


def create_landscape_image(size: int = 256) -> np.ndarray:
    """Membuat citra pemandangan sintetis RGB (langit, matahari, gunung, danau)."""
    y, x = np.mgrid[0:size, 0:size].astype(np.float64)
    img = np.zeros((size, size, 3), dtype=np.float64)

    # Gradasi langit biru ke jingga lembut
    sky_mask = y < size * 0.62
    t = y / (size * 0.62)
    img[:, :, 0] = 60 + 160 * t
    img[:, :, 1] = 120 + 80 * t
    img[:, :, 2] = 220 - 60 * t

    # Matahari dengan glow radial halus
    sun_x, sun_y = size * 0.72, size * 0.25
    dist_sun = np.sqrt((x - sun_x) ** 2 + (y - sun_y) ** 2)
    glow = np.exp(-(dist_sun ** 2) / (2 * (size * 0.09) ** 2))
    img[:, :, 0] += 90 * glow
    img[:, :, 1] += 70 * glow
    img[:, :, 2] += 20 * glow

    # Siluet pegunungan berlapis (kurva sinusoidal halus)
    ridge1 = size * 0.48 - 28 * np.sin(x * 0.032) - 14 * np.cos(x * 0.07)
    mtn1 = (y >= ridge1) & sky_mask
    img[mtn1, 0] = 55 + 0.15 * (y[mtn1] - ridge1[mtn1])
    img[mtn1, 1] = 75 + 0.12 * (y[mtn1] - ridge1[mtn1])
    img[mtn1, 2] = 95 + 0.10 * (y[mtn1] - ridge1[mtn1])

    ridge2 = size * 0.55 - 18 * np.cos(x * 0.045 + 1.0)
    mtn2 = (y >= ridge2) & sky_mask
    img[mtn2, 0] = 35
    img[mtn2, 1] = 58
    img[mtn2, 2] = 65

    # Permukaan danau dengan refleksi riak air halus
    water = ~sky_mask
    ty = (y - size * 0.62) / (size * 0.38)
    ripple = 8.0 * np.sin(y * 0.35 + 0.04 * x)
    img[water, 0] = 45 + 75 * (1 - ty[water]) + ripple[water]
    img[water, 1] = 95 + 60 * (1 - ty[water]) + ripple[water]
    img[water, 2] = 140 + 40 * (1 - ty[water]) + ripple[water]

    return np.clip(np.rint(img), 0, 255).astype(np.uint8)


def create_portrait_phantom(size: int = 256) -> np.ndarray:
    """Membuat citra grayscale bergradasi halus menyerupai potret/phantom."""
    y, x = np.mgrid[0:size, 0:size].astype(np.float64)
    cx, cy = size / 2.0, size / 2.0

    # Latar belakang gradasi radial lembut
    bg = 50.0 + 70.0 * np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * (size * 0.45) ** 2))
    img = bg.copy()

    # Bentuk kepala oval dengan pencahayaan 3D halus (Lambertian-like)
    nx = (x - cx) / (size * 0.24)
    ny = (y - (cy - size * 0.03)) / (size * 0.30)
    head_r2 = nx ** 2 + ny ** 2
    head_mask = head_r2 <= 1.0
    nz = np.sqrt(np.maximum(0.0, 1.0 - head_r2))
    light = np.clip(0.35 * (-nx) + 0.35 * (-ny) + 0.85 * nz, 0.1, 1.0)
    img[head_mask] = 110.0 + 115.0 * light[head_mask]

    # Bahu
    sx = (x - cx) / (size * 0.40)
    sy = (y - (cy + size * 0.42)) / (size * 0.24)
    shoulder_mask = (sx ** 2 + sy ** 2 <= 1.0) & (~head_mask)
    img[shoulder_mask] = 75.0 + 35.0 * np.cos(sx[shoulder_mask] * 1.4)

    # Fitur mata halus
    for eye_dx in (-size * 0.085, size * 0.085):
        ex = (x - (cx + eye_dx)) / (size * 0.032)
        ey = (y - (cy - size * 0.06)) / (size * 0.020)
        eye_mask = ex ** 2 + ey ** 2 <= 1.0
        img[eye_mask] = 45.0 + 25.0 * (ex[eye_mask] ** 2 + ey[eye_mask] ** 2)

    return np.clip(np.rint(img), 0, 255).astype(np.uint8)


def create_archive_scratched(base_gray: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Membuat simulasi foto arsip tua bertekstur dengan beberapa goresan fisik."""
    rng = np.random.default_rng(42)
    h, w = base_gray.shape
    noise = rng.normal(0.0, 4.0, size=(h, w))
    aged = np.clip(base_gray.astype(np.float64) * 0.92 + 12.0 + noise, 0, 255).astype(np.uint8)

    scratches = [
        {"orientation": "vertical", "pos": int(w * 0.28), "width": 3, "start": 10, "end": h - 15},
        {"orientation": "vertical", "pos": int(w * 0.52), "width": 5, "start": 25, "end": h - 20},
        {"orientation": "vertical", "pos": int(w * 0.74), "width": 8, "start": 15, "end": h - 10},
    ]
    return generate_synthetic_scratch(aged, scratches=scratches, scratch_value=255)


def main() -> None:
    raw_dir = os.path.join(PROJECT_ROOT, "data", "raw")
    scratched_dir = os.path.join(PROJECT_ROOT, "data", "scratched")
    os.makedirs(raw_dir, exist_ok=True)
    os.makedirs(scratched_dir, exist_ok=True)

    landscape = create_landscape_image(256)
    Image.fromarray(landscape).save(os.path.join(raw_dir, "pemandangan_sintetis.png"))

    portrait = create_portrait_phantom(256)
    Image.fromarray(portrait, mode="L").save(os.path.join(raw_dir, "potret_geometris.png"))

    archive_scratched, archive_mask = create_archive_scratched(portrait)
    Image.fromarray(archive_scratched, mode="L").save(os.path.join(scratched_dir, "foto_arsip_tergores.png"))
    Image.fromarray((archive_mask.astype(np.uint8) * 255), mode="L").save(
        os.path.join(scratched_dir, "foto_arsip_mask.png")
    )

    print("Citra uji standar berhasil dibuat:")
    print(f" - {os.path.join(raw_dir, 'pemandangan_sintetis.png')}")
    print(f" - {os.path.join(raw_dir, 'potret_geometris.png')}")
    print(f" - {os.path.join(scratched_dir, 'foto_arsip_tergores.png')}")


if __name__ == "__main__":
    main()
