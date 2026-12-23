# Pengingat Tagihan CLI

## Masalah
Masalahnya, tagihan bulanan sering terlupa karena tersebar di banyak aplikasi. Proyek ini
mencatat tagihan dalam satu berkas JSON lokal dan menampilkan yang jatuh tempo
dalam 7 hari ke depan, tanpa akun dan tanpa internet.

## Demo
```text
$ python3 pengingat.py tambah "Listrik" 350000 2026-12-25
Tersimpan: Listrik Rp350.000 jatuh tempo 2026-12-25
$ python3 pengingat.py daftar
Listrik  Rp350.000  2026-12-25  (5 hari lagi)
```

## Cara Menjalankan
Butuh Python 3.10+. Tanpa dependensi eksternal.

```bash
python3 pengingat.py tambah "Internet" 299000 2026-12-28
python3 pengingat.py daftar
python3 -m pytest -q
```

## Keputusan Teknis
- Penyimpanan JSON lokal, bukan database, karena data kecil, mudah dicadangkan,
  dan pengguna memegang kendali penuh atas datanya.
- CLI dengan `argparse` dari pustaka standar agar tidak ada dependensi.
- Tanggal disimpan ISO 8601 (`YYYY-MM-DD`) supaya urut secara leksikografis.

## Pengujian
- Tes unit untuk tambah/daftar dan perhitungan hari tersisa.
- Kasus tepi: berkas data belum ada, tanggal lampau, nominal nol.
- Jalankan: `python3 -m pytest -q` (semua hijau saat rilis ini).

## Batasan
- Satu pengguna, satu perangkat; tidak ada sinkronisasi antar-perangkat.
- Belum ada notifikasi otomatis; pengguna harus menjalankan `daftar`.
- Nominal hanya rupiah dan belum mendukung tagihan berulang otomatis.
