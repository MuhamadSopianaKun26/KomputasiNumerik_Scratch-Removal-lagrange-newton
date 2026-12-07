"""
Script Pengisian & Pemformatan Laporan Tugas Besar Komputasi Numerik (Topik 06)
ke dalam template TugasBesar_KomputasiNumerik_Kelompok2_Topik06_ScratchRemoval.docx.

Standar Format (sesuai 03_Format_dan_Kerangka_Laporan.md):
- Kertas A4, Margin Kiri 4 cm, Kanan 3 cm, Atas 3 cm, Bawah 3 cm.
- Font: Times New Roman 12 pt, warna Hitam (#000000) untuk seluruh dokumen.
- Spasi: 1.5 spasi untuk isi; 1.15 spasi untuk blok kode & tabel.
- Penomoran Halaman:
  * Cover: tanpa nomor halaman.
  * Halaman awal (Kata Pengantar s.d. Daftar Tabel): Romawi kecil (i, ii, iii, ...) di tengah bawah.
  * Bab Utama (Bab I s.d. Lampiran): Angka Arab (1, 2, 3, ...) di kanan atas,
    kecuali halaman pertama setiap Bab di tengah bawah.
"""

from __future__ import annotations

import csv
import os
from copy import deepcopy

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DOCX_TEMPLATE_PATH = os.path.join(
    PROJECT_ROOT,
    "TugasBesar_KomputasiNumerik_Kelompok2_Topik06_ScratchRemoval.docx",
)
DOCX_OUT_PATH = os.path.join(
    PROJECT_ROOT,
    "TugasBesar_KomputasiNumerik_Kelompok2_Topik06_ScratchRemoval_Terisi.docx",
)
CSV_PATH = os.path.join(PROJECT_ROOT, "results", "tables", "experiment_results.csv")
PLOTS_DIR = os.path.join(PROJECT_ROOT, "results", "plots")

BLACK = RGBColor(0x00, 0x00, 0x00)


def set_run_tnr(run, size_pt: float = 12, bold: bool | None = None, italic: bool | None = None) -> None:
    """Mengatur font run menjadi Times New Roman warna hitam secara konsisten."""
    run.font.name = "Times New Roman"
    run.font.size = Pt(size_pt)
    run.font.color.rgb = BLACK
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), "Times New Roman")
    rFonts.set(qn("w:hAnsi"), "Times New Roman")
    rFonts.set(qn("w:cs"), "Times New Roman")


def set_paragraph_font(p, size_pt: float = 12, bold: bool | None = None, italic: bool | None = None) -> None:
    for run in p.runs:
        set_run_tnr(run, size_pt=size_pt, bold=bold, italic=italic)


def add_page_number_field(paragraph, size_pt: float = 12) -> None:
    """Menyisipkan field PAGE dinamis Word ke dalam paragraf header/footer."""
    run = paragraph.add_run()
    set_run_tnr(run, size_pt=size_pt)
    fldChar1 = OxmlElement("w:fldChar")
    fldChar1.set(qn("w:fldCharType"), "begin")
    instrText = OxmlElement("w:instrText")
    instrText.set(qn("xml:space"), "preserve")
    instrText.text = "PAGE"
    fldChar2 = OxmlElement("w:fldChar")
    fldChar2.set(qn("w:fldCharType"), "separate")
    fldChar3 = OxmlElement("w:fldChar")
    fldChar3.set(qn("w:fldCharType"), "end")
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def clear_paragraph_hf(hf) -> None:
    """Menghapus isi paragraf header/footer yang sudah ada."""
    hf.is_linked_to_previous = False
    for p in list(hf.paragraphs):
        p.text = ""


def configure_section_layout(
    section,
    num_fmt: str | None = None,
    start_at: int | None = None,
    different_first_page: bool = False,
    first_page_bottom_center: bool = False,
    other_pages_top_right: bool = False,
    all_pages_bottom_center: bool = False,
) -> None:
    """Mengatur ukuran A4, margin POLBAN (4,3,3,3 cm), dan penomoran halaman."""
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(4.0)
    section.right_margin = Cm(3.0)
    section.top_margin = Cm(3.0)
    section.bottom_margin = Cm(3.0)
    section.different_first_page_header_footer = different_first_page

    # Hapus pgNumType lama lalu pasang ulang jika diminta
    sectPr = section._sectPr
    for old_pg in sectPr.findall(qn("w:pgNumType")):
        sectPr.remove(old_pg)
    if num_fmt is not None:
        pgNumType = OxmlElement("w:pgNumType")
        pgNumType.set(qn("w:fmt"), num_fmt)
        if start_at is not None:
            pgNumType.set(qn("w:start"), str(start_at))
        sectPr.append(pgNumType)

    clear_paragraph_hf(section.header)
    clear_paragraph_hf(section.footer)
    clear_paragraph_hf(section.first_page_header)
    clear_paragraph_hf(section.first_page_footer)

    if all_pages_bottom_center:
        p = section.footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_page_number_field(p, size_pt=12)

    if first_page_bottom_center and different_first_page:
        p = section.first_page_footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        add_page_number_field(p, size_pt=12)

    if other_pages_top_right:
        p = section.header.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        add_page_number_field(p, size_pt=12)


def strip_all_section_breaks_and_page_breaks(doc) -> None:
    """Menghapus semua section break acak & page break lama agar tata letak bersih."""
    for p in doc.paragraphs:
        pPr = p._p.find(qn("w:pPr"))
        if pPr is not None:
            for sect in pPr.findall(qn("w:sectPr")):
                pPr.remove(sect)
        for br in p._p.findall(".//" + qn("w:br")):
            parent = br.getparent()
            if parent is not None:
                parent.remove(br)
        p.paragraph_format.page_break_before = False


def insert_next_page_section_break_before(doc, anchor_p) -> None:
    """Menyisipkan section break (Next Page) tepat sebelum anchor_p."""
    p_brk = anchor_p.insert_paragraph_before("")
    p_brk.paragraph_format.space_before = Pt(0)
    p_brk.paragraph_format.space_after = Pt(0)
    pPr = p_brk._p.get_or_add_pPr()
    sectPr = deepcopy(doc.sections[-1]._sectPr)
    # Pastikan tipe section break adalah nextPage
    for old_type in sectPr.findall(qn("w:type")):
        sectPr.remove(old_type)
    t_el = OxmlElement("w:type")
    t_el.set(qn("w:val"), "nextPage")
    sectPr.insert(0, t_el)
    pPr.append(sectPr)


