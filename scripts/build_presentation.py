"""Generate the 14-slide presentation from Template Slide TC.pptx (IF ITS template)."""

from pathlib import Path
import pandas as pd
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

TEMPLATE_PATH = Path("Template Slide TC.pptx")
OUT_PPTX = Path("Presentasi_CPMK4_5054241006.pptx")

NAVY = RGBColor(15, 42, 86)
BLUE = RGBColor(0, 102, 178)
DARK = RGBColor(30, 41, 59)
MUTED = RGBColor(71, 85, 105)
WHITE = RGBColor(255, 255, 255)
LIGHT_BG = RGBColor(241, 245, 249)
AMBER_BG = RGBColor(254, 243, 199)
AMBER_BORDER = RGBColor(217, 119, 6)


def remove_existing_slides(prs: Presentation) -> None:
    """Drop sample slides bundled inside Template Slide TC.pptx."""
    xml_slides = prs.slides._sldIdLst
    for sld_id in list(xml_slides):
        rId = sld_id.rId
        prs.part.drop_rel(rId)
        xml_slides.remove(sld_id)


def set_text(
    shape, text: str, size_pt: int = 14, bold: bool = False,
    color: RGBColor = DARK, align=None,
) -> None:
    tf = shape.text_frame
    tf.clear()
    tf.word_wrap = True
    p = tf.paragraphs[0]
    if align is not None:
        p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    run.font.color.rgb = color


def add_bullets(shape, items: list, size_pt: int = 13, space_after: int = 6) -> None:
    tf = shape.text_frame
    tf.clear()
    tf.word_wrap = True
    for i, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        if lead:
            r1 = p.add_run()
            r1.text = lead + " "
            r1.font.bold = True
            r1.font.size = Pt(size_pt)
            r1.font.color.rgb = NAVY
        r2 = p.add_run()
        r2.text = body
        r2.font.size = Pt(size_pt)
        r2.font.color.rgb = DARK


def add_box(slide, left, top, width, height, title: str, lines: list, fill: RGBColor = LIGHT_BG,
            border: RGBColor = None, title_color: RGBColor = NAVY, size_pt: int = 11) -> None:
    box = slide.shapes.add_shape(1, Inches(left), Inches(top), Inches(width), Inches(height))
    box.fill.solid()
    box.fill.fore_color.rgb = fill
    if border is not None:
        box.line.color.rgb = border
        box.line.width = Pt(1.2)
    else:
        box.line.fill.background()

    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.12)
    tf.margin_right = Inches(0.12)
    tf.margin_top = Inches(0.08)
    tf.margin_bottom = Inches(0.08)
    tf.vertical_anchor = MSO_ANCHOR.TOP

    p0 = tf.paragraphs[0]
    p0.space_after = Pt(4)
    r0 = p0.add_run()
    r0.text = title
    r0.font.bold = True
    r0.font.size = Pt(size_pt + 1)
    r0.font.color.rgb = title_color

    for line in lines:
        p = tf.add_paragraph()
        p.space_after = Pt(3)
        r = p.add_run()
        r.text = line
        r.font.size = Pt(size_pt)
        r.font.color.rgb = DARK


