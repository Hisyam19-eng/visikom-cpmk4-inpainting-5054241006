# Panduan Live Demo & Tanya Jawab (Bobot 50% — K1)

Dokumen ini adalah ringkasan teknis alur kode Anda sendiri untuk persiapan **Live Demo Unseen Input (±4 menit)** dan **Tanya Jawab (±6 menit)** di hadapan dosen.

---

## 1. Perintah Cepat Saat Live Demo (CLI & Notebook)

### Opsi A — Web UI Upload Lokal (`demo/demo_web.py`, Paling Praktis untuk Upload Foto Baru)
Jalankan:
```bash
source .venv/bin/activate
python demo/demo_web.py
```
Buka `http://127.0.0.1:7860` di browser untuk langsung mengunggah foto & mask (atau pilih mask kotak otomatis 10%/25%/40%), geser slider `inpaintRadius`, dan lihat hasil ringkasnya.

### Opsi B — Notebook Interaktif (`demo/demo_workflow.ipynb`, cocok untuk Video Demo & Inspeksi Per Sel)
Buka [demo_workflow.ipynb](file:///Users/user/Documents/ITS%20SEMS5/VISIKOM/tugas%20akhir/demo/demo_workflow.ipynb) dengan kernel `.venv` (`Python (.venv Visikom)`), unggah foto lewat widget upload di Sel 1 (atau langsung jalankan pakai foto sampel), lalu jalankan sel demi sel.

### Opsi C — Argumen CLI (`demo/demo.py`, wajib siap sesuai Slide 19)
Jika dosen memberikan citra baru (`<img_path>`) dan mask baru (`<mask_path>`):

```bash
source .venv/bin/activate
python demo/demo.py --image <img_path> --mask <mask_path> --method all --radius 5
```

Jika dosen meminta mengubah **1 parameter** (misalnya `radius` atau `method` atau `max-side`):
```bash
# Ubah inpaintRadius pada Telea & Navier-Stokes (misal dari 5 ke 15):
python demo/demo.py --image <img_path> --mask <mask_path> --method all --radius 15

# Jalankan ukuran asli tanpa resize:
python demo/demo.py --image <img_path> --mask <mask_path> --method all --radius 5 --max-side 0
```
Output langsung tersimpan di `results/live_demo/`:
* `input_masked.png`
* `output_telea.png`, `output_ns.png`, `output_lama.png`
* `comparison_grid.png` (grid perbandingan berdampingan)

---

## 2. Penjelasan Fungsi Inti (Untuk Tanya Jawab & Video Demo)

1. **`src/masks.py` → `generate_square_mask(height, width, area_ratio, rng)`**
   * Menghitung panjang sisi persegi: $s = \text{round}(\sqrt{\text{area\_ratio} \times H \times W})$ agar luas area yang hilang tepat `10%`, `25%`, atau `40%` dari total piksel citra.
   * Menaruh persegi di sekitar pusat gambar dengan *jitter* acak yang dikunci `rng` (*seed* = `42`), mengembalikan `mask_uint8` (`255` = area hilang, `0` = area diketahui) dan koordinat `(y1, x1, y2, x2)`.

2. **`src/inpainting.py` → `inpaint_telea` & `inpaint_ns`**
   * Konversi RGB → BGR (karena OpenCV memakai urutan BGR).
   * **`cv2.INPAINT_TELEA`:** Memakai *Fast Marching Method* (FMM) dari tepi mask ke dalam; setiap piksel kosong diisi rata-rata berbobot tetangga diketahui dalam lingkaran berjari-jari `inpaintRadius` dengan pembobotan arah gradien.
   * **`cv2.INPAINT_NS`:** Memakai pendekatan PDE dinamika fluida Navier–Stokes untuk merambatkan garis intensitas konstan (*isophote*) sejajar tepi mask ke dalam area hilang.
   * **Dampak perubahan parameter `--radius` (`inpaintRadius`):**
     * *Radius kecil (1–3):* Lebih tajam di tepi lokal, tapi transisi warna bisa patah/kasar jika ada *noise* di batas mask.
     * *Radius besar (15–25):* Area sampel makin luas → transisi makin halus tetapi memicu *over-smoothing* (blur) dan *color bleeding* (warna objek tetangga merembes masuk) serta memperlambat waktu eksekusi.

3. **`src/inpainting.py` → `LamaInpainter.__call__`**
   * Normalisasi gambar ke float `[0, 1]` bentuk `(1, 3, H, W)` dan mask biner ke `{0.0, 1.0}` bentuk `(1, 1, H, W)`.
   * `_pad_to_modulo(..., 8)` mem-pad sisi bawah & kanan dengan `mode="reflect"` agar tinggi & lebar habis dibagi 8 (syarat downsampling/upsampling encoder-decoder LaMa).
   * Inferensi `self.model(img_pad, mask_pad)` memakai arsitektur *Fast Fourier Convolution* (FFC) yang langsung memiliki *receptive field* global (spektral FFT + konvolusi spasial).
   * Hasil dipotong kembali ke `(H, W)`, diklip ke `[0, 255]`, lalu piksel di luar mask dipertahankan persis dari citra asli (*compositing* biner).

4. **`src/metrics.py` → `InpaintingEvaluator.evaluate`**
   * Menghitung **PSNR**, **SSIM**, dan **LPIPS** pada **2 cakupan** sesuai ketentuan Track I:
     * **Seluruh citra (`*_full`)**: membandingkan citra penuh hasil rekonstruksi dengan citra asli.
     * **Wilayah mask (`*_mask`)**: PSNR dihitung hanya dari MSE piksel di dalam mask (`mask > 127`); SSIM diambil dari rata-rata peta SSIM pada piksel di dalam mask; LPIPS dihitung pada *bounding box* area mask (minimal `32×32` piksel agar valid untuk jaringan AlexNet LPIPS).
