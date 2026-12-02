# Pelajaran 8 — Putaran 3: Skenario Breakdown BTC/USDT — Rencana Tertulis SEBELUM Kejadian

Space: Trading Kripto · 2026-11-20 · Jalur: AI, Grok, On-chain & Keamanan

Variasi dari putaran 1 (checklist long/umum BTC) dan putaran 2 (checklist
ETH): putaran 3 menyusun **rencana skenario** — apa yang dilakukan JIKA
support 61.230 jebol. Intinya: rencana ditulis sebelum kejadian, supaya
keputusan tidak dibuat dalam keadaan panik saat harga jatuh.

> CATATAN JUJUR: Grok TIDAK diakses langsung dari environment ini.
> Skenario disusun dari materi pelajaran dan dihitung dari data chart
> NYATA BTC/USDT (Binance public REST, 2026-11-20 19:44 WIB; harga
> ±61.560 USDT; low 30 hari 61.230; ATR(14) D1 2.624). Verifikasi dan
> batas-batas AI ada di review3_verifikasi.txt.

## Skenario: support 61.230 jebol

### 1. Pemicu (trigger) — harus SEMUA terpenuhi
- [ ] T1. **Close H1 DI BAWAH 61.230** — bukan wick. Wick di bawah lalu
      close kembali di atas = bukan breakdown, itu stop-hunt.
- [ ] T2. Candle H1 yang breakdown ditutup dengan body yang jelas
      (bukan doji kecil di bawah garis).
- [ ] T3. Volume candle breakdown tidak jauh di bawah rata-rata
      (volume 24 jam terakhir 23.355 BTC / 3,83 juta trade — breakdown
      tanpa volume patut dicurigai).

### 2. Konfirmasi (setelah trigger)
- [ ] K1. Retest: harga naik kembali ke 61.230 dan DITOLAK (61.230
      berubah dari support menjadi resistance). Ini konfirmasi terkuat.
- [ ] K2. Struktur M15 setelah breakdown: lower high / lower low yang
      berlanjut, bukan langsung V-shape balik ke atas.
- [ ] K3. BTC dan ETH bergerak searah (keduanya breakdown) — kalau hanya
      BTC yang jatuh sementara ETH bertahan, sinyalnya lebih lemah.

### 3. Rencana trade (paper saja) — tiga cara menghitung target, ketiganya bertemu
- Entry : 61.200 (tepat di bawah 61.230, setelah T1 terpenuhi)
- SL    : 62.650 (di atas high 20 Nov 62.639,52 + buffer) → risiko 1.450
- Target cara A (R:R 1:2): 61.200 − 2×1.450 = **58.300**
- Target cara B (proyeksi 1× ATR harian): 61.230 − 2.624 = **58.606**
- Target cara C (proyeksi lebar range H1 61.230–64.195 = 2.965):
  61.230 − 2.965 = **58.265**
- Ketiga cara bertemu di kisaran **58.265–58.606** — target yang dihitung
  tiga cara berbeda dan hasilnya berdekatan lebih bisa dipercaya daripada
  satu angka karangan. (Tetap dicatat: tidak ada support historis teruji
  di sana dalam 30 hari data — ini proyeksi, bukan zona.)
- Ukuran posisi (modal paper 10.000 USDT, risiko 1% = 100 USDT):
  100 ÷ 1.450 = 0,069 BTC (notional ±4.224 USDT).

### 4. Skenario gagal (fakeout) — apa yang dilakukan
- [ ] F1. Kalau harga wick di bawah 61.230 tapi close H1 kembali di atas
      → BATALKAN rencana short; itu peringatan bahwa level sedang diuji,
      bukan ditembus. (Catatan: candle M15 12:00 UTC 20 Nov sudah
      menyentuh 61.230,00 persis lalu memantul — level ini sudah dites
      hari ini.)
- [ ] F2. Kalau sudah entry lalu harga reclaim 61.230 dan close H1 di
      atasnya → keluar sesuai SL (62.650) atau lebih cepat; jangan
      menambah posisi (no averaging down).
- [ ] F3. Kalau breakdown terjadi tapi tanpa retest dan harga langsung
      jatuh vertikal → JANGAN kejar (no FOMO-chasing). Entry yang
      terlewat bukan kerugian; entry yang dipaksakan adalah kerugian.

### 5. Yang TIDAK ada dalam rencana ini (harus diakui)
- Tidak ada analisis berita/makro: kenapa harga jatuh tidak dijawab
  oleh chart.
- Tidak ada data on-chain / funding rate / ETF flow dalam rencana ini.
- Tidak ada keputusan "entry sekarang" — rencana ini hanya berlaku JIKA
  trigger terjadi; sampai saat itu statusnya MENUNGGU (sama seperti
  putaran 1: NO TRADE).
