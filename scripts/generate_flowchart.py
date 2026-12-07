"""
Script Pembuat Diagram Alir (Flowchart) Metodologi Restorasi Citra Topik 06.
"""

from __future__ import annotations

import os
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def draw_box(ax, x, y, w, h, text, fc="#eef5ff", ec="#1f4e79", shape="rect"):
    if shape == "round":
        box = FancyBboxPatch(
            (x - w / 2, y - h / 2), w, h,
            boxstyle="round,pad=0.02,rounding_size=0.04",
            facecolor=fc, edgecolor=ec, linewidth=1.6,
        )
    else:
        box = FancyBboxPatch(
            (x - w / 2, y - h / 2), w, h,
            boxstyle="square,pad=0.01",
            facecolor=fc, edgecolor=ec, linewidth=1.6,
        )
    ax.add_patch(box)
    ax.text(x, y, text, ha="center", va="center", fontsize=9.5, fontweight="bold", color="#111111")


def draw_arrow(ax, x1, y1, x2, y2):
    ax.annotate(
        "", xy=(x2, y2), xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>", color="#1f4e79", lw=1.6, shrinkA=0, shrinkB=0),
    )


def main() -> None:
    fig, ax = plt.subplots(figsize=(8, 11))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    steps = [
        (0.5, 0.94, 0.44, 0.05, "Mulai", "#d9ead3", "#274e13", "round"),
        (0.5, 0.85, 0.62, 0.06, "1. Input Citra Digital (Asli / Arsip Tergores)", "#eef5ff", "#1f4e79", "rect"),
        (0.5, 0.75, 0.62, 0.06, "2. Pembuatan Goresan Sintetis / Deteksi Masking Goresan\n(Identifikasi Piksel Rusak pada Koordinat x_rusak)", "#eef5ff", "#1f4e79", "rect"),
        (0.5, 0.64, 0.62, 0.07, "3. Iterasi per Baris Citra (y = 0 .. H-1) & Kanal Warna\nTemukan Segmen Goresan Kontigu [gap_start, gap_end]", "#fff2cc", "#7f6000", "rect"),
        (0.5, 0.53, 0.62, 0.07, "4. Seleksi (n + 1) Simpul Piksel Sehat Tetangga\n(Seimbang Kiri & Kanan Mengapit Goresan)", "#eef5ff", "#1f4e79", "rect"),
        (0.5, 0.41, 0.62, 0.08, "5. Hitung Polinomial Interpolasi Derajat n (From Scratch)\n• Polinomial Lagrange   atau   • Beda Terbagi Newton", "#fce5cd", "#b45f06", "rect"),
        (0.5, 0.30, 0.62, 0.06, "6. Evaluasi P_n(x) pada Piksel Goresan,\nPembulatan & Clipping ke Rentang [0, 255]", "#eef5ff", "#1f4e79", "rect"),
        (0.5, 0.20, 0.62, 0.06, "7. Evaluasi Kuantitatif (MSE, RMSE, PSNR, Waktu)\n& Visualisasi Kurva 1D (Analisis Fenomena Runge)", "#e8f0fe", "#1f4e79", "rect"),
        (0.5, 0.10, 0.44, 0.05, "Selesai (Citra Terestorasi)", "#d9ead3", "#274e13", "round"),
    ]

    for x, y, w, h, txt, fc, ec, shp in steps:
        draw_box(ax, x, y, w, h, txt, fc=fc, ec=ec, shape=shp)

    for i in range(len(steps) - 1):
        y_top = steps[i][1] - steps[i][3] / 2 - 0.008
        y_bot = steps[i + 1][1] + steps[i + 1][3] / 2 + 0.008
        draw_arrow(ax, 0.5, y_top, 0.5, y_bot)

    ax.set_title(
        "Diagram Alir (Flowchart) Rekonstruksi Citra Tergores 1D",
        fontsize=12.5, fontweight="bold", pad=8, color="#1f4e79",
    )

    out_path = os.path.join(PROJECT_ROOT, "results", "plots", "00_flowchart_metodologi.png")
    plt.tight_layout()
    plt.savefig(out_path, dpi=300)
    plt.close(fig)
    print(f"Flowchart disimpan ke: {out_path}")


if __name__ == "__main__":
    main()
