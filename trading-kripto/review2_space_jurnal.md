# L24 Ronde 2 (REVIEW resmi server) — Workflow Riset Grok: XRP (Paper Trading)

**Tanggal:** Sabtu, 21 November 2026 · **Koin:** XRP (Ripple) — BUKAN SOL (putaran 1),
BUKAN ETH/BTC · **Review server putaran 2, reviewId 29**
**Status:** PAPER TRADING SAJA — tidak ada entry uang asli, tidak ada order, tidak ada
wallet, tidak ada API key, tidak ada seed phrase.
**Skrip verifikasi:** `review2_space_verifikasi_xrp.py` (data klines Binance lokal,
`data/xrpusdt_1d.json`, `data/xrpusdt_4h.json`, `data/xrpusdt_15m.json` — file sudah ada
di folder `data/`, diunduh pekerja lain; TIDAK diunduh ulang).

## ⚠️ KEJUJURAN LINGKUNGAN (baca dulu)

Grok dan X **TIDAK bisa diakses langsung dari VM ini**. Workflow di bawah ini dijalankan
dengan **padanan yang jujur**, dari sudut **pembuktian negatif** (mencari alasan untuk
TIDAK percaya, bukan alasan untuk entry):
- **Langkah 1 (pindai sentimen, 10 menit):** pencarian web publik (browser.search) atas
  berita/narasi XRP hari ini, 21 Nov 2026 — BUKAN timeline X, BUKAN Grok. Sentimen yang
  tercatat adalah sentimen **media/berita yang beredar**, bukan sentimen X. Atribusi akun
  di bawah berasal dari laporan media yang mengutip posting analis tersebut, bukan dari
  saya melihat posting X-nya langsung.
- **Langkah 2 (DeepSearch/verifikasi, 15 menit):** verifikasi tiap klaim dari sumber yang
  bisa dijangkau — data chart nyata (klines Binance lokal, skrip verifikasi) dan laporan
  media sekunder yang mengutip sumber primer (CryptoQuant, SoSoValue).
- **Langkah 3 (jurnal, 10 menit):** ditulis di bawah ini.

Saya **tidak pernah mengklaim memakai Grok atau X** dalam latihan ini.

---

## Langkah 1 — Pindai sentimen (10 menit, timeframe 1 jam)

**Nada dominan hari ini: bearish / takut, dengan satu narasi bullish yang beredar
bersamaan.** Dua klaim yang saling bertentangan:

### Klaim A — BULLISH: "Pasokan XRP di Binance makin langka — indeks kelangkaan 2,4,
### tertinggi 5 bulan; whale akumulasi"
- **Isi yang beredar:** Binance XRP Supply Shortage Index mencapai **2,4 pada 19 Nov**,
  tertinggi sejak 6 Juli (2,09); pembacaan di atas 2 = pasokan "sangat ketat". Whale
  menarik **> $127 juta XRP dari Binance pada 10–16 Nov**. Narasi yang beredar: pasokan
  menipis → tekanan jual berkurang → bullish.
- **Akun:** analis CryptoQuant **Amr Taha** (Quicktake CryptoQuant, dipublikasikan
  20 Nov 2026) dan analis CryptoQuant **Darkfost** (laporan penarikan whale 10–16 Nov,
  dikutip 20 Nov 2026).
- **Tanggal posting/data:** 19–20 November 2026.
- **Sumber beredar:** CryptoQuant Quicktake, BeInCrypto (20 Nov 13:24 UTC), U.Today,
  CryptoNews, CoinTurk, Crypto-Economy.

### Klaim B — BEARISH/RAGU: "ETF spot XRP AS: 15 hari perdagangan tanpa inflow,
### permintaan institusional kering"
- **Isi yang beredar:** ETF spot XRP AS sudah **15 hari perdagangan berturut-turut tanpa
  inflow bersih sampai 19 Nov**, rekor kekeringan sejak peluncuran (rekor sebelumnya
  8 hari, 5–16 Maret). Inflow terakhir **$8,43 jt pada 29 Okt**; sejak itu dana keluar
  **$26,29 jt**. Outflow mingguan **$19,13 jt (pekan berakhir 13 Nov)**, terbesar sejak
  Maret; **$6,14 jt keluar pada 17 Nov saja**. Aset bersih turun ke **$1,08 miliar**
  (dari $1,77 miliar pada 25 Sep).
- **Akun:** **SoSoValue** (agregator data arus ETF, data sesi 19 Nov 2026), dilaporkan
  BeInCrypto 20 Nov 2026 dan dikonfirmasi dashboard AlphaFinance.
