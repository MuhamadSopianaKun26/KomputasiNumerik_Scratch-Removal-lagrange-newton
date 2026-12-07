"""
Script Demo CLI untuk Presentasi Langsung Tugas Besar Komputasi Numerik.

Contoh penggunaan:
    python scripts/demo_cli.py --input data/raw/potret_geometris.png --method newton --degree 3 --width 5
    python scripts/demo_cli.py --input data/scratched/foto_arsip_tergores.png --auto-detect --method lagrange --degree 3
"""

from __future__ import annotations

import argparse
import os
import sys
import time

import numpy as np
from PIL import Image

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.inpainting import restore_image
from src.metrics import evaluate_all
from src.scratch_detector import detect_scratch_mask, generate_synthetic_scratch


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Demo CLI Image Scratch Removal (Lagrange & Newton Divided Difference)"
    )
    parser.add_argument("--input", required=True, help="Path citra input (.png / .jpg)")
    parser.add_argument("--method", choices=["lagrange", "newton"], default="newton", help="Metode interpolasi")
    parser.add_argument("--degree", type=int, default=3, help="Derajat polinomial n (default: 3)")
    parser.add_argument("--width", type=int, default=5, help="Lebar goresan sintetis dalam piksel (default: 5)")
    parser.add_argument(
        "--auto-detect",
        action="store_true",
        help="Deteksi goresan otomatis (untuk citra yang sudah tergores, tanpa goresan sintetis)",
    )
    parser.add_argument("--output", default=None, help="Path output citra hasil restorasi")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    img = np.array(Image.open(args.input))

    if args.auto_detect:
        scratched = img
        mask = detect_scratch_mask(scratched, high_thresh=252, detect_white=True, detect_black=False)
        has_gt = False
    else:
        h, w = img.shape[:2]
        scratches = [
            {"orientation": "vertical", "pos": w // 2, "width": args.width, "start": int(h * 0.1), "end": int(h * 0.9)}
        ]
        scratched, mask = generate_synthetic_scratch(img, scratches=scratches, scratch_value=255)
        has_gt = True

    t0 = time.perf_counter()
    restored = restore_image(scratched, mask, method=args.method, degree=args.degree, axis="horizontal")
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    out_path = args.output
    if out_path is None:
        base_name = os.path.splitext(os.path.basename(args.input))[0]
        out_dir = os.path.join(PROJECT_ROOT, "results", "restored")
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, f"demo_{base_name}_{args.method}_n{args.degree}.png")

    Image.fromarray(restored).save(out_path)

    print("=== Hasil Demo Scratch Removal ===")
    print(f"Input         : {args.input}")
    print(f"Metode        : {args.method.upper()} (Derajat n = {args.degree})")
    print(f"Piksel Rusak  : {int(np.sum(mask))} piksel")
    print(f"Waktu Proses  : {elapsed_ms:.2f} ms")
    print(f"Output File   : {out_path}")

    if has_gt:
        metrics = evaluate_all(img, restored, mask=mask)
        print(f"MSE (Goresan) : {metrics['mse']:.4f}")
        print(f"RMSE (Goresan): {metrics['rmse']:.4f}")
        print(f"PSNR (Goresan): {metrics['psnr_db']:.2f} dB")


if __name__ == "__main__":
    main()
