# L24 Ronde 1 — Workflow Riset Grok Versi Komunitas: SOL (Paper Trading)

**Tanggal:** Sabtu, 21 November 2026 · **Koin:** SOL (Solana)
**Status:** PAPER TRADING SAJA — tidak ada entry uang asli, tidak ada order, tidak ada wallet.

## ⚠️ KEJUJURAN LINGKUNGAN (baca dulu)

Grok dan X **TIDAK bisa diakses langsung dari VM ini**. Workflow di bawah ini dijalankan
dengan **padanan yang jujur**:
- **Langkah 1 (pindai sentimen):** pencarian web publik (browser.search) atas berita/narasi
  SOL hari ini, 21 Nov 2026 — BUKAN timeline X, BUKAN Grok. Sentimen yang tercatat adalah
  sentimen **media/berita**, bukan sentimen X.
- **Langkah 2 (DeepSearch/verifikasi):** verifikasi tiap klaim dari sumber yang bisa
  dijangkau — data chart nyata (klines Binance lokal, skrip `r1_verifikasi_data.py`) dan
  laporan media sekunder yang mengutip sumber primer (SoSoValue, Solana Foundation, Anza).
- **Langkah 3 (jurnal):** ditulis di bawah ini.

Saya **tidak pernah mengklaim memakai Grok atau X** dalam latihan ini.

---

## Langkah 1 — Pindai sentimen (10 menit, dari pencarian web publik)

Nada dominan hari ini: **bearish / extreme fear**, tapi dengan narasi fundamental positif
yang tidak mengangkat harga. Tiga klaim utama yang beredar:

### Klaim A — "ETF SOL spot AS mencatat inflow bersih $11,6 jt pada 17 Nov, mengakhiri
### 24 hari outflow berturut-turut"
- Sumber beredar: CoinStats, CryptoBriefing, TokenPost, CoinPost (mengutip data SoSoValue).
- Rincian yang beredar: BSOL (Bitwise) ≈ $10,8 jt, VSOL (VanEck) ≈ $0,9 jt.

### Klaim B — "Solana Foundation pensiunkan label 'mainnet beta' pada 16 Nov dan adopsi
### Solana 1.0; upgrade Alpenglow 21 Okt memangkas finalitas blok ke ~150 ms"
- Sumber beredar: CoinStats, Pluang; upgrade Alpenglow juga diliput TradingNews.
- Klaim terkait: tidak ada outage jaringan yang dilaporkan 15–19 Nov; Solana mencapai
  1.000 hari tanpa outage pada 2 Nov 2026.

### Klaim C — "Dua whale unstake 2,31 jt SOL (≈ $169,4 jt) dan memindahkannya ke
### Coinbase pada 19 Nov"
- Sumber beredar: CoinStats (artikel 20 Nov 2026), mengutip data on-chain (Lookonchain).

### Klaim harga pendukung (dipakai untuk verifikasi silang)
- "SOL sentuh low 4 bulan $67,41 pada 15 Nov" dan "turun 31,34% dalam 30 hari"
  (CoinStats, 20 Nov 2026).

---

## Langkah 2 — Verifikasi tiap klaim (15 menit)

| Klaim | Status | Bukti |
|---|---|---|
| A. Inflow ETF $11,6 jt, 17 Nov, akhiri 24 hari outflow | **Salah Hitung (tanggal)** | Angkanya benar dan dikonfirmasi banyak sumber (CryptoBriefing, TokenPost, CoinPost, ainvest) — TAPI ada selisih tanggal antar tracker: SoSoValue-based tracker mencatat inflow ≈ $11,7 jt pada **16 Nov** dan **$0 pada 17 Nov** (ainvest, CryptoBriefing sendiri mengakui asterisk ini; Threads @crypto_prvst juga mencatat SOL ETF $0 pada 17 Nov sementara BTC/ETH outflow). Jadi: **jumlahnya benar, tanggalnya diperdebatkan** — tergantung kapan kreasi issuer tercatat. Klaim "17 Nov" tidak bisa dipakai mentah-mentah. |
| B. "Mainnet beta" pensiun 16 Nov + Alpenglow finalitas ~150 ms | **Benar** | Dikonfirmasi lintas sumber independen (CoinStats, Pluang, TradingNews, ChainReport). Alpenglow aktif 21 Okt 2026 konsisten di semua sumber. Status jaringan: ChainReport mencatat blok normal per 21 Nov 01:48 UTC, terakhir halt 6 Feb 2024 (1.018 hari lalu). |
| C. Dua whale unstake 2,31 jt SOL → Coinbase, 19 Nov | **Tidak Terverifikasi** | Hanya ada laporan sekunder (CoinStats) yang mengutip Lookonchain. Saya tidak bisa mengakses X/Lookonchain dari VM ini dan tidak memeriksa data on-chain Solana secara langsung (tidak ada RPC Solana yang dipakai di latihan ini). Angka dan tanggalnya **tidak bisa saya konfirmasi sendiri** — tidak dipakai sebagai dasar keputusan. |
| Harga: low $67,41 pada 15 Nov | **Benar — TAPI BASI** | Data Binance lokal (`r1_verifikasi_data.py`): candle 15 Nov low **persis $67,41**. Namun low itu sudah ditembus: candle 20 Nov low **$67,15**. Klaim yang benar pada 15 Nov sudah kedaluwarsa per 21 Nov. |
| Harga: turun 31,34% dalam 30 hari | **Salah Hitung (angka)** | Data Binance lokal: close 21 Nov $67,85 vs 30 hari lalu $103,65 = **−34,54%**. Arahnya sama (turun besar), tapi persen pastinya bergantung pada acuan waktu/harga tiap sumber. Jangan kutip satu angka sebagai kebenaran mutlak. |