def add_styled_table(
    slide, left, top, width, height, headers: list, rows: list,
    font_pt: int = 10, col_widths: list = None,
) -> None:
    shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = shape.table
    if col_widths is not None:
        for j, cw in enumerate(col_widths):
            tbl.columns[j].width = Inches(cw)
    for j, h in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER if j > 0 else PP_ALIGN.LEFT
        r = p.add_run()
        r.text = h
        r.font.bold = True
        r.font.size = Pt(font_pt)
        r.font.color.rgb = WHITE

    for i, row in enumerate(rows):
        bg = WHITE if i % 2 == 0 else LIGHT_BG
        for j, val in enumerate(row):
            cell = tbl.cell(i + 1, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if j > 0 else PP_ALIGN.LEFT
            r = p.add_run()
            r.text = str(val)
            r.font.size = Pt(font_pt)
            r.font.bold = (j == 0)
            r.font.color.rgb = DARK


def build() -> None:
    prs = Presentation(str(TEMPLATE_PATH))
    remove_existing_slides(prs)

    L_COVER = prs.slide_layouts[0]      # Judul Presentasi BG Putih
    L_CONTENT = prs.slide_layouts[7]    # Judul dan Konten
    L_TITLE_ONLY = prs.slide_layouts[8] # TITLE_ONLY
    L_COMPARE = prs.slide_layouts[10]   # Perbandingan Tekstual

    # --- Slide 1: Judul Presentasi ---
    s1 = prs.slides.add_slide(L_COVER)
    set_text(s1.placeholders[0], "Image Inpainting pada Citra Personal", size_pt=30, bold=True, color=NAVY)
    set_text(s1.placeholders[1], "Track I: Image Inpainting (Telea vs. NS vs. LaMa)", size_pt=13, bold=False, color=NAVY, align=PP_ALIGN.CENTER)
    set_text(s1.placeholders[2], "Muhammad Hisyam Al Arby · NRP 5054241006", size_pt=12, bold=True, color=DARK)
    set_text(s1.placeholders[3], "EA234503 Visi Komputer · Teknik Informatika ITS", size_pt=11, bold=False, color=MUTED)

    # --- Slide 2: Penugasan NRP ---
    s2 = prs.slides.add_slide(L_TITLE_ONLY)
    set_text(s2.placeholders[0], "Penugasan Berbasis 3 Digit Terakhir NRP (5054241006)", size_pt=20, bold=True, color=NAVY)
    add_styled_table(
        s2, 0.55, 1.56, 8.9, 2.05,
        ["Komponen", "Nilai NRP", "Aturan", "Penugasan Wajib"],
        [
            ["Track Utama", "D1 = 6 (Genap)", "D1 genap → Track I", "Image Inpainting: Telea (klasik) + LaMa (deep learning)"],
            ["Metode Pembanding", "D2 = 0", "0 mod 3 = 0", "Navier–Stokes (cv2.INPAINT_NS)"],
            ["Variasi Eksperimen", "D3 = 0", "0 mod 3 = 0", "Mask persegi dengan rasio luas 10%, 25%, dan 40%"],
            ["Dataset Personal", "10 + 10 Foto", "EXIF utuh + Frame NRP", "Apple iPhone 13 (4032×3024, 11 tag EXIF utuh)"],
        ],
        font_pt=9.5,
        col_widths=[1.8, 1.5, 1.9, 3.7],
    )
    add_box(
        s2, 0.55, 3.96, 8.9, 0.96,
        "Fokus Evaluasi Track I",
        [
            "• Kuantitatif: PSNR, SSIM, dan LPIPS pada wilayah mask & seluruh citra + waktu proses per citra.",
            "• Kualitatif & Reproducibility: grid perbandingan, zoom batas mask, survei blind-test ≥ 5 responden, ablation, serta 1 perintah python run_all.py.",
        ],
        size_pt=9.5,
    )

    # --- Slide 3: Data Personal (Kolase 10 Foto + Frame NRP) ---
    s3 = prs.slides.add_slide(L_TITLE_ONLY)
    set_text(s3.placeholders[0], "Data Personal: Kolase 10 Foto + 10 Frame NRP", size_pt=20, bold=True, color=NAVY)
    s3.shapes.add_picture("results/figures/dataset_collage_10_pairs.png", Inches(0.48), Inches(1.55), width=Inches(5.35))
    add_box(
        s3, 6.05, 1.58, 3.5, 3.35,
        "Verifikasi Data (data/raw/)",
        [
            "• 20 file .JPG asli (iPhone 13), 11 tag EXIF utuh (4032×3024 px).",
            "• Setiap foto utama disertai 1 foto kertas NRP di lokasi & waktu sama.",
            "• Kondisi sulit terpenuhi:",
            "  - Tekstur: lantai vinyl, dinding hijau kasar.",
            "  - Struktur besar: keramik, bangku kayu, gitar, bingkai lukisan.",
            "  - Pola berulang: kursi berlubang, tuts keyboard, kalender.",
            "• Izin rekan pada 04_laptop_meja tercatat di README.md.",
        ],
        size_pt=10,
    )

    # --- Slide 4: Hipotesis Pra-Eksperimen ---
    s4 = prs.slides.add_slide(L_CONTENT)
    set_text(s4.placeholders[0], "Hipotesis Pra-Eksperimen (Commit 82365f1 · 14 Des 2026)", size_pt=19, bold=True, color=NAVY)
    add_bullets(
        s4.placeholders[1],
        [
            ("Intuisi Awal Mahasiswa:", "Menurut saya, LaMa akan paling baik karena memakai deep learning yang mampu mempelajari pola untuk memprediksi bagian gambar yang hilang (seperti konsep prediksi citra di mata kuliah deep learning sebelumnya), sedangkan Telea & NS hanya memakai hitungan matematis klasik tanpa AI—bekerja layaknya pelukis lokal yang meratakan warna dari tepi."),
            ("Mask Kecil vs. Besar:", "Pada mask 10% di latar seragam selisihnya tipis, namun pada mask 25%–40% yang memotong garis/pola berulang, Telea & NS akan nge-blur dan membentuk artefak silang sementara LaMa tetap koheren."),
            ("Kecepatan Proses:", "Telea dan Navier–Stokes jauh lebih cepat (orde milidetik di CPU) dibanding inferensi jaringan saraf LaMa."),
            ("Prediksi Kasus Sulit & Ablation:", "Teks spesifik (kalender/laptop) berisiko gagal/halusinasi; memperbesar inpaintRadius memperhalus warna tetapi berisiko over-smoothing."),
        ],
        size_pt=12.5,
        space_after=8,
    )

    # --- Slide 5: Metode (Teori & Perbandingan Arsitektur) ---
    s5 = prs.slides.add_slide(L_TITLE_ONLY)
    set_text(s5.placeholders[0], "Metode Inpainting yang Dibandingkan", size_pt=20, bold=True, color=NAVY)
    add_box(
        s5, 0.48, 1.72, 2.9, 3.35,
        "1. Telea (2004)",
        [
            "• Kode: cv2.INPAINT_TELEA",
            "• Pendekatan: Fast Marching Method (FMM) mengisi dari batas mask ke dalam.",
            "• Piksel baru = rata-rata berbobot tetangga dalam radius + arah gradien lokal.",
            "• Parameter: 0 terlatih, inpaintRadius = 5 px.",
        ],
        size_pt=10.5,
    )
    add_box(
        s5, 3.55, 1.72, 2.9, 3.35,
        "2. Navier–Stokes (2001)",
        [
            "• Kode: cv2.INPAINT_NS",
            "• Pendekatan: PDE dinamika fluida untuk merambatkan isophote (garis intensitas konstan).",
            "• Menjaga kelanjutan arah tepi sejajar batas mask.",
            "• Parameter: 0 terlatih, inpaintRadius = 5 px.",
        ],
        size_pt=10.5,
    )
    add_box(
        s5, 6.62, 1.72, 2.9, 3.35,
        "3. LaMa (Suvorov et al., 2022)",
        [
            "• Kode: big-lama.pt (TorchScript)",
            "• Pendekatan: Fast Fourier Convolutions (FFC-ResNet) dengan receptive field global.",
            "• Loss: High Receptive Field Perceptual + Adversarial Loss.",
            "• Parameter: 50,98 juta parameter terlatih.",
        ],
        size_pt=10.5,
    )

    # --- Slide 6: Pipeline & Protokol Evaluasi ---
    s6 = prs.slides.add_slide(L_CONTENT)
    set_text(s6.placeholders[0], "Pipeline Reproducible (run_all.py) & Protokol Evaluasi", size_pt=19, bold=True, color=NAVY)
    add_bullets(
        s6.placeholders[1],
        [
            ("1. Pra-pemrosesan:", "Verifikasi EXIF 20 file di data/raw/, orientasi EXIF otomatis, resize proporsional sisi terpanjang 512 px (512×384 / 384×512, kelipatan 8 untuk LaMa)."),
            ("2. Mask Deterministik:", "Mask persegi dengan rasio luas 10%, 25%, dan 40% di sekitar pusat gambar (seed = 42)."),
            ("3. Eksekusi & Perangkat:", "Telea, Navier–Stokes, dan LaMa dijalankan berurutan pada Darwin arm64 (8 CPU cores, PyTorch CPU)."),
            ("4. Metrik Kuantitatif:", "PSNR, SSIM, dan LPIPS (AlexNet) dihitung pada wilayah mask maupun seluruh citra terhadap foto asli sebelum di-mask, plus waktu proses (detik)."),
            ("5. Evaluasi Kualitatif & Ablation:", "Grid perbandingan, zoom batas mask, survei blind-test 8 soal teracak (13 responden), dan ablation inpaintRadius ∈ {1, 3, 7, 15, 25}."),
        ],
        size_pt=11.0,
        space_after=5,
    )

    # --- Slide 7: Hasil Kuantitatif ---
    s7 = prs.slides.add_slide(L_TITLE_ONLY)
    set_text(s7.placeholders[0], "Hasil Kuantitatif (Rata-rata 10 Foto)", size_pt=20, bold=True, color=NAVY)
    df_sum = pd.read_csv("results/tables/summary_by_method_mask.csv")
    rows_s7 = []
    label_m = {"lama": "LaMa", "ns": "Navier-Stokes", "telea": "Telea"}
    for _, r in df_sum.iterrows():
        rows_s7.append([
            label_m[r["method"]],
            f"{int(r['mask_ratio_pct'])}%",
            f"{r['psnr_mask']:.2f}",
            f"{r['ssim_mask']:.3f}",
            f"{r['lpips_mask']:.3f}",
            f"{r['time_s']:.3f}s",
        ])
    add_styled_table(
        s7, 0.40, 1.55, 4.95, 2.95,
        ["Metode", "Mask", "PSNR↑", "SSIM↑", "LPIPS↓", "Waktu"],
        rows_s7,
        font_pt=8.5,
        col_widths=[1.25, 0.60, 0.78, 0.78, 0.78, 0.76],
    )
    s7.shapes.add_picture("results/figures/metrics_vs_mask_ratio.png", Inches(5.45), Inches(1.85), width=Inches(4.20))

    # --- Slide 8: Hasil Kualitatif & Survei Responden ---
    s8 = prs.slides.add_slide(L_TITLE_ONLY)
    set_text(s8.placeholders[0], "Hasil Kualitatif: Visual, Zoom, & Survei (13 Responden)", size_pt=19, bold=True, color=NAVY)
    s8.shapes.add_picture("results/figures/comparisons/07_bola_keramik_25pct.png", Inches(0.42), Inches(1.62), width=Inches(5.6))
    s8.shapes.add_picture("results/figures/zooms/07_bola_keramik_25pct_zoom.png", Inches(0.42), Inches(3.25), width=Inches(5.6))
    s8.shapes.add_picture("results/figures/survey_results.png", Inches(6.15), Inches(1.70), width=Inches(3.45))
    add_box(
        s8, 6.15, 3.72, 3.45, 1.35,
        "Rekap Blind Test (104 Suara)",
        [
            "• LaMa: 101 suara (97,12%)",
            "• Navier–Stokes: 3 suara (2,88%)",
            "• Telea: 0 suara (0,00%)",
        ],
        size_pt=10,
    )

    # --- Slide 9: Ablation Study ---
    s9 = prs.slides.add_slide(L_TITLE_ONLY)
    set_text(s9.placeholders[0], "Ablation Study: Pengaruh inpaintRadius (Mask 25%)", size_pt=19, bold=True, color=NAVY)
    s9.shapes.add_picture("results/figures/ablation_radius.png", Inches(1.05), Inches(1.48), width=Inches(7.90))
    df_ab = pd.read_csv("results/tables/ablation_radius_summary.csv")
    rows_ns = [
        [int(r["radius"]), f"{r['psnr_mask']:.2f}", f"{r['ssim_mask']:.3f}", f"{r['lpips_mask']:.3f}", f"{r['time_s']*1000:.1f} ms"]
        for _, r in df_ab[df_ab["method"] == "ns"].iterrows()
    ]
    rows_telea = [
        [int(r["radius"]), f"{r['psnr_mask']:.2f}", f"{r['ssim_mask']:.3f}", f"{r['lpips_mask']:.3f}", f"{r['time_s']*1000:.1f} ms"]
        for _, r in df_ab[df_ab["method"] == "telea"].iterrows()
    ]
    add_styled_table(s9, 0.45, 3.72, 4.45, 1.32, ["Telea r", "PSNR↑", "SSIM↑", "LPIPS↓", "Waktu"], rows_telea, font_pt=8.0)
    add_styled_table(s9, 5.10, 3.72, 4.45, 1.32, ["NS r", "PSNR↑", "SSIM↑", "LPIPS↓", "Waktu"], rows_ns, font_pt=8.0)

    # --- Slide 10: Hipotesis vs. Hasil (ISI MANDIRI — sesuai Slide 16) ---
    s10 = prs.slides.add_slide(L_COMPARE)
    set_text(s10.placeholders[0], "Hipotesis vs. Hasil Eksperimen", size_pt=22, bold=True, color=NAVY)
    set_text(s10.placeholders[1], "Hipotesis Awal", size_pt=13, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
    set_text(
        s10.placeholders[2],
        "• LaMa (deep learning): diprediksi paling unggul karena bisa mempelajari konteks untuk memprediksi bagian gambar yang hilang (seperti konsep prediksi citra pada mata kuliah deep learning sebelumnya).\n"
        "• Telea & NS (klasik): hanya hitungan matematis tanpa AI, bekerja seperti pelukis lokal yang meratakan warna dari tepi (cepat, namun rentan blur di mask besar).",
        size_pt=10.0,
        color=WHITE,
        align=PP_ALIGN.LEFT,
    )
    set_text(s10.placeholders[3], "Hasil & Perbandingan", size_pt=13, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
    set_text(
        s10.placeholders[4],
        "• Terbukti: LaMa menang drastis di metrik (17.36 dB, LPIPS 0.397) & survei (97,1% / 101 suara) berkat deep learning; Telea (0.033s) & NS (0.041s) cepat, tapi visualnya selalu tertinggal karena matematis klasik.\n"
        "• Catatan kegagalan: LaMa tetap bisa gagal akibat masking terlalu besar & batasan base model (detail/motif membaur ke latar).",
        size_pt=9.8,
        color=WHITE,
        align=PP_ALIGN.LEFT,
    )

    # --- Slide 11: Kasus Gagal 1 & 2 (Gambar + Placeholder Mandiri) ---
    s11 = prs.slides.add_slide(L_TITLE_ONLY)
    set_text(s11.placeholders[0], "Kasus Gagal 1 & 2: Kalender Dinding & Gitar Akustik", size_pt=18.5, bold=True, color=NAVY)
    s11.shapes.add_picture("results/figures/comparisons/09_kalender_dinding_25pct.png", Inches(0.42), Inches(1.58), width=Inches(5.65))
    s11.shapes.add_picture("results/figures/comparisons/06_gitar_akustik_25pct.png", Inches(0.42), Inches(3.22), width=Inches(5.65))
    add_box(
        s11, 6.20, 1.58, 3.35, 1.58,
        "Kasus 1: 09_kalender_dinding (25%)",
        [
            "• Gejala: Telea & NS blur silang karena murni hitungan matematis lokal (kalah telak di survei); LaMa menyusun tabel, tapi angka/teksnya acak.",
            "• Penyebab: Mask 25% terlalu besar menutupi detail angka, ditambah keterbatasan base model pretrained LaMa pada teks/motif spesifik (serupa kasus motif lain yang membaur ke latar).",
            "• Perbaikan: Perkecil area mask atau pakai model yang lebih peka detail teks/motif.",
        ],
        fill=LIGHT_BG, border=NAVY, title_color=NAVY, size_pt=8.3,
    )
    add_box(
        s11, 6.20, 3.26, 3.35, 1.58,
        "Kasus 2: 06_gitar_akustik (25%)",
        [
            "• Gejala: Telea & NS putus membentuk blur silang (L2); pada LaMa, lubang suara gitar hilang dan bentuk bodi menyempit/berubah.",
            "• Penyebab: Faktor utama ukuran masking 25% terlalu besar menutupi ciri utama tengah gitar, sehingga base model kekurangan konteks untuk memprediksi struktur asli.",
            "• Perbaikan: Gunakan mask lebih kecil atau penuntun struktur/tepi.",
        ],
        fill=LIGHT_BG, border=NAVY, title_color=NAVY, size_pt=8.3,
    )

    # --- Slide 12: Kasus Gagal 3 & 4 ---
    s12 = prs.slides.add_slide(L_TITLE_ONLY)
    set_text(s12.placeholders[0], "Kasus Gagal 3 & 4: Keyboard (40%) & Kursi Berlubang (25%)", size_pt=18.5, bold=True, color=NAVY)
    s12.shapes.add_picture("results/figures/comparisons/08_keyboard_musik_40pct.png", Inches(0.42), Inches(1.58), width=Inches(5.65))
    s12.shapes.add_picture("results/figures/comparisons/01_kursi_berlubang_25pct.png", Inches(0.42), Inches(3.22), width=Inches(5.65))
    add_box(
        s12, 6.20, 1.58, 3.35, 1.58,
        "Kasus 3: 08_keyboard_musik (40%)",
        [
            "• Gejala: Telea & NS blur silang gelap-terang; LaMa menghasilkan permukaan abu-abu miring kabur (ghosting) pada tuts & bodi.",
            "• Penyebab: Mask 40% terlalu besar memakan hampir seluruh objek keyboard dan laptop, sehingga konteks lokal/global tidak cukup untuk merekonstruksi detail tuts.",
            "• Perbaikan: Batasi rasio mask atau gunakan model generatif berpanduan konteks lebih kuat.",
        ],
        fill=LIGHT_BG, border=NAVY, title_color=NAVY, size_pt=8.3,
    )
    add_box(
        s12, 6.20, 3.26, 3.35, 1.58,
        "Kasus 4 (Tambahan): 01_kursi_berlubang",
        [
            "• Gejala: Telea & NS blur X; LaMa menghasilkan dudukan kursi mulus namun lubang kecil di tengah menghilang/membaur ke latar.",
            "• Penyebab: Mask 25% menutup mayoritas area berlubang dan keterbatasan base model pretrained untuk menjaga motif berulang berfrekuensi tinggi.",
            "• Perbaikan: Perkecil mask atau tambahkan mekanisme attention/tekstur berulang.",
        ],
        fill=LIGHT_BG, border=NAVY, title_color=NAVY, size_pt=8.3,
    )

    # --- Slide 13: Deklarasi AI ---
    s13 = prs.slides.add_slide(L_TITLE_ONLY)
    set_text(s13.placeholders[0], "Deklarasi Penggunaan AI (AI_DECLARATION.md)", size_pt=19, bold=True, color=NAVY)
    add_styled_table(
        s13, 0.45, 1.65, 9.1, 1.9,
        ["Alat & Tujuan", "Bagian dari AI", "Kontrol & Perubahan Mahasiswa"],
        [[
            "Antigravity (Gemini)\nPenulisan kode, debugging, & tata bahasa hipotesis awal",
            "Kerangka src/*.py, run_all.py, demo/*, tests/, & penyuntingan ejaan paragraf intuisi awal",
            "Verifikasi NRP (5054241006), potret & transfer EXIF utuh, audit metrik, serta penulisan mandiri analisis gagal & perbandingan hasil.",
        ]],
        font_pt=10,
    )
    add_box(
        s13, 0.45, 3.68, 9.1, 1.38,
        "Contoh Kesalahan AI yang Dideteksi & Diperbaiki (Wajib)",
        [
            "• Kesalahan: URL awal unduhan bobot LaMa di scripts/download_weights.py (commit 9cee87f) gagal dengan HTTP 404 Not Found.",
            "• Deteksi & Perbaikan: Terdeteksi saat eksekusi skrip unduhan; diperbaiki ke mirror aktif Sanster/models + cadangan Hugging Face serta pre-cache LPIPS AlexNet.",
        ],
        size_pt=10,
    )

    # --- Slide 14: Kesimpulan, Etika, & Referensi ---
    s14 = prs.slides.add_slide(L_CONTENT)
    set_text(s14.placeholders[0], "Kesimpulan, Etika Data, & Referensi", size_pt=20, bold=True, color=NAVY)
    add_bullets(
        s14.placeholders[1],
        [
            ("Kesimpulan Utama:", "LaMa unggul jauh pada kualitas rekonstruksi (PSNR 17,36 dB, SSIM 0,504, LPIPS 0,397) dan dipilih 97,12% suara responden (101/104), sedangkan Telea (0,033 s) & NS (0,041 s) unggul ~35–40× pada kecepatan CPU."),
            ("Trade-off Parameter (Ablation):", "Memperbesar inpaintRadius pada metode klasik meningkatkan PSNR tipis tetapi memperburuk ketajaman perseptual (LPIPS) dan waktu proses."),
            ("Etika Data:", "100% data wajib dipotret sendiri (EXIF utuh, frame NRP), izin rekan pada 04_laptop_meja tertulis di README.md, tanpa foto AI generatif."),
            ("Referensi:", "Telea (JGT 2004); Bertalmío et al. (CVPR 2001, Navier–Stokes); Suvorov et al. (WACV 2022, LaMa); Zhang et al. (CVPR 2018, LPIPS)."),
        ],
        size_pt=11.5,
        space_after=7,
    )

    prs.save(str(OUT_PPTX))
    print(f"[OK] Saved {OUT_PPTX} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    build()
