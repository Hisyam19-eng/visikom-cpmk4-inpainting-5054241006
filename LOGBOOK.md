# Logbook Pengerjaan Tugas CPMK 4

**Nama:** Muhammad Hisyam Al Arby  
**NRP:** `5054241006`  
**Track:** Track I — Image Inpainting (`Telea`, `Navier–Stokes`, `LaMa`) | Mask Persegi (`10%`, `25%`, `40%`)

---

## Catatan Harian / Progres

### 2026-12-12 — Pemahaman Tugas & Pengambilan Data Awal
* **Apa yang dicoba:** Membaca spesifikasi tugas `Tugas_CPMK4_Visi_Komputer.pdf`, menghitung penugasan dari 3 digit terakhir NRP (`5054241006` → `D3=0, D2=0, D1=6`), dan mulai memotret objek pribadi beserta frame kertas NRP.
* **Hasil singkat:** Terambil batch awal foto (`IMG_0546`–`IMG_0555`) menggunakan Apple iPhone 13.
* **Keputusan berikutnya:** Melanjutkan pemotretan hingga genap 10 pasang objek yang variatif (struktur garis, pola berulang, tekstur).

### 2026-12-14 — Verifikasi EXIF, Penataan Dataset, & Hipotesis Pra-Eksperimen
* **Apa yang dicoba:** Sempat memindahkan 20 foto via WhatsApp, lalu dicek menggunakan skrip Python (`PIL.Image.getexif()`). Terdeteksi seluruh 20 foto WhatsApp mengalami kompresi (`1200×1600`) dan kehilangan seluruh tag EXIF (`0/20`). Foto kemudian dipindahkan ulang langsung dari file asli HP ke folder `Exif/` lalu diverifikasi ulang dan dipindahkan ke `data/raw/`.
* **Hasil singkat:** 20 file asli (`4032×3024`, 1,8–4,4 MB) di `data/raw/` terverifikasi memiliki 11 tag EXIF utuh (`Apple iPhone 13`, timestamp asli). Repositori Git diinisialisasi (`81217f3`) dan `HIPOTESIS.md` di-commit sebelum eksperimen (`82365f1`).
* **Keputusan berikutnya:** Menyiapkan `.venv`, mengimplementasikan pipeline, dan menjalankan eksperimen penuh.

### 2026-12-14 (Lanjutan) — Implementasi Pipeline, Perbaikan Unduhan Bobot, & Eksekusi `run_all.py`
* **Apa yang dicoba:** Membangun `.venv`, mengimplementasikan `src/masks.py`, `src/inpainting.py`, `src/metrics.py`, `src/visualization.py`, `run_all.py`, `demo.py`, dan `tests/test_pipeline.py`. Saat menjalankan `scripts/download_weights.py`, URL awal `big-lama.pt` gagal (404), lalu diperbaiki ke rilis `Sanster/models` dengan cadangan Hugging Face. Setelah uji coba 1 citra dan unit test lulus, dijalankan `python run_all.py` untuk seluruh 10 citra × 3 mask (`10%`, `25%`, `40%`) serta *ablation study* `inpaintRadius` (`1, 3, 7, 15, 25`).
* **Hasil singkat:** Seluruh pipeline selesai dijalankan (`1m41s` pada `Darwin arm64`, 8 CPU cores). Rata-rata keseluruhan metrik wilayah mask: LaMa (`PSNR 17.36 dB`, `SSIM 0.5039`, `LPIPS 0.3965`, `1.35 s/citra`), Navier–Stokes (`PSNR 14.52 dB`, `SSIM 0.4333`, `LPIPS 0.7395`, `0.041 s/citra`), Telea (`PSNR 14.35 dB`, `SSIM 0.4367`, `LPIPS 0.7340`, `0.033 s/citra`). Kartu survei blind-test (`results/survey/soal_01..08`) dan grid zoom sudah ter-generate.
* **Keputusan berikutnya:** Mengunggah 8 kartu survei ke Google Form untuk mengumpulkan penilaian subyektif dari ≥ 5 responden, lalu menulis analisis mandiri (perbandingan hipotesis vs. hasil dan ≥ 3 kasus gagal) serta menyiapkan video demo dan slide presentasi template IF.

### 2026-12-22 — Rekap Survei Blind-Test (13 Responden) & Kolase Presentasi
* **Apa yang dicoba:** Mengumpulkan jawaban survei blind-test dari Google Form, mencocokkan suara ke kunci acak `results/survey/survey_answer_key.csv`, serta menyiapkan grafik `results/figures/survey_results.png` dan kolase 10 pasang foto `results/figures/dataset_collage_10_pairs.png` untuk slide presentasi.
* **Hasil singkat:** Terkumpul **13 responden** (total 104 suara pada 8 soal). Hasil rekap: **LaMa = 101 suara (97,12%)**, **Navier–Stokes = 3 suara (2,88%)**, **Telea = 0 suara (0,00%)**.
* **Keputusan berikutnya:** Melengkapi penulisan mandiri Perbandingan Hipotesis vs. Hasil & ≥ 3 Kasus Gagal, membuat video demo (≤ 8 menit), dan menyusun slide `IF_PPT_Template_1` (.pptx dan .pdf) sebelum tenggat 23 Des 2026.

### 2026-12-23 — Uji Web UI pada Citra Baru, Finalisasi Slide Presentasi, & Persiapan Pengumpulan
* **Apa yang dicoba:** Menguji `demo/demo_web.py` pada citra baru di luar dataset (`radius=21 px`, mask 10%) untuk memverifikasi dampak parameter `inpaintRadius`, menyusun dan merapikan 14 slide `Presentasi_CPMK4_5054241006.pptx` dari `Template Slide TC.pptx`, serta memasukkan pengamatan mahasiswa pada perbandingan hasil (Slide 10) dan kasus gagal (Slide 11–12).
* **Hasil singkat:** Seluruh 14 slide presentasi sudah lengkap dan bersih tanpa tumpang tindih; kode dan artefak siap untuk ekspor PDF, rekaman video demo (≤ 8 menit), dan pengumpulan di myITS Classroom.
* **Keputusan berikutnya:** Ekspor `.pptx` ke `.pdf` melalui Microsoft PowerPoint, rekam video demo, dan unggah seluruh berkas ke myITS Classroom sebelum pukul 23.59 WIB.
