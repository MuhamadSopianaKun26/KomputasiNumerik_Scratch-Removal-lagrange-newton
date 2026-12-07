"""
Script Eksperimen Utama Topik 06: Image Scratch Removal (Lagrange vs Newton).

Menjalankan:
1. Pembuatan goresan sintetis pada citra uji (lebar 5 piksel).
2. Restorasi citra menggunakan Polinomial Lagrange dan Beda Terbagi Newton
   untuk variasi derajat n in {1, 2, 3, 5, 8, 12}.
3. Perhitungan metrik galat (MSE, RMSE, MAE, PSNR, RelError) pada area goresan
   dan waktu eksekusi.
4. Penyimpanan tabel hasil (CSV & JSON) dan grafik visualisasi 300 DPI.
"""

from __future__ import annotations

import csv
import json
import os
import sys
import time

import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.inpainting import reconstruct_1d_signal, restore_image, select_valid_neighbors
from src.metrics import evaluate_all
from src.scratch_detector import detect_scratch_mask, generate_synthetic_scratch


DEGREES = [1, 2, 3, 5, 8, 12]
METHODS = ["lagrange", "newton"]


def run_benchmark(
    original: np.ndarray,
    scratched: np.ndarray,
    mask: np.ndarray,
    dataset_name: str,
) -> tuple[list[dict], dict[tuple[str, int], np.ndarray]]:
    """Menjalankan seluruh kombinasi metode dan derajat polinomial."""
    records: list[dict] = []
    restored_images: dict[tuple[str, int], np.ndarray] = {}

    for method in METHODS:
        for deg in DEGREES:
            t0 = time.perf_counter()
            restored = restore_image(scratched, mask, method=method, degree=deg, axis="horizontal")
            elapsed_ms = (time.perf_counter() - t0) * 1000.0

            metrics_mask = evaluate_all(original, restored, mask=mask)
            metrics_full = evaluate_all(original, restored, mask=None)

            restored_images[(method, deg)] = restored
            records.append(
                {
                    "dataset": dataset_name,
                    "method": method,
                    "degree": deg,
                    "num_nodes": deg + 1,
                    "mse_scratch": round(metrics_mask["mse"], 4),
                    "rmse_scratch": round(metrics_mask["rmse"], 4),
                    "mae_scratch": round(metrics_mask["mae"], 4),
                    "psnr_scratch_db": round(metrics_mask["psnr_db"], 4),
                    "rel_error_scratch": round(metrics_mask["rel_error"], 6),
                    "mse_full": round(metrics_full["mse"], 4),
                    "psnr_full_db": round(metrics_full["psnr_db"], 4),
                    "time_ms": round(elapsed_ms, 2),
                }
            )

    return records, restored_images


def plot_1d_intensity_profile(
    original_gray: np.ndarray,
    scratched_gray: np.ndarray,
    mask: np.ndarray,
    row_idx: int,
    out_path: str,
) -> None:
    """Membuat plot kurva intensitas 1D untuk mendemonstrasikan Fenomena Runge."""
    orig_row = original_gray[row_idx, :].astype(np.float64)
    scratched_row = scratched_gray[row_idx, :].astype(np.float64)
    mask_row = mask[row_idx, :]

    gap_indices = np.where(mask_row)[0]
    if len(gap_indices) == 0:
        return
    g_start, g_end = int(gap_indices[0]), int(gap_indices[-1])
    x_min = max(0, g_start - 12)
    x_max = min(len(orig_row) - 1, g_end + 12)
    x_window = np.arange(x_min, x_max + 1)

    fig, axes = plt.subplots(2, 3, figsize=(15, 8.5), sharex=True, sharey=True)
    axes = axes.ravel()

    for idx, deg in enumerate(DEGREES):
        ax = axes[idx]
        rec_newton = reconstruct_1d_signal(
            scratched_row, mask_row, method="newton", degree=deg, clip_range=None
        )
        nodes = select_valid_neighbors(mask_row, g_start, g_end, deg)

        ax.axvspan(g_start - 0.5, g_end + 0.5, color="#ffcccc", alpha=0.45, label="Area Goresan")
        ax.plot(x_window, orig_row[x_window], "k--", linewidth=1.8, label="Asli (Ground Truth)")
        ax.plot(
            x_window,
            rec_newton[x_window],
            color="#0066cc",
            linewidth=2.0,
            marker="o",
            markersize=3.5,
            label=f"Interpolasi (n={deg})",
        )
        ax.scatter(nodes, orig_row[nodes], color="#d62728", zorder=5, s=30, label="Simpul Tetangga")

        ax.set_title(f"Derajat Polinomial n = {deg} ({deg + 1} simpul)", fontsize=11, fontweight="bold")
        ax.grid(True, linestyle=":", alpha=0.6)
        if idx % 3 == 0:
            ax.set_ylabel("Intensitas Piksel")
        if idx >= 3:
            ax.set_xlabel("Koordinat Kolom (x)")
        if idx == 0:
            ax.legend(fontsize=8, loc="best")

    y_vals = orig_row[x_window]
    pad = max(30.0, (y_vals.max() - y_vals.min()) * 0.45)
    axes[0].set_ylim(max(-40, y_vals.min() - pad), min(310, y_vals.max() + pad))

    fig.suptitle(
        f"Analisis Profil Intensitas 1D (Baris y={row_idx}) & Fenomena Runge pada Derajat Tinggi",
        fontsize=13,
        fontweight="bold",
    )
    plt.tight_layout(rect=[0, 0, 1, 0.95])
    plt.savefig(out_path, dpi=300)
    plt.close(fig)