def add_body_before(anchor_p, text: str, bold: bool = False, italic: bool = False, space_after: int = 6):
    p = anchor_p.insert_paragraph_before(text)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    set_paragraph_font(p, size_pt=12, bold=bold, italic=italic)
    return p


def add_bullet_before(anchor_p, text: str, prefix_bold: str = ""):
    p = anchor_p.insert_paragraph_before()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.left_indent = Inches(0.35)
    p.paragraph_format.first_line_indent = Inches(-0.18)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(4)

    r_bullet = p.add_run("•  ")
    set_run_tnr(r_bullet, size_pt=12)

    if prefix_bold:
        r_b = p.add_run(prefix_bold)
        set_run_tnr(r_b, size_pt=12, bold=True)

    r_t = p.add_run(text)
    set_run_tnr(r_t, size_pt=12)
    return p


def add_code_before(anchor_p, code_text: str):
    p = anchor_p.insert_paragraph_before(code_text)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    set_paragraph_font(p, size_pt=10.5)

    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), "F4F4F4")
    p._p.get_or_add_pPr().append(shd)
    return p


def add_formula_before(anchor_p, formula_text: str):
    p = anchor_p.insert_paragraph_before(formula_text)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    set_paragraph_font(p, size_pt=12, italic=True)
    return p


def add_image_before(anchor_p, img_path: str, caption: str, width_inches: float = 5.4):
    if not os.path.exists(img_path):
        add_body_before(anchor_p, f"[Gambar tidak ditemukan: {img_path}]", italic=True)
        return
    p_img = anchor_p.insert_paragraph_before()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.paragraph_format.keep_with_next = True
    run = p_img.add_run()
    run.add_picture(img_path, width=Inches(width_inches))

    p_cap = anchor_p.insert_paragraph_before(caption)
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.line_spacing = 1.15
    p_cap.paragraph_format.space_after = Pt(8)
    set_paragraph_font(p_cap, size_pt=12, italic=True)


def insert_table_before(doc, anchor_p, headers: list[str], rows: list[list[str]], caption: str):
    p_cap = anchor_p.insert_paragraph_before(caption)
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.line_spacing = 1.15
    p_cap.paragraph_format.space_before = Pt(6)
    p_cap.paragraph_format.space_after = Pt(4)
    p_cap.paragraph_format.keep_with_next = True
    set_paragraph_font(p_cap, size_pt=12, bold=True)

    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    for j, h in enumerate(headers):
        cell = table.rows[0].cells[j]
        cell.text = h
        for p in cell.paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.line_spacing = 1.15
            set_paragraph_font(p, size_pt=10.5, bold=True)

    for i, row_data in enumerate(rows, start=1):
        for j, val in enumerate(row_data):
            cell = table.rows[i].cells[j]
            cell.text = str(val)
            for p in cell.paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j > 0 else WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.line_spacing = 1.15
                set_paragraph_font(p, size_pt=10.5)

    anchor_p._p.addprevious(table._tbl)
    p_sp = anchor_p.insert_paragraph_before("")
    p_sp.paragraph_format.space_before = Pt(0)
    p_sp.paragraph_format.space_after = Pt(6)


def find_paragraph(doc, substring: str):
    for p in doc.paragraphs:
        if substring in p.text:
            return p
    raise ValueError(f"Paragraf dengan teks '{substring}' tidak ditemukan.")