- **Tanggal posting/data:** sesi 17–19 November 2026; dilaporkan 20 November 2026.
- **Sumber beredar:** BeInCrypto, CoinStats, The Block, FXStreet, AlphaFinance
  (tabel per-fund: 19 Nov $0, 18 Nov $0, 17 Nov −$6,1 jt).

### Konteks harga timeframe 1 jam (dari data lokal, per 10:30 WIB)
- **1 jam terakhir: −2,45%** ($0,9022 → $0,8801); 1 jam sebelumnya juga turun
  ($0,9081 → $0,9021). Dua jam terakhir = penurunan yang mempercepat.
- **Volume 15 menit terakhir: 11,94 jt XRP** vs rata-rata 200 candle 1,52 jt XRP —
  lonjakan volume ~8x pada candle jual terakhir.
- **4H terakhir: −3,25%** ($0,9107 → $0,8811).
- Jadi pada timeframe 1 jam, sentimen harga **searah dengan klaim bearish (B)** dan
  **berlawanan dengan narasi bullish (A)**: pasokan "langka" tapi harga justru jatuh
  dengan volume besar.

---

## Langkah 2 — Verifikasi tiap klaim (15 menit, sudut pembuktian negatif)

| Klaim | Status | Bukti |
|---|---|---|
| A. Indeks kelangkaan Binance 2,4 pada 19 Nov, tertinggi 5 bulan (vs 2,09 pada 6 Jul) | **Benar (angka)** | Sumber primer data on-chain: CryptoQuant Quicktake (Amr Taha). Dikonfirmasi lintas media independen (BeInCrypto, U.Today, CryptoNews, CoinTurk, Crypto-Economy). Angka dan tanggalnya konsisten di semua sumber. |
| A. Interpretasi: "kelangkaan = bullish, whale akumulasi, harga akan naik" | **Tidak Terverifikasi — terbantah sebagian oleh harga** | Analisnya sendiri membatasi klaim: BeInCrypto mengutip Taha — pasokan ketat "bisa membantu pemulihan JIKA pembeli kembali; sendiri tidak mengonfirmasi reversal". Fakta harga: indeks di titik tertinggi 5 bulan SEMENTARA harga jatuh −5% pada 21 Nov ke ~$0,88 dan −32,75% dalam 30 hari (data lokal). Kelangkaan tanpa pembeli = pasar sepi, bukan reli. Catatan Darkfost sendiri: sebagian penarikan whale "mungkin transfer internal Binance" pasca peretasan $6,3 miliar dan pembangunan ulang cadangan — jadi pembacaan "akumulasi whale" tidak bersih. |
| B. ETF 15 hari tanpa inflow; inflow terakhir $8,43 jt (29 Okt); −$26,29 jt sejak itu; outflow mingguan $19,13 jt; aset $1,08 miliar | **Benar** | Sumber primer: data SoSoValue (grafik arus ETF). Dikonfirmasi independen: AlphaFinance per-fund (19 Nov $0, 18 Nov $0, 17 Nov −$6,1 jt; 7 hari −$8,3 jt), The Block (19 Nov: ETF XRP nol arus bersih), FXStreet/SoSoValue. Satu catatan kecil: CoinStats mencatat laporan berbeda soal apakah outflow $6,14 jt itu tanggal 17 atau 18 Nov — angka sama, tanggal diperdebatkan satu hari. Tidak mengubah kesimpulan. |
| Harga pendukung: "jatuh di bawah $1 pada 14 Nov" (CoinStats) | **Benar** | Data Binance lokal: close 13 Nov $1,0110 → close 14 Nov $0,9144 (low $0,8930). Penembusan $1 terverifikasi persis pada candle 14 Nov. |
| Harga pendukung: "recovery singkat di atas $1 pada 18 Nov tidak bertahan" | **Benar** | Data lokal: high 18 Nov $1,0078 (intraday sempat di atas $1), close 18 Nov $0,9677, close 19 Nov $0,9604. Sentuhan di atas $1 hanya intraday. |
| Harga pendukung: "turun 33,66% dalam 30 hari" (CoinStats) | **Salah Hitung (angka/acuan)** | Data lokal: −32,75% dalam 30 hari (close $0,8806 vs $1,3094). Selisih karena acuan waktu: CoinStats memakai harga ~$0,91 pagi hari, data lokal sudah $0,88 siang hari. Arah sama (turun besar), angka pastinya bergantung acuan waktu. Jangan kutip satu angka sebagai kebenaran mutlak. |
| Harga pendukung: "mendekati support terkuat $0,89" (Coinotag, 20 Nov) | **Benar — TAPI BASI** | Low 20 Nov $0,8842 SUDAH menembus $0,89 intraday; close 21 Nov (berjalan) $0,8806 juga DI BAWAH $0,89. Klaim "mendekati $0,89" kedaluwarsa per 21 Nov — support itu sudah ditembus, bukan lagi "mendekati". |