def plot_restoration_grid(
    original: np.ndarray,
    scratched: np.ndarray,
    restored_images: dict[tuple[str, int], np.ndarray],
    method: str,
    out_path: str,
) -> None:
    """Membuat grid visual perbandingan citra asli, tergores, dan hasil restorasi."""
    fig, axes = plt.subplots(2, 4, figsize=(16, 8))
    axes = axes.ravel()
    cmap = "gray" if original.ndim == 2 else None

    panels = [("Citra Asli", original), ("Citra Tergores", scratched)]
    for deg in DEGREES:
        panels.append((f"{method.title()} (n = {deg})", restored_images[(method, deg)]))

    for ax, (title, img) in zip(axes, panels):
        ax.imshow(img, cmap=cmap)
        ax.set_title(title, fontsize=11, fontweight="bold")
        ax.axis("off")

    fig.suptitle(
        f"Perbandingan Visual Restorasi Citra Metode {method.title()} Berdasarkan Derajat Polinomial",
        fontsize=13,
        fontweight="bold",
    )
    plt.tight_layout(rect=[0, 0, 1, 0.95])
    plt.savefig(out_path, dpi=300)
    plt.close(fig)


def plot_error_and_time(records: list[dict], dataset_name: str, out_dir: str) -> None:
    """Membuat grafik perbandingan MSE, PSNR, dan waktu eksekusi Lagrange vs Newton."""
    subset = [r for r in records if r["dataset"] == dataset_name]
    lag = [r for r in subset if r["method"] == "lagrange"]
    newt = [r for r in subset if r["method"] == "newton"]

    degs = [r["degree"] for r in lag]

    # 1. MSE dan PSNR
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))

    ax1.plot(degs, [r["mse_scratch"] for r in lag], "o-", linewidth=2, label="Lagrange")
    ax1.plot(degs, [r["mse_scratch"] for r in newt], "s--", linewidth=2, label="Newton Divided Diff")
    ax1.set_title("MSE Area Goresan vs Derajat Polinomial", fontweight="bold")
    ax1.set_xlabel("Derajat Polinomial (n)")
    ax1.set_ylabel("MSE (Lebih kecil lebih baik)")
    ax1.set_xticks(degs)
    ax1.grid(True, linestyle=":", alpha=0.6)
    ax1.legend()

    ax2.plot(degs, [r["psnr_scratch_db"] for r in lag], "o-", linewidth=2, label="Lagrange")
    ax2.plot(degs, [r["psnr_scratch_db"] for r in newt], "s--", linewidth=2, label="Newton Divided Diff")
    ax2.set_title("PSNR Area Goresan vs Derajat Polinomial", fontweight="bold")
    ax2.set_xlabel("Derajat Polinomial (n)")
    ax2.set_ylabel("PSNR (dB, Lebih besar lebih baik)")
    ax2.set_xticks(degs)
    ax2.grid(True, linestyle=":", alpha=0.6)
    ax2.legend()

    fig.suptitle(f"Evaluasi Kuantitatif Akurasi Rekonstruksi ({dataset_name})", fontsize=13, fontweight="bold")
    plt.tight_layout(rect=[0, 0, 1, 0.93])
    plt.savefig(os.path.join(out_dir, f"03_mse_psnr_{dataset_name}.png"), dpi=300)
    plt.close(fig)

    # 2. Waktu Komputasi
    fig, ax = plt.subplots(figsize=(8, 4.8))
    x_pos = np.arange(len(degs))
    width = 0.36
    ax.bar(x_pos - width / 2, [r["time_ms"] for r in lag], width, label="Lagrange")
    ax.bar(x_pos + width / 2, [r["time_ms"] for r in newt], width, label="Newton Divided Diff")
    ax.set_title(f"Perbandingan Waktu Komputasi ({dataset_name})", fontweight="bold")
    ax.set_xlabel("Derajat Polinomial (n)")
    ax.set_ylabel("Waktu Eksekusi (ms)")
    ax.set_xticks(x_pos)
    ax.set_xticklabels([str(d) for d in degs])
    ax.grid(True, axis="y", linestyle=":", alpha=0.6)
    ax.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, f"04_waktu_komputasi_{dataset_name}.png"), dpi=300)
    plt.close(fig)