**Data chart nyata (Binance lokal, D1):** close 21 Nov **$67,85**; 7 hari −3,46%;
14 hari −24,45%; 30 hari −34,54%; hanya **$0,70 di atas low 120 hari ($67,15)**;
di bawah EMA 200 aproksimasi (−24,12%; catatan: EMA 200 dari 120 candle saja).
Low 2026 $60,12 (6 Jun) yang disebut media **tidak bisa diverifikasi** dari file lokal
(data mulai 25 Jul) — ditandai Tidak Terverifikasi dari data lokal.

**Ringkasan verifikasi:** dari 3 klaim utama, **1 Benar, 1 Salah Hitung (tanggal),
1 Tidak Terverifikasi**. Klaim harga pendukung: 1 Benar-tapi-basi, 1 Salah Hitung (angka).
Tidak ada satu pun klaim yang lolos bersih tanpa catatan.

---

## Langkah 3 — Jurnal (15 menit)

### Hipotesis
SOL sedang dalam **downtrend kuat multi-minggu** (−34,5% dalam 30 hari, harga menempel
low 120 hari, di bawah EMA 200). Narasi fundamental positif (pensiun "mainnet beta",
Alpenglow, ETF inflow satu hari) **tidak menghentikan penurunan harga** — harga justru
membuat low baru pada 20 Nov ($67,15 < $67,41). Inflow ETF $11,6 jt itu kecil
(≈1% dari aset dana ~$1,03–1,14 miliar) dan tanggalnya diperdebatkan. Hipotesis kerja:
**ini bukan titik balik yang terkonfirmasi; ini pasar yang masih mencari dasar.**

### Keputusan: **TIDAK ENTRY** (paper trading — tidak ada posisi dibuka)
Alasan:
1. Tidak ada konfirmasi pembalikan: harga di bawah EMA 200, membuat low baru, 7 close
   terakhir mayoritas merah.
2. "Katalis positif" yang beredar sudah terbukti lemah: inflow ETF kecil + tanggal
   diperdebatkan; upgrade jaringan tidak mengangkat harga.
3. Klaim whale unstake (potensi tekanan jual) tidak terverifikasi — ketidakpastian,
   bukan alasan entry.
4. Sentimen yang saya pindai BUKAN sentimen X (tidak bisa diakses) — saya tidak punya
   gambaran sentimen ritel yang sebenarnya, jadi tidak ada dasar untuk entry kontrarian.

### Level invalidasi (membatalkan hipotesis "masih downtrend / tidak entry")
- **Close harian di atas $78** (level yang disebut media sebagai pembuka target $80;
  juga di atas close 13 Nov) dengan volume di atas rata-rata → hipotesis downtrend
  melemah, evaluasi ulang untuk entry paper.
- **Close harian di bawah $67,15** (low 20 Nov) → konfirmasi kelanjutan turun;
  target bawah berikutnya $65,80 lalu low 2026 $60,12 (angka media, belum terverifikasi
  dari data lokal).
- Jika harga sideways di $67–$75 selama 3+ hari tanpa low baru → hipotesis berubah
  menjadi "basing", tetap tidak entry sampai ada close di atas $78.

### Risiko (jika keputusan ini salah)
- **Risiko utama:** melewatkan relief rally dari kondisi oversold ekstrem (RSI harian
  dilaporkan ~21, Fear & Greed 10 — angka media, belum saya hitung sendiri dari data
  lokal). Pasar yang oversold bisa memantul tajam tanpa berita.
- **Risiko kedua:** narasi institusional (DTCC tokenisasi 2027, Schroders, CoinGecko)
  bisa jadi katalis lambat yang tidak terlihat di chart harian.
- **Risiko proses:** sentimen saya bukan sentimen X — ada kemungkinan narasi di X
  berbeda jauh dari narasi media. Jurnal ini mencatat keterbatasan itu secara eksplisit.

### Rencana tindak lanjut
- Cek ulang besok: apakah $67,15 bertahan atau ditembus; apakah ada inflow ETF hari
  kedua berturut-turut (yang akan lebih berarti daripada satu hari).
- Jangan entry hanya karena "sudah turun banyak" — itu bukan alasan, itu perasaan.

---

## Verifikasi kuis Ronde 1

- Pertanyaan: "Apa urutan workflow riset Grok versi komunitas yang benar?"
- Opsi indeks 1: "Sentimen X → DeepSearch dan verifikasi → jurnal keputusan dan rencana
  invalidasi" → **BENAR**, sesuai isi pelajaran (langkah 1 pindai sentimen, langkah 2
  DeepSearch/verifikasi, langkah 3 jurnal).
- Opsi lain salah: jurnal dulu (0), beli langsung (2), sentimen saja cukup (3).