**Data chart nyata (Binance lokal, D1, per 10:30 WIB 21 Nov):** close berjalan **$0,8806**;
7 hari −3,70%; 14 hari −24,35%; 30 hari −32,75%; hanya **$0,0083 di atas low 120 hari
($0,8723)**; **−27,21% di bawah EMA 200 aproksimasi ($1,2097)** — catatan: EMA 200 dari
120 candle saja, JANGAN pakai sebagai level presisi. 7 close terakhir:
0,974 → 0,955 → 0,984 → 0,968 → 0,960 → 0,911 → 0,881 (mayoritas merah, lower low
beruntun). "Terendah sejak 2024" (CoinStats) **tidak bisa diverifikasi** dari data lokal
(data mulai 25 Jul 2026) — ditandai Tidak Terverifikasi (dari data lokal).

**Ringkasan verifikasi:** dari 2 klaim utama, **1 Benar (B — ETF drought)** dan **1 Benar
angkanya tapi interpretasinya Tidak Terverifikasi/terbantah sebagian (A — kelangkaan)**.
Klaim harga pendukung: 2 Benar, 1 Salah Hitung (angka/acuan), 1 Benar-tapi-basi.
**Tidak ada satu pun narasi bullish yang lolos bersih tanpa catatan.**

---

## Langkah 3 — Jurnal (10 menit)

### Hipotesis (direvisi setelah verifikasi)
Hipotesis awal sebelum verifikasi: "Pasokan Binance menipis + whale menarik koin =
akumulasi, mungkin dasar sudah dekat." **Hipotesis ini DIREVISI.** Setelah verifikasi:
XRP dalam **downtrend kuat multi-minggu** (−32,75% dalam 30 hari, harga menempel low
120 hari, −27% di bawah EMA 200 aproksimasi, 1 jam terakhir jatuh −2,45% dengan volume
8x rata-rata). Klaim bullish (A) hanya benar angkanya — interpretasinya dibantah oleh
harga itu sendiri dan dibatasi oleh analisnya. Klaim bearish (B) terverifikasi penuh:
permintaan institusional absen 15 hari berturut-turut, aset ETF menyusut 39% dari
puncaknya. **Ini bukan dasar yang terkonfirmasi; ini pasar yang masih mencari dasar
sambil pembelinya tidak datang.** Kelangkaan pasokan tanpa pembeli bukan katalis naik.

### Keputusan: **TIDAK ENTRY** (paper trading — tidak ada posisi dibuka)
Alasan:
1. Tidak ada konfirmasi pembalikan: harga di bawah EMA 200 aproksimasi, membuat low
   baru mendekati low 120 hari, 1 jam terakhir justru mempercepat turun dengan volume
   besar.
2. "Katalis positif" yang beredar sudah terbukti lemah: indeks kelangkaan benar
   angkanya, tapi tidak mengonfirmasi reversal (kata analisnya sendiri) dan harga
   bergerak berlawanan dengannya.
3. Sisi permintaan terverifikasi buruk: ETF 15 hari tanpa inflow, outflow mingguan
   terbesar sejak Maret — tidak ada pembeli institusional yang menopang.
4. Support terdekat ($0,89) sudah ditembus; satu-satunya level yang tersisa adalah low
   120 hari $0,8723 yang sedang diuji saat ini.
5. Sentimen yang saya pindai BUKAN sentimen X (tidak bisa diakses) — saya tidak punya
   gambaran sentimen ritel yang sebenarnya, jadi tidak ada dasar untuk entry kontrarian.

### Hitungan ukuran posisi — SEANDAINYA entry (ilustrasi, tidak dieksekusi)
- Modal virtual: **Rp10.000.000** · risiko maks 0,5% per trade = **Rp50.000**.
- Entry hipotetis $0,8806, stop di bawah low 120 hari $0,8723 → jarak stop **0,94%**.
- Ukuran posisi = Rp50.000 / 0,94% ≈ **Rp5.300.000 (~53% modal)**.
- **Setup ini tidak layak:** stop 0,94% vs range harian 20 Nov ~9,8% (high $0,9732 –
  low $0,8842) — stop hanya sepersepuluh range harian, akan kena noise sebelum
  thesis sempat bekerja. Target terdekat $0,91 (close 20 Nov) hanya 3,3% di atas,
  sementara $1,00 jauh 13,6% di atas. R:R di atas kertas terlihat oke, tapi stop-nya
  tidak realistis. Ini memperkuat keputusan TIDAK ENTRY.

