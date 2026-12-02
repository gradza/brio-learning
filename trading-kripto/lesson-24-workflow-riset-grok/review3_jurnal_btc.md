# L24 Ronde 3 (REVIEW) — Workflow Riset Grok Versi Komunitas: BTC (Paper Trading)

**Tanggal:** Sabtu, 21 November 2026 · **Koin BERBEDA dari Ronde 1 (SOL) dan Ronde 2
(ETH):** BTC
**Status:** PAPER TRADING SAJA — tidak ada entry uang asli, tidak ada order, tidak ada wallet.

## ⚠️ KEJUJURAN LINGKUNGAN
Grok dan X **TIDAK bisa diakses langsung dari VM ini**. Padanan jujur yang dipakai:
sentimen dari pencarian web publik (bukan timeline X, bukan Grok); verifikasi dari data
chart nyata (klines Binance lokal, skrip `r3_verifikasi_data.py`) dan laporan media
sekunder yang mengutip sumber primer (Farside, CoinGlass, Koyfin). Saya **tidak pernah
mengklaim memakai Grok atau X**.

---

## Langkah 1 — Pindai sentimen (10 menit, dari pencarian web publik)

Nada dominan: **bearish / de-risking institusional**. Tiga klaim utama yang beredar:

### Klaim A — "ETF BTC spot AS outflow $582,3 jt pada 19 Nov; IBIT BlackRock $541,1 jt,
### rekor harian terbesar sejak peluncuran; total November $3,47 miliar"
- Sumber beredar: TradingView/CryptoBriefing, CryptoNews, KuCoin, Stocktwits, crypto.news,
  FXStreet — semuanya mengutip Farside Investors.
- Rincian beredar: FBTC −$45,9 jt, ARKB −$31,3 jt, GBTC −$13,9 jt, MSBT +$49,6 jt
  (satu-satunya inflow); outflow 12 dari 14 sesi perdagangan November.

### Klaim B — "BTC turun >20% di November; 16 hari berturut-turut tanpa higher high;
### menuju penurunan mingguan ke-7 berturut-turut, terpanjang sejak 2022"
- Sumber beredar: TradingView, KuCoin (analis TedPillows via X), Stocktwits (data Koyfin).

