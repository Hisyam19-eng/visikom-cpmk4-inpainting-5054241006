# Tugas CPMK 4 — Computational Photography: Image Inpainting

**Nama:** Muhammad Hisyam Al Arby  
**NRP:** `5054241006`  
**Mata Kuliah:** EA234503 Visi Komputer (ITS)

---

## 1. Penugasan Berbasis 3 Digit Terakhir NRP (`5054241006`)

* **`D1 = 6` (Genap) → Track I: Image Inpainting**
  * Baseline klasik: `cv2.inpaint` Telea (`cv2.INPAINT_TELEA`)
  * Baseline deep learning: LaMa (*Large Mask Inpainting*, pretrained)
* **`D2 = 0` (`0 mod 3 = 0`) → Metode Pembanding Wajib:**
  * Navier–Stokes (`cv2.INPAINT_NS`)
* **`D3 = 0` (`0 mod 3 = 0`) → Variasi Eksperimen Wajib:**
  * Mask persegi dengan rasio luas **10%**, **25%**, dan **40%**

---

## 2. Ketentuan Data & Pernyataan Izin Foto

* Seluruh **10 foto utama + 10 frame pendamping NRP** (`20` file `.JPG` di `data/raw/`) dipotret sendiri menggunakan Apple iPhone 13 dengan metadata **EXIF utuh**.
* **Pernyataan Izin:** Pada foto `IMG_0552.JPG` dan `IMG_0553.JPG` (adegan `04_laptop_meja`), terdapat sebagian lengan/tubuh rekan yang terekam secara tidak sengaja di sudut kiri atas frame. Rekan yang bersangkutan telah mengetahui dan memberikan izin penggunaan foto tersebut untuk keperluan praktikum/evaluasi mata kuliah Visi Komputer ini.

---

## 3. Cara Menjalankan (Reproducibility)

### Instalasi Dependensi & Unduh Bobot Pretrained
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/download_weights.py
```

### Reproduksi Semua Eksperimen, Tabel, & Gambar
```bash
python run_all.py
```

### Live Demo (Input Baru dari Dosen)
```bash
python demo.py --image path/ke/citra.jpg --mask path/ke/mask.png --method all --radius 5
```

### Workflow Interaktif (Jupyter Notebook untuk Demo Visual)
Buka `demo_workflow.ipynb` di VS Code / Jupyter menggunakan kernel `.venv` untuk menjalankan alur *input → proses → output* secara bertahap dengan widget upload foto dan pratinjau visual *inline*.

### Web UI Lokal (Upload Foto & Mask dari Browser)
```bash
python demo_web.py
```
Lalu buka `http://127.0.0.1:7860` untuk mengunggah foto baru, memilih/mengunggah mask, mengubah slider `inpaintRadius`, dan melihat perbandingan hasil secara ringkas.
