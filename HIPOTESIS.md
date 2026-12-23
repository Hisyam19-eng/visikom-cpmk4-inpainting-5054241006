# Hipotesis Eksperimen Image Inpainting (Pra-Eksperimen)

**Nama:** Muhammad Hisyam Al Arby  
**NRP:** `5054241006`  
**Track:** Track I — Image Inpainting (`Telea` vs. `Navier–Stokes` vs. `LaMa`)  
**Variasi Mask:** Mask persegi rasio luas `10%`, `25%`, dan `40%`  
**Status:** Ditulis dan di-commit **sebelum** menjalankan eksperimen.

---

## 1. Metode Mana yang Diprediksi Unggul secara Keseluruhan?

Secara keseluruhan, **LaMa (*Large Mask Inpainting*)** diprediksi akan mengungguli kedua metode klasik (**Telea** dan **Navier–Stokes**) pada mayoritas metrik kuantitatif (**PSNR, SSIM, LPIPS**) dan penilaian kualitatif responden—terutama ketika ukuran mask membesar ke **25% dan 40%** serta pada citra dengan **struktur global, pola berulang, atau tekstur kompleks**.

Sebaliknya, dari sisi **kecepatan eksekusi (waktu proses per citra)**, metode klasik **Telea** dan **Navier–Stokes** diprediksi jauh lebih cepat (orde puluhan hingga ratusan milidetik di CPU) dibandingkan **LaMa** (yang menjalankan inferensi jaringan saraf FFC).

---

## 2. Kapan Masing-Masing Metode Unggul dan Mengapa?

### A. Mask Kecil (10%) dan Wilayah Latar Halus/Homogen
* **Prediksi:** Pada mask 10% di area latar yang relatif seragam (misalnya dinding polos atau bagian tepi lantai tanpa banyak detail semantik), selisih PSNR dan SSIM antara **Telea**, **Navier–Stokes**, dan **LaMa** diprediksi **relatif tipis**.
* **Alasan Teoritis:** Telea menggunakan *Fast Marching Method* (FMM) untuk mengisi piksel dari batas mask ke dalam berdasarkan rata-rata berbobot piksel tetangga + arah gradien, sedangkan Navier–Stokes menyebarkan *isophote* (garis intensitas konstan) melalui persamaan diferensial parsial (PDE) aliran fluida. Untuk lubang kecil berjarak pendek dari tepi, asumsi kontinuitas lokal masih valid.

### B. Mask Sedang hingga Besar (25% dan 40%) pada Struktur Tegas & Pola Berulang
* **Prediksi:** Pada mask 25% dan 40% yang memotong struktur atau pola berulang (seperti kursi berlubang `IMG_0546`, garis keramik di `IMG_0590`/`IMG_0596`, senar & bodi gitar `IMG_0588`, dan tuts keyboard `IMG_0592`), **Telea dan Navier–Stokes akan mengalami degradasi tajam (blur/smearing dan distorsi arah garis)**, sedangkan **LaMa tetap koheren**.
* **Alasan Teoritis:**
  1. Metode klasik hanya memanfaatkan informasi batas mask secara lokal dan bersifat difusif (menghitung rata-rata berbobot / menyebarkan isophote), sehingga tidak memiliki pemahaman semantik maupun kemampuan sintesis tekstur frekuensi tinggi. Semakin jauh piksel di dalam mask dari batasnya, hasil interpolasi makin kabur (*over-smoothing*) dan membentuk artefak segitiga/radial pada sudut persegi.
  2. **LaMa** menggunakan arsitektur berbasis **Fast Fourier Convolutions (FFC)** yang memiliki *receptive field* seluas seluruh citra sejak lapisan awal, sehingga mampu menangkap pola periodik (seperti lubang kursi, nat keramik, atau tuts keyboard) serta melanjutkan struktur garis panjang secara global. Ditambah *High Receptive Field Perceptual Loss* dan *Adversarial Loss*, LaMa menghasilkan tekstur yang tajam dan realistis (LPIPS jauh lebih rendah/baik), bukan sekadar rata-rata piksel.

