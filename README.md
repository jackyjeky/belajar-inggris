# inggris.

Latihan bahasa Inggris bergaya Duolingo, dibuat untuk menyiapkan Duolingo English Test (target 100 untuk IISMA).

Satu file HTML, tanpa dependensi, tanpa internet, tanpa akun. Buka `index.html` di browser mana pun — di laptop atau di HP.

**Versi online:** https://jackyjeky.github.io/belajar-inggris/

![Layar utama](docs/layar-utama.png)

## Isi

- 16 pelajaran dalam 5 bagian: fondasi harian, kampus & akademik, teknologi & karier, klinik DET, bacaan interaktif
- 106 kata + 8 soal baca
- Tipe soal: pilih arti, pilih kata, tulis kata, dengar lalu pilih, tulis yang kamu dengar (dikte), lengkapi kalimat, baca lalu pilih (kata asli vs kata palsu), isi rumpang bacaan, pemahaman bacaan
- 5 nyawa per sesi, XP, runtutan harian, target 40 XP, pelajaran terkunci sampai lulus 60%
- Suara memakai pembaca bawaan browser (Web Speech API), kecepatan bisa diatur

## Catatan

- Progres disimpan di `localStorage` browser itu saja. Ganti browser atau hapus data situs = mulai dari nol.
- Tanpa koneksi internet pun tetap jalan, kecuali suara (tergantung voice yang terpasang di perangkat).
- Materi ada di array `UNITS` dalam `index.html`; menambah pelajaran = menambah satu objek di sana.

## Uji

```bash
pip install -r requirements.txt
python tests/test_smoke.py
```

Tiga skrip Playwright menguji alur selesai, jalur gagal (nyawa habis), dan pelajaran bacaan. Tidak butuh server — `index.html` dibuka langsung dari disk. Rinciannya di `tests/README.md`.

| | |
|---|---|
| ![Isi rumpang](docs/isi-rumpang.png) | ![Pemahaman](docs/pemahaman.png) |

MIT.