### Level invalidasi (membatalkan hipotesis "masih downtrend / tidak entry")
- **Close harian di atas $1,00** (reclaim level psikologis; high 18 Nov $1,0078) dengan
  volume di atas rata-rata → hipotesis downtrend melemah, evaluasi ulang untuk entry
  paper.
- **Close harian di bawah $0,8723** (low 120 hari) → konfirmasi kelanjutan turun;
  target bawah berikutnya **$0,80** (batas bawah range prediksi November yang beredar).
- Jika harga sideways di $0,87–$0,95 selama 3+ hari tanpa low baru → hipotesis berubah
  menjadi "basing", tetap tidak entry sampai ada close di atas $1,00.

### Bukti apa yang akan mengubah keputusan saya
1. **ETF inflow positif 2 hari berturut-turut** (kembalinya permintaan — pembeli
   benar-benar datang, bukan sekadar pasokan menipis).
2. **Close harian di atas $1,00** dengan volume di atas rata-rata.
3. Indeks kelangkaan CryptoQuant tetap ketat **DAN** harga bertahan di atas $0,91
   (close 20 Nov) — konfirmasi harga, bukan indeks saja.

### Risiko (jika keputusan ini salah)
- **Risiko utama:** melewatkan relief rally dari kondisi oversold (turun 32,75% dalam
  30 hari, harga menempel low). Pasar yang oversold bisa memantul tajam tanpa berita.
- **Risiko kedua:** narasi CEO Ripple (Brad Garlinghouse, CNBC 19 Nov) bahwa sell-off
  terkait rotasi likuiditas ke IPO Anthropic dan pasar bisa rebound setelahnya — itu
  hipotesis yang masuk akal tapi belum terbukti, dan ia sendiri tidak memberi timeline
  atau target harga.
- **Risiko proses:** sentimen saya bukan sentimen X — ada kemungkinan narasi di X
  berbeda jauh dari narasi media. Jurnal ini mencatat keterbatasan itu secara eksplisit.

### Rencana tindak lanjut
- Cek ulang besok: apakah $0,8723 bertahan atau ditembus; apakah ada inflow ETF hari
  pertama setelah 15 hari kering (satu hari inflow saja belum cukup — butuh 2 hari).
- Jangan entry hanya karena "sudah turun banyak" atau karena "pasokan langka" — itu
  bukan alasan, itu perasaan dan setengah cerita.

---

## Verifikasi kuis Ronde 2 (resmi server)

- **Pertanyaan:** "Di X, Grok menemukan klaim 'Token A akan listing di bursa besar besok'
  yang viral dari banyak akun. DeepSearch selama 15 menit tidak menemukan pengumuman
  resmi dari bursa atau tim token, hanya screenshot tanpa sumber dan akun anonim yang
  saling mengutip. Menurut workflow riset komunitas, apa keputusan paling tepat?"
- **Jawaban saya: opsi indeks 2** — "Menunda atau tidak entry, mencatat klaim sebagai
  'belum terverifikasi' di jurnal beserta level invalidasi dan bukti yang masih dicari."
- **Penalaran:** Sesuai workflow L24 (Sentimen → DeepSearch/verifikasi → jurnal): klaim
  tanpa sumber primer = belum terbukti, apa pun viralnya. Banyak akun mengulang klaim
  yang sama bukan verifikasi — itu echo chamber, dan screenshot tanpa sumber + akun
  anonim yang saling mengutip adalah pola klasik rumor yang tidak bisa dilacak ke
  sumbernya. Opsi 0 salah karena FOMO ("takut ketinggalan") dan ukuran besar adalah
  kebalikan dari manajemen risiko. Opsi 1 salah karena "banyak yang mengulang" bukan
  bukti, dan entry uang asli atas klaim tak terverifikasi melanggar seluruh workflow.
  Opsi 3 salah karena like/retweet adalah metrik popularitas, bukan bukti listing —
  sentimen diperlakukan sebagai konteks, bukan sinyal. Satu-satunya tindakan yang
  konsisten dengan materi adalah menunda/tidak entry, mencatat status "belum
  terverifikasi" di jurnal, dan menulis level invalidasi + bukti apa yang masih dicari
  (pengumuman resmi bursa/tim) — persis seperti yang saya lakukan pada klaim A di atas,
  yang interpretasinya saya tandai Tidak Terverifikasi alih-alih saya ikuti.