def plot_archive_restoration(archive_path: str, out_restored_dir: str, out_plot_dir: str) -> None:
    """Menguji restorasi pada foto arsip tergores menggunakan deteksi mask otomatis."""
    archive_img = np.array(Image.open(archive_path).convert("L"))
    auto_mask = detect_scratch_mask(archive_img, high_thresh=252, detect_white=True, detect_black=False)

    restored_lag = restore_image(archive_img, auto_mask, method="lagrange", degree=3, axis="horizontal")
    restored_newt = restore_image(archive_img, auto_mask, method="newton", degree=3, axis="horizontal")

    Image.fromarray(restored_newt, mode="L").save(os.path.join(out_restored_dir, "foto_arsip_restored_n3.png"))

    fig, axes = plt.subplots(1, 4, figsize=(16, 4.5))
    titles = ["Foto Arsip Tergores", "Mask Terdeteksi", "Restorasi Lagrange (n=3)", "Restorasi Newton (n=3)"]
    imgs = [archive_img, auto_mask.astype(np.uint8) * 255, restored_lag, restored_newt]

    for ax, title, im in zip(axes, titles, imgs):
        ax.imshow(im, cmap="gray")
        ax.set_title(title, fontweight="bold")
        ax.axis("off")

    fig.suptitle("Restorasi Foto Arsip Tergores dengan Deteksi Mask Otomatis", fontsize=13, fontweight="bold")
    plt.tight_layout(rect=[0, 0, 1, 0.92])
    plt.savefig(os.path.join(out_plot_dir, "05_restorasi_foto_arsip.png"), dpi=300)
    plt.close(fig)


def main() -> None:
    raw_dir = os.path.join(PROJECT_ROOT, "data", "raw")
    scratched_dir = os.path.join(PROJECT_ROOT, "data", "scratched")
    restored_dir = os.path.join(PROJECT_ROOT, "results", "restored")
    plots_dir = os.path.join(PROJECT_ROOT, "results", "plots")
    tables_dir = os.path.join(PROJECT_ROOT, "results", "tables")

    for d in (restored_dir, plots_dir, tables_dir):
        os.makedirs(d, exist_ok=True)

    # Uji pada 2 citra ground-truth: potret grayscale & pemandangan RGB
    datasets = [
        ("potret_geometris", os.path.join(raw_dir, "potret_geometris.png"), "L"),
        ("pemandangan_sintetis", os.path.join(raw_dir, "pemandangan_sintetis.png"), "RGB"),
    ]

    all_records: list[dict] = []

    for name, path, mode in datasets:
        if not os.path.exists(path):
            print(f"[SKIP] File tidak ditemukan: {path}")
            continue

        orig = np.array(Image.open(path).convert(mode))
        h, w = orig.shape[:2]
        scratches = [
            {"orientation": "vertical", "pos": int(w * 0.35), "width": 5, "start": 20, "end": h - 20},
            {"orientation": "vertical", "pos": int(w * 0.65), "width": 8, "start": 30, "end": h - 30},
        ]
        scratched, mask = generate_synthetic_scratch(orig, scratches=scratches, scratch_value=255)
        Image.fromarray(scratched).save(os.path.join(scratched_dir, f"{name}_scratched.png"))

        records, restored_imgs = run_benchmark(orig, scratched, mask, dataset_name=name)
        all_records.extend(records)

        # Simpan citra restorasi terbaik (n=3)
        Image.fromarray(restored_imgs[("newton", 3)]).save(
            os.path.join(restored_dir, f"{name}_newton_n3.png")
        )
        Image.fromarray(restored_imgs[("lagrange", 3)]).save(
            os.path.join(restored_dir, f"{name}_lagrange_n3.png")
        )

        # Visualisasi
        if mode == "L":
            plot_1d_intensity_profile(
                orig, scratched, mask, row_idx=h // 2,
                out_path=os.path.join(plots_dir, f"01_profil_1d_runge_{name}.png"),
            )
        plot_restoration_grid(
            orig, scratched, restored_imgs, method="newton",
            out_path=os.path.join(plots_dir, f"02_grid_restorasi_newton_{name}.png"),
        )
        plot_error_and_time(all_records, dataset_name=name, out_dir=plots_dir)

    # Uji foto arsip tergores
    archive_path = os.path.join(scratched_dir, "foto_arsip_tergores.png")
    if os.path.exists(archive_path):
        plot_archive_restoration(archive_path, restored_dir, plots_dir)

    # Simpan tabel hasil CSV & JSON
    csv_path = os.path.join(tables_dir, "experiment_results.csv")
    if all_records:
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(all_records[0].keys()))
            writer.writeheader()
            writer.writerows(all_records)

    json_path = os.path.join(tables_dir, "experiment_results.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(all_records, f, indent=2)

    print(f"Eksperimen selesai! Total {len(all_records)} skenario dievaluasi.")
    print(f"Tabel hasil disimpan ke: {csv_path}")
    print(f"Plot visualisasi disimpan ke: {plots_dir}")


if __name__ == "__main__":
    main()
