# Panduan Survei Kualitatif (Google Form — ≥ 5 Responden)

Sesuai **Slide 14** (*Evaluasi kualitatif*):
> *"Penilaian subyektif oleh ≥ 5 responden: urutan diacak, pilih hasil paling realistis, laporkan jumlah suara"*

Setelah `python run_all.py` selesai, folder `results/survey/` akan berisi:
* `soal_01_*.png` s.d. `soal_08_*.png` — masing-masing sudah berbentuk grid **`Input (Area Hilang / Mask) | Option A | Option B | Option C`** dengan urutan metode yang **diacak otomatis**.
* `survey_answer_key.csv` — tabel kunci jawaban rahasia (Option A/B/C itu metode apa untuk tiap soal). **Jangan dibagikan ke responden!**

### Cara Membuat Google Form dengan Cepat
1. Buat Google Form baru berjudul: *Survei Evaluasi Visual Image Inpainting (Visi Komputer)*.
2. Untuk setiap file `soal_01_*.png` s.d. `soal_08_*.png`:
   * Klik **Add Image**, unggah gambar `soal_XX_*.png`.
   * Tambahkan pertanyaan **Multiple Choice (Wajib diisi)**: *"Soal X: Hasil mana yang terlihat paling realistis?"*
   * Pilihan jawaban: `Option A`, `Option B`, `Option C`.
3. Bagikan tautan Google Form ke minimal **5 responden** (teman kuliah/kos).
4. Setelah terkumpul ≥ 5 responden, cocokkan suara `Option A / B / C` dengan `results/survey/survey_answer_key.csv` untuk melaporkan total suara masing-masing metode (**Telea**, **Navier–Stokes**, **LaMa**) di presentasi!