### C. Perbandingan Khusus: Telea vs. Navier–Stokes (`cv2.INPAINT_TELEA` vs. `cv2.INPAINT_NS`)
* **Prediksi:** **Navier–Stokes** berpotensi sedikit lebih baik dari **Telea** dalam mempertahankan kelurusan garis tepi (*isophote*) pada mask 10% yang memotong garis lurus sederhana (misalnya tepi keramik/bangku), namun **Telea** diprediksi lebih stabil terhadap *noise* dan sedikit lebih cepat karena berjalan dalam satu *pass* FMM tanpa iterasi PDE penuh. Pada mask 40%, keduanya sama-sama diprediksi gagal menyintesis detail objek/teks (misalnya angka pada kalender `IMG_0594` atau teks layar laptop `IMG_0552`).

---

## 3. Prediksi Kasus Sulit & Potensi Kegagalan
1. **Teks dan Simbol Spesifik (`IMG_0594` kalender, `IMG_0552` layar laptop):** Ketiga metode—termasuk LaMa—tidak bisa "mengetahui" angka/huruf persis yang hilang jika seluruh huruf tertutup mask 25%–40%; Telea/NS akan nge-blur, sementara LaMa berisiko menghasilkan karakter palsu (*hallucination*) atau menghapus teks mengikuti latar.
2. **Tekstur Alami Berbutir (`IMG_0548` serat vinyl kayu, `IMG_0550` dinding hijau kasar):** Telea dan NS akan menghasilkan bercak halus (*blur L2 / diffusion blur*) di area mask karena tidak punya mekanisme sintesis tekstur, sedangkan LaMa diprediksi jauh lebih unggul di LPIPS meskipun PSNR mungkin tidak melonjak drastis karena fase tekstur tidak identik piksel-demi-piksel.
3. **Parameter `inpaintRadius` (Ablation):** Memperbesar `inpaintRadius` pada Telea/NS diprediksi akan memperluas area sampel tepi sehingga warna peralihan makin halus, namun pada radius terlalu besar justru menambah *color bleeding* (warna objek sekitar ikut merembes ke latar) dan memperlambat waktu proses.

---

### Ringkasan Intuisi Awal Mahasiswa
> *"Menurut dugaan awal saya, metode **LaMa** akan menghasilkan kualitas terbaik karena menggunakan pendekatan deep learning yang mampu mempelajari konteks citra untuk memprediksi bagian gambar yang hilang (serupa dengan konsep prediksi citra pada materi deep learning semester sebelumnya). Sementara itu, dua metode lainnya (**Telea** dan **Navier–Stokes**) hanya menggunakan perhitungan matematis klasik tanpa AI—bekerja layaknya seorang pelukis yang sekadar menyapu dan merambatkan warna lokal dari tepi area kosong ke bagian dalam."*

---

## 4. Perbandingan dengan Hasil *(Catatan Pengamatan Mahasiswa)*

* **Prediksi LaMa vs. Metode Klasik Terbukti:** Dugaan awal terbukti kuat baik secara kuantitatif maupun survei (13 responden): **LaMa** menang drastis dengan **101/104 suara (97,12%)** serta rata-rata `PSNR Mask 17,36 dB` dan `LPIPS 0,397` karena pendekatan *deep learning* mampu memprediksi pola dan struktur gambar. Sebaliknya, **Telea** (`14,35 dB`, `LPIPS 0,734`, `0 suara`) dan **Navier–Stokes** (`14,52 dB`, `LPIPS 0,740`, `3 suara`) selalu tertinggal pada kualitas visual karena hanya memakai perhitungan matematis klasik lokal tanpa AI (meskipun unggul jauh di kecepatan: `0,033 s` & `0,041 s` vs. `1,35 s`).
* **Batasan yang Ditemukan (Pengaruh Masking & Base Model):** Meski menang jauh, LaMa tetap mengalami kegagalan ketika area masking terlalu besar atau menutupi detail spesifik (seperti angka pada `09_kalender_dinding`). Apabila ukuran mask lebih kecil, prediksinya jauh lebih baik; keterbatasan *base model* pretrained pada detail teks maupun motif halus juga tampak dari kecenderungan isi area hilang membaur mengikuti warna latar.