### Klaim C — "BTC sentuh low 4,5 bulan $61.225 pada 20 Nov"
- Sumber beredar: KuCoin, crypto.news ("low $61.273"), TradingView ("intraday low
  $58.678–$59.540" — angka yang berbeda-beda antar sumber).

---

## Langkah 2 — Verifikasi tiap klaim (15 menit)

| Klaim | Status | Bukti |
|---|---|---|
| A. Outflow ETF $582,3 jt (19 Nov), IBIT $541,1 jt rekor, total Nov $3,47 miliar | **Benar** | Dikonfirmasi **6 sumber independen** (TradingView, CryptoNews, KuCoin, Stocktwits, crypto.news, FXStreet) yang semuanya mengutip Farside — dan rinciannya konsisten antar sumber (IBIT $541,1 jt; FBTC $45,9 jt; ARKB $31,3 jt; total $582,3 jt; 12 dari 14 sesi negatif). FXStreet menambahkan deret hariannya: $239,9 jt (17 Nov), $306,5 jt (18 Nov), $582,3 jt (19 Nov) — konsisten dan saling menguatkan. Ini klaim yang **paling kuat** di antara semua klaim hari ini. |
| B. Turun >20% di Nov; 16 hari tanpa higher high; penurunan mingguan ke-7 | **Benar** | Data Binance lokal (`r3_verifikasi_data.py`): close 1 Nov $78.354 → close 21 Nov $58.316,61 = **−25,57% MTD** (>20% ✓). Hari tanpa higher high: **17 hari** berakhir 21 Nov (media menyebut 16 hari per 20 Nov — konsisten, bertambah 1 hari). Close Jumat berurutan: $82.635,55 (9 Okt) → $81.615,64 → $81.189,43 → $77.368,77 → $75.844 → $68.314 → $58.951,51 (20 Nov) — **7 penurunan mingguan berturut-turut** ✓. |
| C. Low 4,5 bulan $61.225 pada 20 Nov | **Salah Hitung (angka sudah basi)** | Data Binance lokal (hari penuh): candle 20 Nov O $61.986,73 H $62.639,52 **L $57.778,35** C $58.951,51. Low sebenarnya **$57.778,35 — $3.447 di bawah** klaim media. Artikel media ditulis saat harga masih ~$61.500; penurunan besar terjadi kemudian di hari yang sama. Klaimnya "benar pada jam penulisan, salah pada hari penuh" — pelajaran klasik: **berita intraday cepat basi; selalu cek candle harian penuh.** (TradingView sendiri menyebut intraday low $58.678–$59.540 — masih di atas $57.778,35, jadi bahkan angka itu pun sudah basi.) |
| Pendukung: likuidasi ~$700–820 jt/24 jam | **Tidak Terverifikasi** | Angka berbeda antar sumber ($699,66 jt crypto.news vs $820,36 jt Stocktwits, keduanya mengutip CoinGlass) dan saya tidak menghitung likuidasi dari data lokal (file klines tidak berisi data likuidasi). Arahnya (likuidasi besar, mayoritas long) konsisten, angkanya tidak saya verifikasi. |

**Data chart nyata (Binance lokal, D1):** close 21 Nov **$58.316,61**; 7 hari −9,09%;
14 hari −23,13%; 30 hari −28,37%; hanya **$538,26 di atas low 120 hari ($57.778,35)**;
di bawah EMA 200 aproksimasi (−19,51%; catatan: EMA 200 dari 120 candle saja).
Tujuh close harian terakhir turun berturut-turut ($65.351 → $58.317).

---

## Langkah 3 — Jurnal (15 menit)

### Hipotesis
BTC dalam **downtrend terkonfirmasi multi-minggu dengan de-risking institusional
terukur**: outflow ETF $3,47 miliar dalam 20 hari, 7 minggu turun berturut-turut,
−25,57% MTD, harga menempel low 120 hari. Tidak seperti SOL di Ronde 1 (ada kabar
positif), BTC tidak punya penyeimbang: bahkan kabar "sejarah memberi harapan"
(TradingView) adalah argumen musiman, bukan katalis. Hipotesis kerja: **downtrend
berlanjut; tidak ada dasar untuk entry; level $60.000 yang diributkan media sudah
jebol (close 21 Nov $58.317 di bawahnya).**

### Keputusan: **TIDAK ENTRY** (paper trading — tidak ada posisi dibuka)
Alasan:
1. Tujuh minggu turun berturut-turut + 17 hari tanpa higher high — tidak ada satu
   pun struktur pembalikan di D1.
2. Arus institusional negatif dan **membesar** ($239,9 jt → $306,5 jt → $582,3 jt
   dalam 3 hari) — tekanan belum mereda, justru mempercepat.
3. Klaim low media ($61.225) terbukti basi — pasar bergerak lebih cepat dari berita;
   mengandalkan level dari berita intraday adalah kesalahan proses.
4. Sentimen yang saya pindai bukan sentimen X — gambaran sentimen ritel sebenarnya
   tidak saya miliki.

### Level invalidasi
- **Close harian di atas $65.351** (close 15 Nov, resistance terdekat dari rangkaian
  7 hari turun) → hipotesis downtrend melemah, evaluasi ulang untuk entry paper.
- **Close harian di bawah $57.778,35** (low 20 Nov / low 120 hari) → konfirmasi
  kelanjutan turun; media menyebut $57.803 sebagai low berikutnya yang diwaspadai
  Bitfinex (angka media, belum terverifikasi dari data lokal).
- Jika harga sideways di $58.000–$62.000 selama 3+ hari tanpa low baru → hipotesis
  berubah menjadi "basing", tetap tidak entry sampai ada close di atas $65.351.

### Risiko (jika keputusan ini salah)
- **Risiko utama:** 7 minggu turun berturut-turut adalah streak terpanjang sejak 2022
  — pasar yang separah ini bisa memantul tajam (short squeeze) tanpa berita.
  Melewatkan pantulan adalah risiko nyata.
- **Risiko kedua:** argumen musiman TradingView — secara historis, penurunan November
  yang dalam kadang diikuti pemulihan; tapi "sejarah" bukan katalis dan tidak saya
  verifikasi dari data sendiri.
- **Risiko proses:** sentimen saya bukan sentimen X; narasi di X bisa berbeda, dan
  klaim TedPillows (16 hari tanpa higher high) berasal dari X — saya memverifikasinya
  dari data sendiri (17 hari), bukan dari X-nya.

### Rencana tindak lanjut
- Cek ulang besok: apakah $57.778,35 bertahan; apakah outflow ETF hari Senin mereda
  atau berlanjut ke hari ke-4 berturut-turut di atas $500 jt.
- Catatan proses untuk semua ronde: **angka dari berita intraday harus selalu dicek
  ulang ke candle harian penuh** — dua dari tiga ronde menemukan klaim basi
  (SOL $67,41; BTC $61.225).

---

## Kuis review Ronde 3 (buatan sendiri — kuis Space tidak bisa diambil, lihat catatan blokir)
**Pertanyaan:** Media melaporkan "low 20 Nov $61.225", tapi candle harian penuh Binance
menunjukkan low $57.778,35. Apa kesimpulan dan tindakan yang benar?
- (a) Media salah total — jangan pernah percaya berita lagi.
- (b) Klaim media itu snapshot intraday yang sudah basi saat hari penuh terbentuk;
  pakai data primer (candle harian penuh) sebagai acuan, dan tandai klaimnya
  **Salah Hitung (angka sudah basi)**. ✓ **BENAR**
- (c) Pakai $61.225 sebagai support karena sudah diberitakan luas.
- (d) Beli BTC karena sudah "menyentuh low 4,5 bulan".
**Penalaran:** Materi L24 — verifikasi dari sumber primer mengalahkan laporan sekunder,
dan klaim harus ditandai statusnya dengan jujur. (a) berlebihan (media benar pada jam
penulisan), (c) memakai level basi sebagai support adalah kesalahan proses,
(d) menjadikan rumor sebagai sinyal.
