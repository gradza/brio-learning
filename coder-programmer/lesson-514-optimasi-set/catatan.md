# Catatan 514 — Optimasi list vs set

## Kenapa beda jauh

- **list**: `x in seen` memindai elemen satu per satu dari awal (linear search).
  Untuk n angka, total perbandingan tumbuh kuadratik — O(n²). Di latihan ini
  `seen` mentok 1.000 elemen, jadi versi list masih selesai; kalau 50.000 angka
  itu semuanya unik, `seen` tumbuh sampai 50.000 dan perbandingannya ~1,25 miliar.
- **set**: `x in seen` menghitung hash `x`, lalu langsung melompat ke bucket-nya.
  Rata-rata O(1) per cek, total O(n) — harganya memori ekstra untuk tabel hash
  dan syarat elemen harus hashable (angka, string, tuple bisa; list/dict tidak).

Angka waktu persisnya ada di output `main.py` (diukur `time.perf_counter` di
mesin ini, bukan klaim dari buku).

## Kapan list tetap masuk akal

- Data kecil (puluhan elemen): overhead hash set tidak terbayar, list lebih
  sederhana dan cache-friendly.
- Urutan penting atau duplikat memang harus dipertahankan — set membuang
  duplikat dan tidak menjamin urutan makna (urutan sisip memang dipertahankan
  CPython, tapi itu bukan kontrak untuk logika bisnis).
- Elemen tidak hashable (mis. list of dict) dan tidak mau repot membuat kunci.
- Akses per indeks / slicing sering dilakukan — set tidak punya indeks.

Aturan praktis: pertanyaan "apakah x sudah ada?" yang diulang di data besar
hampir selalu milik set; list untuk urutan dan koleksi kecil.
