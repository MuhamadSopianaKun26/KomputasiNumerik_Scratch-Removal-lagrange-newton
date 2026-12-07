# Tugas Besar Komputasi Numerik — Kelompok 2 (Topik 06)
**Rekonstruksi Citra Rusak / Goresan (*Image Scratch Removal*) Menggunakan Interpolasi Polinomial Lagrange dan Newton Divided Difference**

---

## 📁 Struktur Direktori

```text
UAS_Teori/
├── panduan/                                      # Dokumen panduan & rubrik tugas besar
├── TugasBesar_KomputasiNumerik_Kelompok2_Topik06_ScratchRemoval.docx
├── src/                                          # Modul algoritma numerik (from scratch)
│   ├── __init__.py
│   ├── interpolation.py                          # Polinomial Lagrange & Newton Divided Difference
│   ├── scratch_detector.py                       # Generator goresan sintetis & deteksi mask otomatis
│   ├── inpainting.py                             # Seleksi simpul tetangga & restorasi citra 1D
│   └── metrics.py                                # Perhitungan MSE, RMSE, MAE, PSNR, Galat Relatif
├── scripts/
│   ├── generate_sample_images.py                 # Pembuat citra uji standar (potret, pemandangan, arsip)
│   ├── run_experiments.py                        # Eksperimen variasi derajat n={1,2,3,5,8,12} & plot
│   └── demo_cli.py                               # Demo CLI untuk presentasi langsung
├── tests/
│   └── test_interpolation.py                     # Unit test akurasi numerik & edge cases
├── data/
│   ├── raw/                                      # Citra bersih (tambahkan foto uji Anda di sini)
│   └── scratched/                                # Citra tergores & mask
├── results/
│   ├── restored/                                 # Citra hasil restorasi
│   ├── plots/                                    # Grafik 300 DPI untuk laporan (Fenomena Runge, MSE, PSNR)
│   └── tables/                                   # Tabel hasil eksperimen (.csv & .json)
└── requirements.txt
```

---

## 🚀 Cara Menjalankan

1. **Jalankan Unit Test (Verifikasi Algoritma Numerik)**:
   ```bash
   python -m unittest discover -s tests -v
   ```

2. **Buat Citra Uji Standar** *(opsional, bisa juga langsung taruh foto `.png`/`.jpg` sendiri di `data/raw/`)*:
   ```bash
   python scripts/generate_sample_images.py
   ```

3. **Jalankan Eksperimen Lengkap & Buat Grafik Laporan**:
   ```bash
   python scripts/run_experiments.py
   ```

4. **Jalankan Demo CLI (Presentasi)**:
   ```bash
   python scripts/demo_cli.py --input data/raw/potret_geometris.png --method newton --degree 3 --width 5
   ```
