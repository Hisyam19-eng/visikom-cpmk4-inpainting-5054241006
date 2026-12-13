# Deklarasi Penggunaan AI (`AI_DECLARATION.md`)

**Nama:** Muhammad Hisyam Al Arby  
**NRP:** `5054241006`  
**Track:** Track I — Image Inpainting (`Telea`, `Navier–Stokes`, `LaMa`)

---

## 1. Catatan Kepatuhan Kebijakan AI (Slide 16)
* **Foto data wajib:** Seluruh 10 foto utama + 10 frame NRP di `data/raw/` adalah foto asli kamera iPhone 13 dengan EXIF utuh (tanpa AI generatif).
* **Analisis kasus gagal & perbandingan hipotesis vs. hasil:** Ditulis mandiri oleh mahasiswa tanpa menggunakan AI.
* **Kode & pemahaman materi:** AI hanya digunakan sebagai asisten penulisan kode, debugging, serta diskusi teori agar mahasiswa mampu menjelaskan seluruh baris kode saat *live demo*.

---

## 2. Tabel Penggunaan Alat AI

| Alat | Tujuan | Prompt Utama | Bagian dari AI | Yang Anda Ubah & Alasannya |
|---|---|---|---|---|
| Antigravity (Gemini) | Memahami spesifikasi tugas & merancang struktur repositori (`data/raw/`, `src/`, `run_all.py`, `demo.py`) | *"tolong baca dulu pdf ini dan pahami tugasnya"* & *"GASS kerjainn"* | Struktur modul `src/masks.py`, `src/inpainting.py`, `src/metrics.py`, `src/visualization.py`, `run_all.py`, `demo.py`, `scripts/download_weights.py` | Memeriksa ulang kecocokan NRP (`5054241006` → `D3=0, D2=0, D1=6`), memverifikasi metadata EXIF foto asli, meninjau tiap fungsi sebelum *live demo*, dan menyesuaikan parameter/mask sesuai kebutuhan evaluasi. |

---

## 3. Contoh Ketika Saran AI Kurang Tepat / Perlu Diperbaiki (Wajib ≥ 1)

*(Catatan: lengkapi atau tambahkan juga temuan pribadi saat Anda menguji/meninjau kode di bawah ini!)*

1. **Contoh temuan saat implementasi & verifikasi:**
   * **Masalah yang muncul:** *(Akan dicatat berdasarkan temuan nyata saat pengujian pipeline — misalnya perbedaan skala output tensor TorchScript LaMa `[0, 1]` vs `[0, 255]`, isu EXIF WhatsApp pada batch transfer pertama, atau ketidakstabilan `torch.fft` pada backend MPS macOS).*
   * **Cara mendeteksi:** *(Melalui pengecekan EXIF dengan `PIL.Image.getexif()`, inspeksi visual output, dan pengujian skrip secara bertahap).*
   * **Cara memperbaiki:** *(Jelaskan perbaikan konkret yang dilakukan di kode/data).*
