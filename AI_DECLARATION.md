# Deklarasi Penggunaan AI (`AI_DECLARATION.md`)

**Nama:** Muhammad Hisyam Al Arby  
**NRP:** `5054241006`  
**Track:** Track I — Image Inpainting (`Telea`, `Navier–Stokes`, `LaMa`)

---

## 1. Catatan Kepatuhan Kebijakan AI (Slide 16)
* **Foto data wajib:** Seluruh 10 foto utama + 10 frame NRP di `data/raw/` adalah foto asli kamera iPhone 13 dengan EXIF utuh (tanpa AI generatif).
* **Analisis kasus gagal & perbandingan hipotesis vs. hasil:** Ditulis mandiri oleh mahasiswa tanpa menggunakan AI (menggunakan `ANALISIS_MANDIRI_TEMPLATE.md`).
* **Kode & pemahaman materi:** AI hanya digunakan sebagai asisten penulisan kode, debugging, serta diskusi teori agar mahasiswa mampu menjelaskan seluruh baris kode saat *live demo*.

---

## 2. Tabel Penggunaan Alat AI

| Alat | Tujuan | Prompt Utama | Bagian dari AI | Yang Anda Ubah & Alasannya |
|---|---|---|---|---|
| Antigravity (Gemini) | Memahami spesifikasi tugas & membangun struktur repositori (`src/`, `run_all.py`, `demo.py`, `scripts/download_weights.py`) | *"tolong baca dulu pdf ini dan pahami tugasnya"*, *"GASS kerjainn"* | Kerangka modul `src/masks.py`, `src/inpainting.py`, `src/metrics.py`, `src/visualization.py`, `run_all.py`, `demo.py`, `tests/test_pipeline.py` | Memverifikasi kecocokan NRP (`5054241006` → `D3=0, D2=0, D1=6`), memindahkan ulang foto asli dari HP agar EXIF utuh, memeriksa skala hasil & metrik tiap metode, dan menguji CLI `demo.py` serta unit test. |

---

## 3. Contoh Ketika Saran AI Salah / Kurang Tepat (Wajib ≥ 1)

1. **URL Unduhan Bobot Pretrained LaMa pada `scripts/download_weights.py` Mengembalikan Error HTTP 404**
   * **Kesalahan AI:** Pada versi awal `scripts/download_weights.py` (commit `9cee87f`), AI menuliskan URL tunggal `https://github.com/enesmsalti/simple-lama-inpainting/releases/download/v0.1.0/big-lama.pt`.
   * **Cara mendeteksi:** Terdeteksi langsung saat menjalankan skrip unduhan (`python scripts/download_weights.py`), yang memunculkan `requests.exceptions.HTTPError: 404 Client Error: Not Found`.
   * **Cara memperbaiki:** Menelusuri sumber rilis `big-lama.pt` yang aktif, lalu mengganti URL menjadi daftar *mirror* (`Sanster/models/releases/download/add_big_lama/big-lama.pt` dengan cadangan Hugging Face `fashn-ai/LaMa/resolve/main/big-lama.pt`) serta menambahkan *pre-caching* model AlexNet LPIPS agar `download_weights.py` menyiapkan seluruh bobot sebelum `run_all.py` dijalankan.
