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
* **Hasil singkat:** 20 file asli (`4032×3024`, 1,8–4,4 MB) di `data/raw/` terverifikasi memiliki 11 tag EXIF utuh (`Apple iPhone 13`, timestamp asli). Repositori Git diinisialisasi dan `HIPOTESIS.md` ditulis sebelum eksperimen dijalankan.
* **Keputusan berikutnya:** Melakukan commit `HIPOTESIS.md` dan `LOGBOOK.md` terlebih dahulu, lalu menyiapkan `.venv`, `requirements.txt`, skrip unduh bobot LaMa, dan pipeline `run_all.py`.
