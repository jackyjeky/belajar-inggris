# Uji otomatis

Tiga skrip Playwright. Semuanya membuka `index.html` langsung dari disk — tidak perlu server.

```bash
pip install -r requirements.txt
playwright install chromium     # atau pakai Edge yang sudah ada

python tests/test_smoke.py      # satu pelajaran sampai selesai
python tests/test_reading.py    # pelajaran bacaan: 10 soal, cloze, pemahaman, dikte
python tests/test_fail_path.py  # jalur gagal: nyawa habis, XP tidak bertambah
```

Tanpa mengunduh browser (Windows, Edge terpasang):

```powershell
$env:PW_CHANNEL = "msedge"
```

Setiap skrip berhenti dengan kode 1 kalau ada yang salah, jadi bisa dipakai di CI.
Tangkapan layar hasil uji masuk ke `tests/out/` (tidak ikut di-commit).

Yang diperiksa:

| Uji | Isi |
|---|---|
| `test_smoke` | pelajaran bisa diselesaikan, XP masuk, progres tersimpan di `localStorage`, tidak ada error konsol |
| `test_reading` | pelajaran bacaan tepat 10 soal, semua jawaban benar diterima, unit berikutnya terbuka, tidak meluber di 320px |
| `test_fail_path` | menjawab salah sampai nyawa habis tidak menambah XP dan tidak menandai pelajaran selesai |

Catatan: `test_reading` mengisi `localStorage` lebih dulu supaya unit 5 terbuka tanpa harus menamatkan unit 1–4.