def load_experiment_rows() -> list[dict]:
    with open(CSV_PATH, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def read_src_snippet(rel_path: str, start_line: int = 1, end_line: int | None = None) -> str:
    full_path = os.path.join(PROJECT_ROOT, rel_path)
    with open(full_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
    selected = lines[start_line - 1 : end_line]
    return "".join(selected).rstrip()


def standardize_base_styles(doc) -> None:
    """Menyeragamkan style bawaan agar Times New Roman 12pt Hitam, spasi 1.5."""
    for style_name in ["Normal", "Heading 1", "Heading 2", "Heading 3", "List Paragraph"]:
        if style_name in doc.styles:
            st = doc.styles[style_name]
            st.font.name = "Times New Roman"
            st.font.size = Pt(12)
            st.font.color.rgb = BLACK
            rPr = st._element.get_or_add_rPr()
            rFonts = rPr.find(qn("w:rFonts"))
            if rFonts is None:
                rFonts = OxmlElement("w:rFonts")
                rPr.insert(0, rFonts)
            rFonts.set(qn("w:ascii"), "Times New Roman")
            rFonts.set(qn("w:hAnsi"), "Times New Roman")
            rFonts.set(qn("w:cs"), "Times New Roman")
            if style_name in ("Heading 1", "Heading 2", "Heading 3"):
                st.font.bold = True


def main() -> None:
    doc = docx.Document(DOCX_TEMPLATE_PATH)
    records = load_experiment_rows()

    # 0. Bersihkan seluruh section break & page break bawaan yang berantakan
    strip_all_section_breaks_and_page_breaks(doc)
    standardize_base_styles(doc)

    # Hapus tabel non-cover (tabel[1:]) dan paragraf isi lama (setelah cover idx 13) agar idempoten
    for tbl in list(doc.tables)[1:]:
        tbl._element.getparent().remove(tbl._element)
    for idx in range(len(doc.paragraphs) - 1, 13, -1):
        p = doc.paragraphs[idx]
        if p.style.name not in ("Heading 1", "Heading 2"):
            p._element.getparent().remove(p._element)
        elif not p.text.strip():
            p._element.getparent().remove(p._element)

    # 1. Perbarui Judul di Cover & Fix Heading Template
    p_judul = doc.paragraphs[0]
    p_judul.text = (
        "RESTORASI CITRA DIGITAL TERGORES MENGGUNAKAN POLINOMIAL "
        "INTERPOLASI LAGRANGE DAN BEDA TERBAGI NEWTON SERTA ANALISIS FENOMENA RUNGE"
    )
    p_judul.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_judul.paragraph_format.line_spacing = 1.5
    set_paragraph_font(p_judul, size_pt=12, bold=True)

    try:
        p_pengesahan = find_paragraph(doc, "Lembar Pengesahan")
    except ValueError:
        p_pengesahan = find_paragraph(doc, "KATA PENGANTAR")
    p_pengesahan.text = "KATA PENGANTAR"

    p_tujuan_hdr = find_paragraph(doc, "Tujuan Penelitian")
    p_tujuan_hdr.text = "Tujuan Penelitian / Tugas Besar"

    # Rapikan teks "\nPENDAHULUAN" dll menjadi bersih tanpa leading newline
    for hdr_name in ["PENDAHULUAN", "TINJAUAN PUSTAKA", "METODOLOGI", "HASIL DAN PEMBAHASAN", "KESIMPULAN DAN SARAN"]:
        hp = find_paragraph(doc, hdr_name)
        hp.text = hdr_name

    # Anchor-anchor Heading
    p_daftar_isi = find_paragraph(doc, "DAFTAR ISI")
    p_daftar_gambar = find_paragraph(doc, "DAFTAR GAMBAR")
    p_daftar_tabel = find_paragraph(doc, "DAFTAR TABEL")

    p_bab1 = find_paragraph(doc, "PENDAHULUAN")
    p_1_1 = find_paragraph(doc, "Latar Belakang")
    p_1_2 = find_paragraph(doc, "Rumusan Masalah")
    p_1_3 = find_paragraph(doc, "Tujuan Penelitian")
    p_1_4 = find_paragraph(doc, "Manfaat")
    p_1_5 = find_paragraph(doc, "Batasan Masalah")

    p_bab2 = find_paragraph(doc, "TINJAUAN PUSTAKA")
    p_2_1 = find_paragraph(doc, "Konsep Dasar Komputasi Numerik")
    p_2_2 = find_paragraph(doc, "Teori Metode Numerik")
    p_2_3 = find_paragraph(doc, "Penelitian atau Penerapan Terkait")

    p_bab3 = find_paragraph(doc, "METODOLOGI")
    p_3_1 = find_paragraph(doc, "Alur Pengerjaan")
    p_3_2 = find_paragraph(doc, "Metode Numerik yang Diimplementasikan")
    p_3_3 = find_paragraph(doc, "Dataset / Citra / Data Uji")
    p_3_4 = find_paragraph(doc, "Lingkungan Pengembangan")
    p_3_5 = find_paragraph(doc, "Rancangan Eksperimen")

    p_bab4 = find_paragraph(doc, "HASIL DAN PEMBAHASAN")
    p_4_1 = find_paragraph(doc, "Implementasi Kode Program")
    p_4_2 = find_paragraph(doc, "Hasil Visualisasi dan Pengujian")
    p_4_3 = find_paragraph(doc, "Perbandingan Metode dan Variasi Parameter")
    p_4_4 = find_paragraph(doc, "Analisis Galat")
    p_4_5 = find_paragraph(doc, "Pembahasan Mendalam")

    p_bab5 = find_paragraph(doc, "KESIMPULAN DAN SARAN")
    p_5_1 = find_paragraph(doc, "Kesimpulan")
    p_5_2 = find_paragraph(doc, "Saran")

    p_dapus = find_paragraph(doc, "DAFTAR PUSTAKA")
    p_lampiran = find_paragraph(doc, "LAMPIRAN")
    p_lamp_a = find_paragraph(doc, "Lampiran A")
    p_lamp_b = find_paragraph(doc, "Lampiran B")

    # =========================================================================
    # KATA PENGANTAR
    # =========================================================================
    add_body_before(
        p_daftar_isi,
        "Puji syukur penulis panjatkan ke hadirat Tuhan Yang Maha Esa atas rahmat dan karunia-Nya "
        "sehingga laporan Tugas Besar mata kuliah Komputasi Numerik dengan judul "
        "\"Restorasi Citra Digital Tergores Menggunakan Polinomial Interpolasi Lagrange dan "
        "Beda Terbagi Newton serta Analisis Fenomena Runge\" dapat diselesaikan tepat waktu.",
    )
    add_body_before(
        p_daftar_isi,
        "Laporan ini disusun untuk memenuhi salah satu syarat evaluasi akhir semester pada "
        "Program Studi D-4 Teknik Informatika, Jurusan Teknik Komputer dan Informatika, "
        "Politeknik Negeri Bandung. Fokus utama proyek ini adalah mengimplementasikan algoritma "
        "interpolasi polinomial secara mandiri (from scratch) untuk memulihkan goresan pada "
        "citra digital serta menguji stabilitas numeriknya terhadap variasi derajat polinomial.",
    )
    add_body_before(
        p_daftar_isi,
        "Penulis menyadari bahwa laporan ini masih memiliki ruang untuk penyempurnaan. "
        "Oleh karena itu, kritik dan saran yang membangun sangat diharapkan demi pengembangan "
        "pengetahuan di masa mendatang.",
    )

    # =========================================================================
    # DAFTAR GAMBAR & DAFTAR TABEL
    # =========================================================================
    daftar_gambar = [
        "Gambar 3.1 Diagram Alir (Flowchart) Rekonstruksi Citra Tergores 1D",
        "Gambar 4.1 Perbandingan Visual Restorasi Citra Potret Geometris (Metode Newton)",
        "Gambar 4.2 Perbandingan Visual Restorasi Citra Pemandangan Sintetis (Metode Newton)",
        "Gambar 4.3 Restorasi Foto Arsip Tergores dengan Deteksi Mask Otomatis (n = 3)",
        "Gambar 4.4 Grafik Perbandingan MSE dan PSNR Area Goresan (Potret Geometris)",
        "Gambar 4.5 Grafik Perbandingan MSE dan PSNR Area Goresan (Pemandangan Sintetis)",
        "Gambar 4.6 Perbandingan Waktu Komputasi Lagrange vs Newton (ms)",
        "Gambar 4.7 Analisis Profil Intensitas 1D dan Munculnya Fenomena Runge pada Derajat Tinggi",
    ]
    for dg in daftar_gambar:
        add_body_before(p_daftar_tabel, dg, space_after=3)

    daftar_tabel = [
        "Tabel 3.1 Spesifikasi Dataset Citra Uji dan Konfigurasi Goresan",
        "Tabel 4.1 Hasil Evaluasi Kuantitatif Lagrange vs Newton pada Citra Potret Geometris",
        "Tabel 4.2 Hasil Evaluasi Kuantitatif Lagrange vs Newton pada Citra Pemandangan Sintetis",
    ]
    for dt in daftar_tabel:
        add_body_before(p_bab1, dt, space_after=3)

    # =========================================================================
    # BAB I PENDAHULUAN
    # =========================================================================
    add_body_before(
        p_1_2,
        "Foto arsip sejarah maupun citra hasil pemindaian dokumen fisik sering kali mengalami "
        "degradasi berupa goresan (scratches) vertikal atau horizontal akibat lipatan, debu, "
        "atau kerusakan mekanis pada media penyimpanan. Pada area goresan tersebut, informasi "
        "intensitas piksel asli hilang dan tergantikan oleh nilai ekstrem (misalnya 0 untuk hitam "
        "atau 255 untuk putih). Pemulihan area rusak secara manual membutuhkan keahlian khusus "
        "dan memakan waktu lama, sementara pendekatan analitik eksak tidak mungkin dilakukan "
        "karena fungsi kontinu intensitas citra tidak diketahui secara eksplisit.",
    )
    add_body_before(
        p_1_2,
        "Dalam ranah Komputasi Numerik, permasalahan rekonstruksi piksel hilang (1D image "
        "inpainting) dapat dimodelkan sebagai masalah interpolasi fungsi diskrit. Dengan "
        "memanfaatkan n + 1 piksel sehat di sekitar goresan sebagai simpul acuan (x_i, I_i), "
        "intensitas piksel yang rusak dapat diperkirakan melalui polinomial interpolasi berderajat n. "
        "Dua metode klasik yang relevan adalah Polinomial Interpolasi Lagrange dan Polinomial Beda "
        "Terbagi Newton (Newton Divided Difference). Namun, penggunaan polinomial berderajat terlalu "
        "tinggi pada simpul berjarak seragam berisiko memicu Fenomena Runge, yakni osilasi liar "
        "yang justru merusak kualitas visual hasil restorasi. Oleh karena itu, diperlukan "
        "implementasi mandiri dan analisis empiris untuk menentukan keseimbangan optimal antara "
        "akurasi, kestabilan numerik, dan waktu komputasi.",
    )

    add_bullet_before(
        p_1_3,
        "Bagaimana cara mendeteksi piksel rusak pada garis goresan dan menyusun titik-titik "
        "tetangga yang valid sebagai simpul interpolasi?",
    )
    add_bullet_before(
        p_1_3,
        "Bagaimana perbandingan akurasi nilai piksel rekonstruksi dan efisiensi waktu eksekusi "
        "yang dihasilkan oleh Polinomial Interpolasi Lagrange versus Polinomial Beda Terbagi Newton?",
    )
    add_bullet_before(
        p_1_3,
        "Bagaimana Fenomena Runge (Runge's phenomenon) memengaruhi hasil interpolasi jika derajat "
        "polinomial yang digunakan terlalu tinggi (n > 5)?",
    )

    add_bullet_before(
        p_1_4,
        "Mengimplementasikan algoritma Interpolasi Polinomial Lagrange dan Newton Divided Difference "
        "dari dasar (from scratch) menggunakan bahasa pemrograman Python.",
    )
    add_bullet_before(
        p_1_4,
        "Memulihkan baris piksel citra yang hilang atau tergores (1D image inpainting) menggunakan "
        "piksel tetangga yang sehat secara seimbang di sisi kiri dan kanan goresan.",
    )
    add_bullet_before(
        p_1_4,
        "Menganalisis batas derajat polinomial optimal agar rekonstruksi citra tetap halus dan "
        "akurat tanpa mengalami osilasi liar pada tepi goresan.",
    )

    add_bullet_before(
        p_1_5,
        "Memperdalam pemahaman konsep interpolasi polinomial, ketunggalan polinomial, serta "
        "dampak galat pemotongan dan Fenomena Runge pada kasus pengolahan citra digital.",
        prefix_bold="Manfaat Akademis: ",
    )
    add_bullet_before(
        p_1_5,
        "Menyediakan modul perangkat lunak restorasi citra tergores yang transparan, modular, "
        "dan dapat direproduksi tanpa ketergantungan pada fungsi interpolasi instan (black-box).",
        prefix_bold="Manfaat Praktis: ",
    )

    add_bullet_before(
        p_bab2,
        "Rekonstruksi difokuskan pada model interpolasi 1D baris-demi-baris (horizontal) untuk "
        "goresan dominan vertikal, dengan asumsi lebar goresan sintetis berkisar antara 3 hingga 10 piksel.",
    )
    add_bullet_before(
        p_bab2,
        "Variasi derajat polinomial yang diuji adalah n ∈ {1, 2, 3, 5, 8, 12} dengan rentang "
        "intensitas piksel dikliping pada [0, 255].",
    )
    add_bullet_before(
        p_bab2,
        "Pustaka eksternal hanya digunakan untuk struktur array dasar (NumPy), I/O citra (Pillow), "
        "dan visualisasi grafik (Matplotlib); seluruh algoritma interpolasi dan metrik galat "
        "dibangun dari dasar.",
    )

    # =========================================================================
    # BAB II TINJAUAN PUSTAKA
    # =========================================================================
    add_body_before(
        p_2_2,
        "Citra digital merupakan representasi diskrit dari sinyal visual dua dimensi I(x, y) "
        "yang terkuantisasi pada rentang bilangan bulat [0, 255] untuk citra 8-bit. Ketika "
        "sebagian piksel hilang akibat goresan, pendekatan numerik diperlukan untuk mengaproksimasi "
        "nilai intensitas yang hilang berdasarkan sampel tetangga di sekitarnya.",
    )
    add_body_before(
        p_2_2,
        "Dalam analisis galat komputasi numerik, terdapat dua sumber galat utama: (1) Galat "
        "pemotongan (truncation error) yang timbul akibat penggunaan polinomial berderajat hingga n "
        "untuk menghampiri fungsi intensitas sebenarnya yang kompleks; dan (2) Galat pembulatan "
        "(round-off error) akibat keterbatasan presisi floating-point IEEE-754 serta pembulatan "
        "hasil akhir ke nilai integer piksel. Selain itu, berdasarkan Teorema Ketunggalan Polinomial "
        "Interpolasi, untuk n + 1 simpul berbeda terdapat tepat satu polinomial berderajat paling "
        "tinggi n yang melalui seluruh titik tersebut. Dengan demikian, bentuk Lagrange dan Newton "
        "secara teoritis menghasilkan kurva yang identik, namun berbeda pada struktur perhitungan "
        "dan kompleksitas evaluasinya.",
    )
    add_body_before(
        p_2_2,
        "Fenomena yang krusial dalam interpolasi polinomial adalah Fenomena Runge, yaitu munculnya "
        "osilasi amplitudo besar di sekitar ujung interval interpolasi ketika derajat polinomial n "
        "dinaikkan terlalu tinggi pada titik-titik simpul berjarak seragam (equispaced nodes). "
        "Pada citra digital, osilasi ini menyebabkan nilai interpolasi melampaui rentang [0, 255] "
        "dan menimbulkan artefak garis terang-gelap yang tajam pada area goresan.",
    )

    add_body_before(
        p_2_3,
        "Diberikan n + 1 titik simpul sehat di kiri dan kanan goresan: (x_0, I_0), (x_1, I_1), ..., "
        "(x_n, I_n). Dua formulasi polinomial interpolasi yang digunakan adalah:",
    )
    add_body_before(p_2_3, "1. Polinomial Interpolasi Lagrange", bold=True, space_after=2)
    add_body_before(
        p_2_3,
        "Polinomial Lagrange membangun fungsi interpolasi sebagai kombinasi linier dari fungsi "
        "basis L_i(x) tanpa perlu menyelesaikan sistem persamaan linier:",
        space_after=2,
    )
    add_formula_before(
        p_2_3,
        "P_n(x) = Σ_{i=0}^{n} I_i · L_i(x),   dengan   L_i(x) = Π_{j=0, j≠i}^{n} (x - x_j) / (x_i - x_j)",
    )
    add_body_before(
        p_2_3,
        "Setiap basis L_i(x) bernilai 1 saat x = x_i dan bernilai 0 saat x = x_j (j ≠ i). "
        "Kelemahan metode ini adalah seluruh suku basis harus dihitung ulang apabila terdapat "
        "penambahan titik data baru, dengan kompleksitas evaluasi O(n²) per titik uji.",
    )

    add_body_before(p_2_3, "2. Polinomial Beda Terbagi Newton (Newton Divided Difference)", bold=True, space_after=2)
    add_body_before(
        p_2_3,
        "Polinomial Newton menyusun suku polinomial secara bertahap menggunakan koefisien beda "
        "terbagi f[x_0, ..., x_k]:",
        space_after=2,
    )
    add_formula_before(
        p_2_3,
        "P_n(x) = f[x_0] + f[x_0, x_1](x - x_0) + ... + f[x_0, ..., x_n] Π_{j=0}^{n-1} (x - x_j)",
    )
    add_body_before(p_2_3, "di mana tabel beda terbagi dihitung secara rekursif sebagai:", space_after=2)
    add_formula_before(
        p_2_3,
        "f[x_i, ..., x_{i+k}] = (f[x_{i+1}, ..., x_{i+k}] - f[x_i, ..., x_{i+k-1}]) / (x_{i+k} - x_i)",
    )
    add_body_before(
        p_2_3,
        "Setelah koefisien diagonal c_k = f[x_0, ..., x_k] diperoleh, evaluasi P_n(x) pada "
        "seluruh piksel di dalam segmen goresan dapat dilakukan dengan skema bersarang Horner "
        "dalam waktu O(n) per titik uji, sehingga jauh lebih cepat daripada Lagrange untuk "
        "derajat tinggi dan lebih mudah diperluas jika jumlah simpul bertambah.",
    )

    add_body_before(
        p_bab3,
        "Teknik pemulihan citra rusak (image inpainting) telah banyak dikaji dalam literatur "
        "pengolahan citra digital. Bertalmio et al. (2000) memperkenalkan konsep inpainting "
        "otomatis untuk menyebarkan informasi struktur isophote dari tepi area rusak ke bagian "
        "dalam. Untuk kerusakan berbentuk garis tipis seperti goresan film atau foto arsip, "
        "pendekatan interpolasi 1D berbasis polinomial maupun spline sering digunakan sebagai "
        "metode ringan karena langsung memanfaatkan kontinuitas intensitas piksel tetangga "
        "pada baris atau kolom yang sama tanpa memerlukan pelatihan model pembelajaran mendalam.",
    )

    # =========================================================================
    # BAB III METODOLOGI
    # =========================================================================
    add_body_before(
        p_3_2,
        "Alur pengerjaan sistem restorasi citra tergores dirancang secara modular mulai dari "
        "pembacaan citra input, deteksi atau injeksi goresan, seleksi simpul tetangga yang valid, "
        "interpolasi polinomial Lagrange dan Newton, hingga evaluasi kuantitatif. Diagram alir "
        "lengkap proses rekonstruksi ditunjukkan pada Gambar 3.1.",
    )
    add_image_before(
        p_3_2,
        os.path.join(PLOTS_DIR, "00_flowchart_metodologi.png"),
        "Gambar 3.1 Diagram Alir (Flowchart) Rekonstruksi Citra Tergores 1D",
        width_inches=4.2,
    )

    add_body_before(
        p_3_3,
        "Berikut adalah pseudo-code dari kedua algoritma interpolasi yang diimplementasikan "
        "secara mandiri pada modul src/interpolation.py:",
    )
    add_code_before(
        p_3_3,
        "ALGORITMA 1: Interpolasi Polinomial Lagrange\n"
        "Input : x_nodes[0..n], y_nodes[0..n], x_eval\n"
        "Output: hasil P_n(x_eval)\n"
        "1. result <- 0\n"
        "2. For i <- 0 to n:\n"
        "     L_i <- 1\n"
        "     For j <- 0 to n:\n"
        "       If j != i:\n"
        "         L_i <- L_i * (x_eval - x_nodes[j]) / (x_nodes[i] - x_nodes[j])\n"
        "     result <- result + y_nodes[i] * L_i\n"
        "3. Return result",
    )
    add_code_before(
        p_3_3,
        "ALGORITMA 2: Newton Divided Difference + Evaluasi Horner\n"
        "Input : x_nodes[0..n], y_nodes[0..n], x_eval\n"
        "Output: hasil P_n(x_eval)\n"
        "1. Inisialisasi tabel T[0..n][0..n], T[i][0] <- y_nodes[i]\n"
        "2. For k <- 1 to n:\n"
        "     For i <- 0 to n - k:\n"
        "       T[i][k] <- (T[i+1][k-1] - T[i][k-1]) / (x_nodes[i+k] - x_nodes[i])\n"
        "3. coeffs[k] <- T[0][k] untuk k = 0..n\n"
        "4. result <- coeffs[n]\n"
        "5. For k <- n - 1 downto 0:\n"
        "     result <- result * (x_eval - x_nodes[k]) + coeffs[k]\n"
        "6. Return result",
    )

    add_body_before(
        p_3_4,
        "Pengujian dilakukan menggunakan tiga citra uji beresolusi 256 × 256 piksel yang "
        "dibangkitkan secara terstruktur (dan dapat diperluas untuk foto lokal apa pun di folder "
        "data/raw/). Rincian dataset disajikan pada Tabel 3.1.",
    )
    insert_table_before(
        doc,
        p_3_4,
        ["Nama Citra", "Format / Kanal", "Jenis Pengujian", "Spesifikasi Goresan"],
        [
            ["potret_geometris.png", "Grayscale (1 kanal)", "Ground-truth sintetis", "2 goresan vertikal (lebar 5 & 8 px)"],
            ["pemandangan_sintetis.png", "RGB (3 kanal)", "Ground-truth sintetis", "2 goresan vertikal (lebar 5 & 8 px)"],
            ["foto_arsip_tergores.png", "Grayscale (1 kanal)", "Deteksi mask otomatis", "3 goresan vertikal (lebar 3, 5, 8 px)"],
        ],
        "Tabel 3.1 Spesifikasi Dataset Citra Uji dan Konfigurasi Goresan",
    )

    add_bullet_before(p_3_5, "Python 3.13.2 sebagai bahasa pemrograman utama.", prefix_bold="Bahasa Pemrograman: ")
    add_bullet_before(
        p_3_5,
        "NumPy 2.2.3 (struktur array 2D/3D dan operasi vektorisasi dasar), Pillow 11.1.0 "
        "(pembacaan dan penyimpanan berkas citra PNG), Matplotlib 3.10.1 (visualisasi kurva dan grafik).",
        prefix_bold="Pustaka Pendukung: ",
    )
    add_bullet_before(
        p_3_5,
        "Seluruh fungsi interpolasi, deteksi goresan, seleksi simpul tetangga, dan perhitungan "
        "MSE/RMSE/MAE/PSNR diimplementasikan dari nol di direktori src/ tanpa memanggil SciPy "
        "atau cv2.inpaint.",
        prefix_bold="Kebijakan From Scratch: ",
    )

    add_body_before(
        p_bab4,
        "Eksperimen dirancang dalam 24 skenario kombinasi dari 2 dataset ground-truth, 2 metode "
        "interpolasi (Lagrange dan Newton), serta 6 variasi derajat polinomial n ∈ {1, 2, 3, 5, 8, 12} "
        "(menggunakan n + 1 simpul piksel sehat yang dibagi seimbang di kiri dan kanan goresan). "
        "Selain itu, dilakukan pengujian restorasi otomatis pada foto arsip tergores dengan derajat "
        "optimal n = 3.",
    )

    # =========================================================================
    # BAB IV HASIL DAN PEMBAHASAN
    # =========================================================================
    add_body_before(
        p_4_2,
        "Implementasi inti metode Polinomial Lagrange dan Beda Terbagi Newton pada berkas "
        "src/interpolation.py ditunjukkan pada potongan kode berikut:",
    )
    add_code_before(p_4_2, read_src_snippet("src/interpolation.py", 44, 118))

    add_body_before(
        p_4_3,
        "Gambar 4.1 dan Gambar 4.2 menampilkan perbandingan visual hasil restorasi pada citra "
        "potret_geometris dan pemandangan_sintetis untuk seluruh variasi derajat polinomial. "
        "Terlihat bahwa pada derajat rendah (n = 1 hingga n = 3), garis goresan menghilang "
        "dengan mulus. Sebaliknya, pada n = 8 dan n = 12 muncul artefak pita terang-gelap yang "
        "nyata akibat osilasi polinomial.",
    )
    add_image_before(
        p_4_3,
        os.path.join(PLOTS_DIR, "02_grid_restorasi_newton_potret_geometris.png"),
        "Gambar 4.1 Perbandingan Visual Restorasi Citra Potret Geometris (Metode Newton)",
        width_inches=5.6,
    )
    add_image_before(
        p_4_3,
        os.path.join(PLOTS_DIR, "02_grid_restorasi_newton_pemandangan_sintetis.png"),
        "Gambar 4.2 Perbandingan Visual Restorasi Citra Pemandangan Sintetis (Metode Newton)",
        width_inches=5.6,
    )
    add_image_before(
        p_4_3,
        os.path.join(PLOTS_DIR, "05_restorasi_foto_arsip.png"),
        "Gambar 4.3 Restorasi Foto Arsip Tergores dengan Deteksi Mask Otomatis (n = 3)",
        width_inches=5.6,
    )

    add_body_before(
        p_4_4,
        "Hasil pengukuran kuantitatif pada area goresan (MSE, RMSE, MAE, PSNR) dan waktu "
        "komputasi (ms) untuk kedua dataset dirangkum pada Tabel 4.1 dan Tabel 4.2.",
    )

    def make_table_rows(ds_name: str) -> list[list[str]]:
        rows = []
        for r in records:
            if r["dataset"] == ds_name:
                rows.append([
                    r["method"].title(),
                    r["degree"],
                    r["num_nodes"],
                    r["mse_scratch"],
                    r["rmse_scratch"],
                    r["psnr_scratch_db"],
                    r["time_ms"],
                ])
        return rows

    headers_tbl = ["Metode", "Derajat (n)", "Simpul", "MSE Goresan", "RMSE", "PSNR (dB)", "Waktu (ms)"]
    insert_table_before(
        doc,
        p_4_4,
        headers_tbl,
        make_table_rows("potret_geometris"),
        "Tabel 4.1 Hasil Evaluasi Kuantitatif Lagrange vs Newton pada Citra Potret Geometris",
    )
    insert_table_before(
        doc,
        p_4_4,
        headers_tbl,
        make_table_rows("pemandangan_sintetis"),
        "Tabel 4.2 Hasil Evaluasi Kuantitatif Lagrange vs Newton pada Citra Pemandangan Sintetis",
    )

    add_image_before(
        p_4_4,
        os.path.join(PLOTS_DIR, "03_mse_psnr_potret_geometris.png"),
        "Gambar 4.4 Grafik Perbandingan MSE dan PSNR Area Goresan (Potret Geometris)",
        width_inches=5.5,
    )
    add_image_before(
        p_4_4,
        os.path.join(PLOTS_DIR, "03_mse_psnr_pemandangan_sintetis.png"),
        "Gambar 4.5 Grafik Perbandingan MSE dan PSNR Area Goresan (Pemandangan Sintetis)",
        width_inches=5.5,
    )
    add_image_before(
        p_4_4,
        os.path.join(PLOTS_DIR, "04_waktu_komputasi_pemandangan_sintetis.png"),
        "Gambar 4.6 Perbandingan Waktu Komputasi Lagrange vs Newton (ms)",
        width_inches=4.8,
    )

    add_body_before(
        p_4_5,
        "Untuk mengamati mekanisme munculnya galat besar pada derajat tinggi, Gambar 4.7 "
        "memvisualisasikan profil intensitas 1D pada baris tengah citra potret_geometris (y = 128). "
        "Pada n = 1, n = 2, dan n = 3, kurva interpolasi mengikuti profil intensitas asli dengan "
        "sangat rapat. Namun mulai n = 8 dan terutama n = 12, kurva polinomial berosilasi liar "
        "melewati batas rentang [0, 255] di dalam area goresan akibat Fenomena Runge.",
    )
    add_image_before(
        p_4_5,
        os.path.join(PLOTS_DIR, "01_profil_1d_runge_potret_geometris.png"),
        "Gambar 4.7 Analisis Profil Intensitas 1D dan Munculnya Fenomena Runge pada Derajat Tinggi",
        width_inches=5.6,
    )

    add_body_before(
        p_bab5,
        "Berdasarkan data empiris pada Tabel 4.1 dan Tabel 4.2, terdapat tiga temuan utama yang "
        "selaras dengan teori Komputasi Numerik:",
    )
    add_bullet_before(
        p_bab5,
        "Pada setiap derajat n, nilai MSE dan PSNR antara Lagrange dan Newton hampir identik "
        "(misalnya pada potret_geometris n = 1 keduanya menghasilkan MSE 15.8384 dan PSNR 36.1337 dB; "
        "pada n = 12 keduanya menghasilkan MSE 1019.6537 dan PSNR 18.0463 dB). Perbedaan kecil di "
        "angka desimal keempat pada n = 3 atau n = 5 hanya disebabkan oleh urutan operasi aritmetika "
        "floating-point (round-off error). Hal ini membuktikan Teorema Ketunggalan Polinomial Interpolasi.",
        prefix_bold="Kesetaraan Akurasi Lagrange vs Newton: ",
    )
    add_bullet_before(
        p_bab5,
        "Meskipun akurasinya sama, Newton Divided Difference secara konsisten lebih cepat pada "
        "derajat tinggi berkat evaluasi bersarang Horner. Pada pemandangan_sintetis (3 kanal RGB) "
        "dengan n = 12, Newton hanya membutuhkan 173.54 ms sedangkan Lagrange membutuhkan 625.91 ms "
        "(sekitar 3,6× lebih cepat). Pada potret_geometris dengan n = 12, Newton mencatat 63.31 ms "
        "dibandingkan Lagrange 187.81 ms (~3× lebih cepat).",
        prefix_bold="Keunggulan Kinerja Komputasi Newton: ",
    )
    add_bullet_before(
        p_bab5,
        "Derajat rendah n ∈ {1, 2, 3} memberikan hasil terbaik karena tekstur lokal citra pada "
        "jarak 3–8 piksel bersifat mulus dan mendekati fungsi linier/kubik. Ketika n ≥ 8, jarak "
        "simpul yang seragam memicu Fenomena Runge sehingga MSE melonjak drastis (dari 15.84–21.79 "
        "menjadi 385.16 pada n = 8 dan 1019.65 pada n = 12 pada potret_geometris). Oleh karena itu, "
        "derajat optimal yang direkomendasikan untuk scratch removal 1D adalah n = 1 hingga n = 3.",
        prefix_bold="Batas Derajat Optimal vs Fenomena Runge: ",
    )

    # =========================================================================
    # BAB V KESIMPULAN DAN SARAN
    # =========================================================================
    add_bullet_before(
        p_5_2,
        "Piksel rusak pada goresan berhasil dideteksi melalui ambang intensitas ekstrem (≥ 252) "
        "dan direkonstruksi menggunakan n + 1 simpul piksel sehat terdekat yang dibagi seimbang "
        "di sisi kiri dan kanan segmen goresan.",
    )
    add_bullet_before(
        p_5_2,
        "Polinomial Interpolasi Lagrange dan Beda Terbagi Newton menghasilkan akurasi rekonstruksi "
        "yang identik (PSNR terbaik 36.13 dB pada potret_geometris dan 27.59 dB pada "
        "pemandangan_sintetis pada n = 1; serta 34.75 dB dan 26.51 dB pada n = 3). Namun, metode "
        "Newton unggul dalam kecepatan komputasi hingga ~3–3,6× lebih cepat pada derajat tinggi (n = 12).",
    )
    add_bullet_before(
        p_5_2,
        "Fenomena Runge terbukti merusak kualitas restorasi ketika derajat polinomial terlalu tinggi "
        "(n ≥ 8), ditandai dengan osilasi intensitas liar dan lonjakan MSE hingga lebih dari 45× "
        "lipat pada potret_geometris (dari 21.79 pada n = 3 menjadi 1019.65 pada n = 12).",
    )

    add_bullet_before(
        p_dapus,
        "Mengembangkan interpolasi Piecewise Cubic Spline atau memanfaatkan titik simpul Chebyshev "
        "jika ingin menggunakan polinomial berderajat lebih tinggi tanpa memicu Fenomena Runge.",
    )
    add_bullet_before(
        p_dapus,
        "Menambahkan deteksi orientasi goresan otomatis (vertikal, horizontal, maupun diagonal) "
        "serta menggabungkan hasil interpolasi 2 arah untuk menangani goresan miring.",
    )

    # =========================================================================
    # DAFTAR PUSTAKA & LAMPIRAN
    # =========================================================================
    refs = [
        "Bertalmio, M., Sapiro, G., Caselles, V., & Ballester, C. (2000). Image Inpainting. Proceedings of SIGGRAPH 2000, 417–424.",
        "Burden, R. L., & Faires, J. D. (2011). Numerical Analysis (9th ed.). Brooks/Cole, Cengage Learning.",
        "Chapra, S. C., & Canale, R. P. (2015). Numerical Methods for Engineers (7th ed.). McGraw-Hill Education.",
        "Gonzalez, R. C., & Woods, R. E. (2018). Digital Image Processing (4th ed.). Pearson.",
        "Press, W. H., Teukolsky, S. A., Vetterling, W. T., & Flannery, B. P. (2007). Numerical Recipes: The Art of Scientific Computing (3rd ed.). Cambridge University Press.",
    ]
    for ref in refs:
        p_ref = p_lampiran.insert_paragraph_before(ref)
        p_ref.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p_ref.paragraph_format.left_indent = Inches(0.35)
        p_ref.paragraph_format.first_line_indent = Inches(-0.35)
        p_ref.paragraph_format.line_spacing = 1.5
        p_ref.paragraph_format.space_before = Pt(0)
        p_ref.paragraph_format.space_after = Pt(4)
        set_paragraph_font(p_ref, size_pt=12)

    add_body_before(
        p_lamp_b,
        "Kode sumber lengkap modul inti yang dibangun secara mandiri (from scratch) dilampirkan "
        "di bawah ini (src/interpolation.py dan src/inpainting.py):",
    )
    add_code_before(p_lamp_b, "# === src/interpolation.py ===\n" + read_src_snippet("src/interpolation.py", 1, 118))
    add_code_before(p_lamp_b, "# === src/inpainting.py ===\n" + read_src_snippet("src/inpainting.py", 1, 160))

    p_b1 = doc.add_paragraph(
        "Seluruh unit test (tests/test_interpolation.py) telah dijalankan dan lulus 6/6 kasus uji "
        "(verifikasi ketepatan polinomial kuadratik eksak, kesetaraan Lagrange dan Newton pada "
        "derajat 5, validasi tabel beda terbagi Newton, seleksi simpul di tepi citra, serta "
        "rekonstruksi citra linier dan metrik PSNR)."
    )
    p_b1.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_b1.paragraph_format.line_spacing = 1.5
    p_b1.paragraph_format.space_after = Pt(6)
    set_paragraph_font(p_b1, size_pt=12)

    p_b2 = doc.add_paragraph(
        "Seluruh hasil keluaran citra restorasi, grafik resolusi tinggi (300 DPI), dan berkas "
        "tabel CSV/JSON tersimpan di direktori results/ pada repositori proyek."
    )
    p_b2.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_b2.paragraph_format.line_spacing = 1.5
    p_b2.paragraph_format.space_after = Pt(6)
    set_paragraph_font(p_b2, size_pt=12)

    # =========================================================================
    # PENATAAN SECTION BREAK, PAGE BREAK & PENOMORAN HALAMAN (POLBAN STANDARD)
    # =========================================================================
    # 1. Cover -> Next Page sebelum Kata Pengantar
    insert_next_page_section_break_before(doc, p_pengesahan)

    # 2. Halaman awal (Daftar Isi, Daftar Gambar, Daftar Tabel mulai halaman baru)
    for front_hdr in [p_daftar_isi, p_daftar_gambar, p_daftar_tabel]:
        front_hdr.paragraph_format.page_break_before = True

    # 3. Next Page Section Break sebelum setiap Bab Utama (agar halaman judul bab di tengah bawah,
    #    halaman isi bab di kanan atas)
    for chap_hdr in [p_bab1, p_bab2, p_bab3, p_bab4, p_bab5, p_dapus, p_lampiran]:
        insert_next_page_section_break_before(doc, chap_hdr)

    # 4. Pastikan seluruh Heading 1 & Heading 2 memakai Times New Roman 12pt Hitam Bold, spasi 1.5
    for p in doc.paragraphs:
        if p.style.name in ("Heading 1", "Heading 2", "Heading 3"):
            p.paragraph_format.line_spacing = 1.5
            p.paragraph_format.space_before = Pt(12 if p.style.name == "Heading 1" else 8)
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.keep_with_next = True
            set_paragraph_font(p, size_pt=12, bold=True)
        elif p.paragraph_format.line_spacing is None:
            p.paragraph_format.line_spacing = 1.5

    # Rapikan font seluruh teks cover & tabel cover menjadi Times New Roman 12pt Hitam
    for i in range(14):
        if i < len(doc.paragraphs):
            set_paragraph_font(doc.paragraphs[i], size_pt=12)
    for row in doc.tables[0].rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                set_paragraph_font(p, size_pt=12)

    # 5. Konfigurasi Nomor Halaman per Section:
    #    Section 0 = Cover (tanpa nomor)
    #    Section 1 = Halaman Awal (Romawi kecil i, ii, iii... di tengah bawah)
    #    Section 2..8 = Bab I s.d. Lampiran (Angka Arab, start=1 di Bab I, lanjut di Bab II..Lampiran;
    #                   halaman pertama tiap Bab di tengah bawah, halaman selanjutnya di kanan atas)
    sections = doc.sections
    configure_section_layout(sections[0], num_fmt=None, different_first_page=True)
    configure_section_layout(sections[1], num_fmt="lowerRoman", start_at=1, all_pages_bottom_center=True)
    for s_idx in range(2, len(sections)):
        configure_section_layout(
            sections[s_idx],
            num_fmt="decimal",
            start_at=1 if s_idx == 2 else None,
            different_first_page=True,
            first_page_bottom_center=True,
            other_pages_top_right=True,
        )

    doc.save(DOCX_OUT_PATH)
    print(f"Laporan terformat rapi berhasil disimpan ke: {DOCX_OUT_PATH}")


if __name__ == "__main__":
    main()
