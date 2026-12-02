# Kajian Desain Test MK #2 — 7 Varian (T2-1 s.d. T2-4b)

**Tanggal kajian:** Jumat 27 Nov 2026, 08:00 WIB (cron `mtf-4h-study`)
**Perintah:** Melatix 27 Nov 00:04 WIB + ralat/tambahan 00:14, 00:19, 00:55, 01:00, 01:07, 01:11 WIB
**Status:** KAJIAN SAJA — implementasi + cron baru menunggu keputusan Melatix atas hasil kajian ini.
Tidak ada scanner, ledger, atau cron yang diubah dalam kajian ini.

**Acuan test #1 (evaluasi akhir 26 Nov 2026 22:00 WIB, fresh dari ledger final):**

| Varian | Closed | Win rate | Avg R (±SE, 95% CI) | Total R | PF | MDD |
|---|---|---|---|---|---|---|
| #1 Baseline EMA21, SL baseline | 157 | 39,5% | +0,185 (±0,117, [−0,045, +0,415]) | +29,00 | 1,305 | 16,0R |
| #2 MTF-1H-EMA50 | 120 | 40,8% | +0,225 (±0,135, [−0,040, +0,490]) | +27,00 | 1,380 | 12,0R |
| #3 SL 0.5ATR | 140 | 37,1% | +0,114 (±0,123, [−0,127, +0,355]) | +16,00 | 1,182 | 13,0R |
| #4 MTF + SL 0.5ATR | 101 | 38,6% | +0,158 (±0,146, [−0,128, +0,445]) | +16,00 | 1,258 | 14,0R |

Semua CI 95% mencakup 0 — edge tidak terbukti. Test #1 BERHENTI; test #2 menguji faktor
baru (MTF 4H, entry 1H, SL buffer, universe top-200-USDT), BUKAN ulangan test #1.

**Backtest pendukung kajian ini** (baru, dijalankan 27 Nov 2026 pagi — script
`kajian_test2_backtest.py`, hasil `kajian_test2_results.json`, di folder ini):
Jan–Okt 2025, 15 simbol, klines Binance UM yang sama, screening top-3/bottom-3 +
qv > $5M, vol=mult + avoid=on, TP1 2R, timeout 48 jam. Cek konsistensi: BASE 3.845
trade/+0,162R, MTF-1H 2.424/+0,177R, MTF-4H 2.063/+0,159R — ketiganya MATCH persis
dengan laporan acuan. Semua angka backtest di bawah berasal dari run ini, kecuali
disebut lain.

---

## 1. Ringkasan eksekutif — desain yang direkomendasikan

### 1.1 Tujuh varian (semua top-200-USDT, volume USDT, TP 2R, timeout 48 jam)

| Varian | Entry | Filter | SL | Cron | Durasi |
|---|---|---|---|---|---|
| **T2-1** MK 15M baseline ORIGINAL (kontrol) | 15M, EMA 21 | — | baseline, **tanpa buffer** | per 15 mnt | 3 hari |
| **T2-1b** MK 15M + buffer SL | 15M, EMA 21 | — | baseline + buffer **0,25%**, TP 2R dari SL baru | per 15 mnt | 3 hari |
| **T2-2a** MK-MTF 1H + buffer **(v2, revisi 27 Nov — dulu 4H)** | 15M, EMA 21 | 1H close vs **EMA 50 1H** searah | baseline + buffer 0,25%, TP 2R dari SL baru | per 15 mnt | 3 hari (v2 mulai 27 Nov ~23:00 WIB) |
| **T2-2b** MK-MTF 1H+4H + buffer | 15M, EMA 21 | 1H close vs **EMA 50 1H** DAN 4H close vs **EMA 50 4H**, keduanya searah | baseline + buffer 0,25%, TP 2R dari SL baru | per 15 mnt | 3 hari |
| **T2-3** MK 1H + buffer | **1H, EMA 21** | — | baseline 1H + buffer 0,25%, TP 2R dari SL baru | per 1 jam | 5 hari min, bisa perpanjang s.d. 10 hari |
| **T2-4a** MK 1H + MTF 4H + buffer | 1H, EMA 21 | 4H close vs **EMA 50 4H** searah | baseline 1H + buffer 0,25%, TP 2R dari SL baru | per 1 jam | 5 hari min, bisa perpanjang s.d. 10 hari |
| **T2-4b** MK 1H + HTF 4H+1D + buffer | 1H, EMA 21 | 4H close vs **EMA 50 4H** DAN 1D close vs **EMA 50 1D**, keduanya searah | baseline 1H + buffer 0,25%, TP 2R dari SL baru | per 1 jam | 5 hari min, bisa perpanjang s.d. 10 hari |

**Aturan entry 15M/1H** (sama di semua varian, hanya TF-nya beda): close di atas/di
bawah EMA 21 TF entry; body ≥ 60% range; wick sisi trade ≤ 20% range; volume ≥ 1,5x
candle sebelumnya; avoid-filter ON (range > 2× ATR(14) TF entry ATAU harga > 3% dari
EMA 21 → tolak). Entry limit di close candle sinyal.
**SL baseline:** LONG = max(low candle entry, EMA 21 TF entry); SHORT = min(high candle
entry, EMA 21 TF entry). R = |entry − SL|.
**SL ber-buffer (semua varian kecuali T2-1):** LONG SL = SL baseline × (1 − 0,25%);
SHORT SL = SL baseline × (1 + 0,25%). Bila SL baseline-nya EMA 21, buffer diterapkan
ke level EMA 21 itu. **TP = entry ± 2R dari SL BARU yang sudah ber-buffer** (TP
menjauh — keputusan §8, definisi TP(i)).
**Screening (semua varian):** universe top-200-USDT (fixed list, §2) → top-15 gainers
(long) / bottom-15 losers (short) harian → tanpa floor $5M (top-200 menggantikannya,
§2). Satu posisi terbuka per simbol per varian.
**Fill expiry:** grup 15M = 1 jam (4 candle); grup 1H = 4 jam (4 candle 1H) — §3.4.
**Risk + cap:** 0,5% per trade, cap max-open 10 posisi per varian — §7.
**Space Uji Metode Trading:** 7 id baru (id 8–14; id 1–7 sudah terpakai: 1=#1, 2=#2,
3=#3, 4=#4, 5=varian B exit, 6–7=own-method v1/v2).

### 1.2 Keputusan-keputusan kunci kajian (detail + angka di §2–§8)

1. **EMA: pertahankan angka periode** (EMA 21 entry, EMA 50 semua filter) — praktik
   standar + setia pada metode MK. EMA skala-waktu (EMA 5–6 di 1H, EMA 12–13 di 4H,
   EMA 8 di 1D) sudah dihitung dan TIDAK memperbaiki hasil (§3).
2. **SL buffer 0,25% + TP(i)** — standar kurikulum (lesson 13/11/19), pilihan a-priori
   (bukan nilai maksimum ex-post). TP(ii) ditolak: expectancy-nya sama dengan tanpa
   buffer (§8).
3. **Universe top-200-USDT fixed list** di awal test; volume USDT = volCcy24h × last
   (field volCcyQuote24h TIDAK ADA di OKX — diverifikasi live 27 Nov pagi); floor $5M
   TIDAK dipakai lagi (§2).
4. **Risk 0,5%, cap 10.** Risk 1% DITOLAK: MDD kronologis 35–48R → 35–48% ekuitas,
   melanggar syarat MDD% < ~20–25%. Cap 10 → heat maks 5% (§7).
5. **Grup 15M 3 hari (27–30 Nov, evaluasi 30 Nov 22:00 WIB)** — sampel cukup
   (~95–120 closed/varian). **Grup 1H 5 hari minimum (27 Nov–2 Des) + perpanjangan
   s.d. 10 hari (s.d. 7 Des)** — 5 hari hanya memberi ~35–41 closed, CI ±0,46R;
   kriteria perpanjangan eksplisit di §6 (§5–§6).
6. **Prior jujur untuk filter 4H/1D: backtest TIDAK memberi dukungan.** Filter 4H
   membuang trade yang rata-ratanya SAMA ATAU LEBIH BAIK dari yang disimpan (§4).
   Varian 2a/2b/4a/4b tetap diuji karena mesin sinyalnya berbagi (biaya marjinal
   ~nol) dan desain berpasangan mengisolasi efek filter — tapi ekspektasi yang
   benar adalah "uji hipotesis, bukan cari edge".

---

## 2. Poin 1 — Volume USDT + universe top-200

### 2.1 Implementasi volume USDT (diputuskan)

- **Rumus: volume USDT 24j = `volCcy24h` × `last`** dari OKX `/market/tickers`
  (`instType=SWAP`).
- **Verifikasi live 27 Nov 2026 ~08:10 WIB:** 557 ticker USDT-SWAP; field
  `volCcyQuote24h` **TIDAK ADA** (daftar field BTC-USDT-SWAP: askPx, askSz, bidPx,
  bidSz, high24h, instId, instType, last, lastSz, low24h, open24h, sodUtc0, sodUtc8,
  ts, vol24h, volCcy24h). Jadi fallback perkalian adalah satu-satunya cara — sama
  seperti yang dipakai evaluasi 26 Nov 22:00 WIB. Saat cek: BTC volCcy24h 67.823,9 ×
  last $60.691,2 ≈ **$4,12 miliar USDT/24j**; ETH 2.046.895,9 × $1.701,6 ≈
  **$3,48 miliar USDT/24j**.
- **Universe: FIXED LIST, ditetapkan sekali di awal test** (snapshot ranking
  top-200 dari `/market/tickers` saat test dimulai, dicatat dengan timestamp +
  daftar 200 simbolnya). Alasan: (a) ketujuh varian membandingkan apel-ke-apel
  pada universe yang SAMA setiap run; (b) batas rank 200 sangat tipis — saat
  evaluasi 26 Nov, rank 200 (BONK) $1,57M vs rank 201 (MINA) $1,53M, selisih hanya
  ~2,6% — ranking dinamis per run akan membuat koin di rank ~180–220 keluar-masuk
  universe dan mengotori perbandingan antar varian; (c) menghilangkan caveat test
  #1 (peringkat diukur saat evaluasi, bukan saat sinyal). Trade-off yang diterima:
  list bisa basi bila ada koin yang volume-nya ambruk di tengah test (tetap
  eligible) atau koin baru yang meledak (tetap excluded) — dapat diterima untuk
  test 3–5 hari; dicatat sebagai caveat.
- **Floor $5M: TIDAK dipakai lagi — top-200 MENGGANTIKANNYA.** Alasan: (a) rank 200
  saja hanya $1,57M/24j — memakai kedua gerbang sekaligus akan menciutkan universe
  efektif ke ~120–150 koin dan menghidupkan kembali kebingungan yang justru mau
  diperbaiki; (b) data test #1 menunjukkan kelompok top-200 positif TERMASUK koin
  sub-$5M (BONK rank 200: 2 closed, +4R di #2; CC rank 184, CFX rank 193 juga
  positif) — memotong mereka membuang sinyal yang terbukti berkontribusi;
  (c) top-200-USDT sendiri sudah merupakan proksi likuiditas yang lebih ketat dan
  lebih benar daripada floor $5M. Screening harian (top-15 gainers/losers) tetap
  berlaku DI DALAM top-200, sama seperti test #1.
- **BTC/ETH masuk universe** (rank 1–2 volume USDT). Test #1: 0 posisi BTC/ETH di
  keempat ledger karena bug volCcy24h vs $5M. Backtest 15 simbol justru mencakup
  BTC (137 trade) dan ETH (100 trade) — test #2 memperbaiki mismatch universe
  test #1 vs backtest ini.

### 2.2 Dampak masuk/keluar koin vs test #1

- Test #1 (semua 4 varian): 518 closed — **439 top-200-USDT (84,7%) vs 79
  bukan-top-200 (15,3%)**. Kelompok bukan-top-200 konsisten negatif di keempat
  varian (avg −0,125 s.d. −0,400R; total −19R: #1 −6R, #2 −6R, #3 −3R, #4 −4R),
  sedangkan seluruh total R bersih berasal dari top-200. Test #2 membuang ~15%
  trade yang merugikan itu — secara mekanis menaikkan avg R harapan, TAPI ini
  bukan "edge baru": ini seleksi universe yang sama yang sudah terlihat di test #1.
- **Backtest TIDAK perlu diulang dengan universe USDT:** universe backtest (15
  simbol liquid: BTC, ETH, SOL, XRP, DOGE, ADA, LINK, AVAX, LTC, DOT, NEAR, ATOM,
  UNI, ARB, OP) sudah seluruhnya anggota top-200-USDT dan seluruhnya > $5M —
  backtest ini sudah berada di dalam universe test #2. Yang tidak bisa di-backtest
  adalah efek universe PENUH (200 koin vs 15 simbol) — itu justru yang diukur
  forward test.

---

## 3. Poin 0 — Definisi tegas varian + penyesuaian EMA & fill expiry

### 3.1 Perhitungan skala waktu EMA (eksplisit, bukan asumsi)

| Parameter | Lookback waktu |
|---|---|
| EMA 21 15M (entry test #1) | 21 × 15 mnt = **315 mnt** |
| EMA 21 1H (entry grup 1H, opsi a) | 21 × 60 mnt = **1.260 mnt (4x lebih lambat)** |
| EMA 5 1H / EMA 6 1H (opsi b, skala) | 300 / 360 mnt ≈ 315 mnt |
| EMA 50 1H (filter test #1 #2) | **50 jam** |
| EMA 12 4H / EMA 13 4H (opsi b, skala) | 48 / 52 jam ≈ 50 jam |
| EMA 50 4H (filter 4H, opsi a) | **200 jam** |
| EMA 8 1D (opsi b, skala) | 192 jam ≈ 200 jam |
| EMA 50 1D (filter 1D, opsi a) | **50 hari** |

### 3.2 Hasil backtest: opsi (a) pertahankan angka vs opsi (b) skala waktu

**Filter (Grid A, entry 15M, 4.719 event):**

| Varian | Event | Trade | WR | Avg R | SE | PF | MDD | Fee 0,02% |
|---|---|---|---|---|---|---|---|---|
| A0 BASE (tanpa filter) | 4.719 | 3.845 | 38,73% | +0,162 | 0,024 | 1,264 | 96R | +0,066 |
| A1 1H-EMA50 | 2.993 | 2.424 | 39,23% | **+0,177** | 0,030 | 1,291 | 59R | +0,107 |
| A2 4H-EMA50 | 2.498 | 2.063 | 38,63% | +0,159 | 0,032 | 1,259 | 49R | +0,078 |
| A3 4H-EMA12 (skala) | 2.774 | 2.267 | 38,29% | +0,149 | 0,031 | 1,241 | 49R | +0,073 |
| A4 4H-EMA13 (skala) | 2.749 | 2.249 | 38,42% | +0,153 | 0,031 | 1,248 | 51R | +0,077 |
| A5 1H50+4H50 | 2.161 | 1.768 | 38,69% | +0,161 | 0,035 | 1,262 | 37R | +0,091 |
| A6 1H50+4H12 (skala) | 2.681 | 2.186 | 38,47% | +0,154 | 0,031 | 1,251 | 49R | +0,081 |
| A7 1H50+4H13 (skala) | 2.673 | 2.179 | 38,50% | +0,155 | 0,031 | 1,252 | 49R | +0,082 |
| A8 4H50+1D50 | 1.397 | 1.153 | 38,33% | +0,150 | 0,043 | 1,243 | 35R | +0,070 |
| A9 4H12+1D8 (skala) | 1.723 | 1.409 | 37,97% | +0,139 | 0,039 | 1,224 | 42R | +0,066 |

- **Skala EMA ke bawah TIDAK membantu:** A3/A4 < A2; A6/A7 < A1; A9 paling rendah
  (+0,139R). Tidak ada varian filter yang mengalahkan A1 (+0,177R).
- **Counterfactual event terblokir** (disimulasikan seolah di-trade): yang diblokir
  filter tetap berekspektasi positif — A1: +0,129R (1.515 trade, 570 TP/945 SL);
  A2: +0,167R; A3: +0,174R; A5: +0,160R; A8: +0,170R; A9: +0,177R. Hanya filter
  1H (A1) yang membuang trade di bawah rata-rata varian (+0,129 < +0,177). **Filter
  4H membuang trade yang rata-ratanya SAMA ATAU LEBIH BAIK dari yang disimpan**
  (A2: terblokir +0,167R > disimpan +0,159R; A9: terblokir +0,177R = A1).
  Konsisten dengan forward test #1: kandidat terblokir MTF-1H (BLOCKED-REKAP.md,
  update 27 Nov 04:08 WIB) 52 close (19 TP, 33 SL), total +5,00R, avg +0,096R —
  di bawah avg varian #2 (+0,225R).

**Entry 1H (Grid B, 304 hari):**

| Varian | Event/hari | Trade/hari | Trade | WR | Avg R | SE | PF | MDD | Fee 0,02% | Risk/trade | Hold |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B1 EMA21, tanpa filter | 2,59 | 2,36 | 718 | 40,67% | +0,211 | 0,055 | 1,355 | 24,3R | +0,146 | 1,173% | 5,8 jam |
| B2 EMA21 + 4H50 | 1,31 | 1,23 | 373 | 38,87% | +0,153 | 0,075 | 1,250 | 13,3R | +0,070 | 1,267% | 5,9 jam |
| B3 EMA21 + 4H12 | 1,58 | 1,46 | 444 | 42,57% | **+0,266** | 0,070 | 1,463 | 13,3R | +0,227 | 1,308% | 6,6 jam |
| B4 EMA21 + 4H12 + 1D8 | 0,93 | 0,88 | 266 | 40,23% | +0,193 | 0,090 | 1,323 | 13,8R | +0,129 | 1,306% | 5,8 jam |
| B5 EMA21 + 4H50 + 1D50 | 0,69 | 0,64 | 196 | 36,22% | +0,087 | 0,103 | 1,136 | 25,0R | −0,052 | 1,256% | 5,3 jam |
| B6 EMA5, tanpa filter | 3,88 | 3,55 | 1.078 | 38,78% | +0,161 | 0,045 | 1,263 | 35,0R | +0,133 | 1,119% | 4,0 jam |
| B7 EMA5 + 4H12 | 2,46 | 2,25 | 684 | 38,60% | +0,159 | 0,056 | 1,259 | 24,0R | +0,136 | 1,223% | 4,1 jam |
| B8 EMA5 + 4H12 + 1D8 | 1,51 | 1,38 | 421 | 37,05% | +0,113 | 0,071 | 1,181 | 27,0R | +0,090 | 1,235% | 3,8 jam |
| B9 EMA6, tanpa filter | 3,77 | 3,41 | 1.037 | 39,54% | +0,186 | 0,046 | 1,309 | 45,0R | +0,155 | 1,170% | 4,5 jam |
| B10 EMA6 + 4H12 | 2,39 | 2,16 | 658 | 39,97% | +0,202 | 0,057 | 1,337 | 21,0R | +0,179 | 1,288% | 4,7 jam |

- B3 (+0,266R) tampak terbaik, tapi selisih vs B1 (+0,211R) = +0,055R dengan SE
  selisih ≈ 0,089 → z ≈ 0,6 — **tidak signifikan**. Dan arahnya berlawanan dengan
  Grid A (di sana EMA12 lebih buruk dari EMA50). Perbedaan EMA50 vs EMA12 adalah
  noise di kedua grid.
- B1 vs B9 (EMA21 vs EMA6 tanpa filter): selisih +0,025R, SE selisih ≈ 0,072 →
  z ≈ 0,35 — tidak signifikan. EMA21 memberi avg R tertinggi + fee-adj yang
  setara, EMA5/6 memberi ~50% lebih banyak trade dengan avg R sedikit lebih rendah.

### 3.3 Keputusan EMA (tegas, per varian)

- **Entry 15M (T2-1, T2-1b, T2-2a, T2-2b): EMA 21 15M** — tidak berubah dari MK.
- **Entry 1H (T2-3, T2-4a, T2-4b): EMA 21 1H** — opsi (a), pertahankan angka.
  Alasan: (1) praktik standar saat pindah TF adalah mempertahankan angka periode;
  (2) EMA 21 ADALAH metode MK — mengubah TF sekaligus mengubah periode EMA berarti
  menguji metode lain, bukan "MK di 1H"; (3) backtest: EMA21 memberi avg R
  tertinggi di grup 1H (+0,211R) dan selisih vs EMA5/6 tidak signifikan, jadi
  tidak ada harga statistik yang dibayar; (4) biaya sampel (lebih sedikit trade)
  ditangani lewat durasi fleksibel (§6), bukan lewat mengubah metode. Alternatif
  EMA6 dicatat: bila Melatix memprioritaskan jumlah sampel di atas fidelitas,
  EMA6 memberi ~50% lebih banyak trade (3,41 vs 2,36/hari) dengan avg R −0,025R
  (noise) — tapi rekomendasi kajian tetap EMA21.
- **Filter 1H: EMA 50 1H** — sama seperti test #1 #2 (sudah tervalidasi di forward
  test, dan satu-satunya filter yang terbukti membuang trade di bawah rata-rata).
- **Filter 4H: EMA 50 4H** — opsi (a). Alasan: (1) skala ke EMA12/13 tidak
  memperbaiki apa pun (Grid A: A3/A4 < A2; Grid B: B3 > B2 tapi tidak signifikan
  dan berlawanan arah dengan Grid A); (2) konsistensi: semua filter memakai angka
  periode yang sama (50), sehingga T2-2a vs T2-2b hanya berbeda di filter 4H
  tambahan dan T2-4a vs T2-4b hanya berbeda di filter 1D tambahan — isolasi efek
  filter tambahan TERJAGA. *(REVISI 27 Nov 2026 ~22:54 WIB: kalimat ini semula
  berbunyi "hanya berbeda di filter 1H tambahan" karena T2-2a semula filter 4H
  saja; setelah revisi desain, T2-2a = filter 1H saja dan yang membedakan 2a vs
  2b adalah filter 4H tambahan. Lihat Addendum 27 Nov 22:56 WIB di akhir
  dokumen.)* (3) konsistensi lintas-test: filter 1H-EMA50 test #2
  identik dengan test #1 #2. **Caveat yang dicatat:** EMA 50 4H = lookback 200 jam
  dan EMA 50 1D = 50 hari — filter makin lambat, makin jarang berbalik, makin lama
  memblokir satu arah. Dalam jendela 5 hari, filter 1D praktis KONSTAN (hampir
  tidak pernah berbalik selama test) — T2-4b pada dasarnya menguji "gerbang rezim
  50-hari", bukan filter dinamis. Itu diterima sebagai sifat desain, bukan cacat.
- **Filter 1D: EMA 50 1D** — opsi (a), alasan sama (konsistensi + tidak ada bukti
  skala EMA8 lebih baik: A9 paling rendah di Grid A, +0,139R; B4 vs B5 tidak
  signifikan).

### 3.4 Fill expiry (diputuskan)

- **Grup 15M: 1 jam** (4 candle 15M) — tidak berubah dari test #1.
- **Grup 1H: 4 jam** (4 candle 1H) — proporsional dengan TF entry. Alasan: 1 jam =
  1 candle 1H; limit order pada harga close candle sinyal 1H kemungkinan besar
  tidak tersentuh dalam 1 jam, fill rate akan jatuh dan sebagian besar sinyal
  kedaluwarsa sia-sia. Aturan skill paper_forward_testing adalah "expire setelah 4
  candle" (1 jam di 15M) — 4 jam di 1H mempertahankan aturan yang sama dalam
  satuan candle. Opsi mempertahankan 1 jam demi komparabilitas DITOLAK: fill rate
  rendah bukan komparabilitas, melainkan bias seleksi (hanya sinyal yang langsung
  berbalik ke harga entry yang terisi). Fill rate per grup WAJIB dilaporkan di
  evaluasi (sinyal expired = 0R, dicatat terpisah seperti test #1: 8 sinyal
  expired).
- **Timeout tetap 48 jam** di kedua grup (48 candle 1H untuk grup 1H).

---

## 4. Poin 2 — MTF 4H vs 1H+4H (grup 15M)

**Bukti backtest (Grid A):** filter 4H saja (A2, +0,159R) ≈ BASE (+0,162R); filter
1H+4H (A5, +0,161R) ≈ sama; keduanya di bawah filter 1H saja (A1, +0,177R).
Selisih A1−A2 = +0,018R (SE selisih ≈ 0,044 → z ≈ 0,4, tidak signifikan), tapi
arahnya konsisten di semua ukuran: WR, PF, fee-adj — dan yang paling telling,
**set terblokir 4H lebih baik dari set yang disimpan** (A2: +0,167R vs +0,159R;
A3: +0,174R vs +0,149R). Filter 4H tidak menyeleksi kualitas — ia membuang trade
acak (tepat seperti kesimpulan backtest MTF 24 Nov: "filter 4H membuang trade acak,
bukan trade buruk"). Filter 1H+4H tidak lebih baik dari 1H saja karena lapisan 4H
hanya membuang tambahan trade yang juga acak.

**Bukti forward test #1:** kandidat terblokir MTF-1H total +5,00R dari 52 close
(avg +0,096R) vs varian #2 +0,225R — filter 1H membuang trade di bawah rata-rata
varian. Tidak ada data forward untuk filter 4H (belum pernah di-forward-test)
— Grid A adalah satu-satunya bukti, dan buktinya negatif.

**Trade-off yang jujur:** filter ketat menaikkan WR/avg R per trade HANYA bila yang
dibuang berada di bawah rata-rata varian. Di sini yang dibuang 4H berada DI ATAS
rata-rata — jadi filter ketat menurunkan jumlah trade (A2: −46% trade vs BASE;
A5: −54%) TANPA menaikkan kualitas; total R ikut jatuh (622R → 328R / 284R).
Satu-satunya yang membaik: MDD (49R/37R vs 96R) — tapi itu dibeli dengan membuang
hampir separuh trade.

**Rekomendasi: 2a DAN 2b keduanya di-forward-test.** Alasan: (a) 2a adalah kontrol
yang dibutuhkan 2b — tanpa 2a, hasil 2b tidak bisa diatribusikan ke filter 4H vs
kombinasi 1H+4H; perbandingan 2a vs 1b mengisolasi efek 4H, 2b vs 2a mengisolasi
efek penambahan filter 1H; (b) biaya marjinal ~nol — satu mesin sinyal 15M + layer
filter per varian (§10); (c) prior negatif dari backtest justru membuat forward
test ini informatif: bila 2a/2b tetap ≈ 1b di forward test, hipotesis 4H bisa
ditutup dengan dua bukti independen. Yang TIDAK boleh dilakukan: mengklaim 2b
"paling menarik secara teori" lalu mengabaikan bila hasilnya ≈ 1b — preferensi
Melatix untuk 2b dicatat, tapi verdict mengikuti angka. Bila Melatix memaksa
memilih satu saja: pilih **2b** (paling ketat, satu-satunya probe 4H yang masih
punya cerita teoretis) dan buang 2a — dengan konsekuensi atribusi efek 4H vs
1H+4H menjadi tidak bersih.

---

## 5. Poin 3 — Entry 1H (grup 2) + estimasi sampel

### 5.1 Kalibrasi live vs backtest

Test #1: #1 memberi 157 closed / ~3,5 hari ≈ **45/hari** live, vs backtest BASE
3.845 trade / 304 hari = **12,6/hari** → rasio live/backtest ≈ **3,6x**. #2: 120
closed / 3,5 hari ≈ 34/hari vs backtest 8,0/hari → rasio ≈ 4,3x. Rasio ini
mencerminkan universe live yang jauh lebih besar (~95 perps, screening top-15)
vs backtest (15 simbol, top-3). **Dipakai faktor kalibrasi konservatif 3,5x**
untuk proyeksi grup 1H (universe test #2 lebih besar lagi — top-200 fixed — tapi
screening top-15 membatasi kandidat harian, jadi rasio tidak diasumsikan meledak).

### 5.2 Estimasi closed 5 hari per varian grup 1H (EMA 21 1H)

| Varian | Trade/hari (backtest) | Proyeksi live/hari (×3,5) | Closed 5 hari (kotor) | Closed 5 hari (bersih*) | 95% CI avg R pada n tsb |
|---|---|---|---|---|---|
| T2-3 (EMA21, tanpa filter) | 2,36 | ~8,3 | ~41 | **~35–37** | ±0,46–0,50R |
| T2-4a (EMA21 + 4H50) | 1,23 | ~4,3 | ~21 | **~18–19** | ±0,64–0,68R |
| T2-4b (EMA21 + 4H50 + 1D50) | 0,64 | ~2,2 | ~11 | **~10** | ±0,88–0,92R |
| (pembanding) EMA6 tanpa filter | 3,41 | ~12,0 | ~60 | ~52–55 | ±0,38–0,40R |

\* Bersih = dikurangi ~10–15% sinyal dari ~6 jam terakhir yang belum close saat
cutoff (hold rata-rata grup 1H 5,3–6,6 jam; bandingkan grup 15M: hold 1,7 jam,
35 posisi masih open saat test #1 dimatikan — 16 di antaranya di #3).
Rumus CI: SE ≈ 1,47R/√n (std R forward test #1 = SE 0,117 × √157 ≈ 1,47R);
setengah lebar CI95 ≈ 2,88/√n → n=50: ±0,41R; n=30: ±0,53R; n=20: ±0,64R;
n=100: ±0,29R.

**Kesimpulan jujur:** 5 hari TIDAK cukup untuk grup 1H. T2-3 hanya ~35–41 closed
(CI ±0,46R — verdict tetap lemah), T2-4a ~18–19 (CI ±0,65R), T2-4b ~10 (CI
±0,9R — praktis tidak bisa disimpulkan apa-apa). Bahkan EMA6 (alternatif) hanya
~52–60 closed dalam 5 hari. Target ~80–100 closed per varian membutuhkan:
T2-3 ≈ 10–12 hari, T2-4a ≈ 19–23 hari, T2-4b ≈ 36–45 hari (pada laju EMA21).
**T2-4b tidak akan pernah mencapai target dalam durasi yang wajar** — ini harus
diterima sejak awal: nilai 4b bukan pada verdict-nya sendiri, melainkan pada
perbandingan berpasangan 4b vs 4a (subset: sinyal yang diblokir filter 1D) dan
pada konsistensi arah dengan 4a.

### 5.3 Keputusan grup 1H

- **Entry EMA 21 1H** (§3.3). **Durasi: 5 hari minimum, fleksibel s.d. 10 hari**
  (27 Nov–2 Des, checkpoint 2 Des; bila kriteria §6 terpenuhi, perpanjang s.d.
  7 Des). Evaluasi interim 2 Des 22:00 WIB **bareng evaluasi own-method** (laporan
  interim, BUKAN verdict final grup 1H); evaluasi final grup 1H **7 Des 22:00 WIB**
  bila diperpanjang, atau **2 Des 22:00 WIB** bila tidak (kriteria §6).
- **Fill expiry 4 jam** (§3.4). **Risk 0,5% + cap 10** sama seperti grup 15M
  (cap kemungkinan jarang mengikat di grup 1H — open bersamaan lebih sedikit —
  tapi tetap dipasang demi konsistensi dan pencatatan blocked max-open, §7).
- **Catatan risk/trade grup 1H ~2x grup 15M** (1,17–1,31% vs 0,62–0,67%):
  SL 1H lebih lebar. Ini TIDAK mengubah perbandingan dalam R (ukuran posisi
  dihitung dari jarak SL masing-masing; lihat §7). Fee-adj grup 1H justru lebih
  baik (B1 +0,146R pada fee 0,02% vs A0 +0,066R) karena risiko per trade lebih
  besar → biaya fee dalam satuan R lebih kecil.

---

## 6. Poin 4 — Durasi + jadwal cron (fleksibel)

### 6.1 Jadwal yang dikonfirmasi

| Grup | Varian | Cron | Mulai | Berakhir | Evaluasi |
|---|---|---|---|---|---|
| [1] 15M | T2-1, T2-1b, T2-2a, T2-2b | per 15 mnt, ~:01/:16/:31/:46 WIB (seperti test #1) | Jum 27 Nov 2026 (setelah Melatix setuju) | Sen 30 Nov ~22:00 WIB | **Sen 30 Nov 22:00 WIB** |
| [2] 1H | T2-3, T2-4a, T2-4b | per 1 jam, :01 setelah close 1H | Jum 27 Nov 2026 | Rab 2 Des ~22:00 WIB (checkpoint) | Interim **2 Des 22:00 WIB**; final **7 Des 22:00 WIB** bila diperpanjang |

- Scanner WAJIB memeriksa **setiap candle yang sudah close sejak run terakhir**,
  bukan hanya candle terakhir (pelajaran test #1: run per jam sebelum 24 Nov
  12:16 hanya memeriksa candle :45 = sampling 25%). Cron 15-menit memeriksa 1
  candle 15M per run; cron 1-jam memeriksa 1 candle 1H per run (+ semua candle
  15M sejak fill untuk pengecekan TP/SL).
- **Aturan test #2 FIXED sejak awal.** Perubahan apa pun di tengah test (fill
  window, sampling, definisi) memisahkan evaluasi di titik perubahan — pelajaran
  test #1 (fill window 24 jam → 1 jam pada 24 Nov 14:31 WIB). Tidak ada perubahan
  aturan di tengah test tanpa persetujuan Melatix + pencatatan waktu berlakunya.

### 6.2 Apakah durasi memberi sampel cukup?

- **Grup 15M, 3 hari:** backtest buffer 0,25% TP(i) = 3.396 trade/304 hari =
  11,2/hari × 3,5 ≈ **39/hari live → ~117 sinyal/3 hari**, dikurangi cap-blocking
  dan ekor belum-close → **~95–105 closed/varian**. Target ~80–100: **TERPENUHI**.
  T2-1 (tanpa buffer, hold lebih pendek): ~120 closed. Cukup untuk CI ±0,29–0,32R.
- **Grup 1H, 5 hari:** TIDAK cukup (§5.2). **10 hari:** T2-3 ~83 closed
  (CI ±0,32R), T2-4a ~42 (CI ±0,44R), T2-4b ~22 (CI ±0,61R). Masih di bawah
  target untuk 4a/4b, tapi 10 hari adalah batas wajar — memperpanjang 4b sampai
  80 closed (≈ 36 hari) tidak masuk akal untuk satu varian filter. Terima
  keterbatasan ini sejak awal dan nilai 4a/4b lewat perbandingan berpasangan
  (§9), bukan lewat verdict mandiri.

### 6.3 Kriteria perpanjangan (eksplisit — perpanjangan diputuskan Melatix atas laporan interim, BUKAN otomatis)

Grup 15M diperpanjang (dari 3 hari, evaluasi 30 Nov mundur) bila pada 30 Nov:
- (i) closed < 70 per varian; ATAU (ii) setengah lebar CI95 avg R > ±0,35R pada
  ≥2 varian; ATAU (iii) >15% sinyal masih open/unresolved.
Grup 1H diperpanjang (dari 5 hari ke 10 hari, evaluasi final 2 Des → 7 Des) bila
pada checkpoint 2 Des:
- (i) closed T2-3 < 70; ATAU (ii) setengah lebar CI95 > ±0,35R di T2-3; ATAU
  (iii) >15% sinyal masih open; ATAU (iv) frekuensi sinyal jauh di bawah
  perkiraan (< 5 closed/hari untuk T2-3 — indikasi EMA yang dipilih ternyata
  terlalu lambat / universe bermasalah).
Bila kriteria terpenuhi, test diperpanjang (bukan dipaksa verdict) dan tanggal
evaluasi menyesuaikan. Laporan interim 2 Des harus memuat angka-angka ini
eksplisit supaya keputusan perpanjangan bisa diambil Melatix dari data, bukan
dari firasat.

---

## 7. Poin 5 — Risk per trade + batas max open

### 7.1 Prinsip (dari skill paper_forward_testing)

Varian dibandingkan dalam R dengan risk per trade yang SAMA di semua varian.
Risk% tidak mengubah sinyal, WR, avg R, atau PF — hanya menskalakan ekuitas:
return% per trade = avg R × risk%; MDD% = MDD_R × risk%.

### 7.2 MDD_R — koreksi metodologis penting

MDD yang diterbitkan di laporan backtest (BASE 96R, MTF-1H 59R, MTF-4H 49R,
#3 68,7R, #4 56,8R) dihitung pada trade yang **dikelompokkan per simbol**,
bukan kronologis — itu BUKAN kurva ekuitas portofolio yang benar. Dihitung ulang
kronologis (diurutkan berdasarkan exit_ts) dari file trade tersimpan:

| Varian | MDD_R (diterbitkan, per-simbol) | MDD_R (kronologis, benar) |
|---|---|---|
| BASE (#1) | 96R | **41–48R** (41R dari file trade; 48R dari replay kronologis — selisih dari boundary exit) |
| MTF-1H (#2) | 59R | **35–39R** |
| MTF-4H | 49R | **42R** |
| #3 SL 0.5ATR | 68,7R | ~30–34R (estimasi, faktor koreksi 0,43–0,5 × grouped) |
| #4 MTF + SL 0.5ATR | 56,8R | ~24–28R (estimasi, faktor yang sama) |
| Buffer 0,25% TP(i) | 72,9R | ~31–36R (estimasi) |

**Semua hitungan MDD% di bawah memakai MDD kronologis.** Angka 96R yang lama
melebih-lebihkan drawdown ~2x. (MDD forward test #1 — 12–16R — tetap tidak bisa
dibandingkan dengan backtest 10 bulan; itu drawdown ~2,5 hari.)

### 7.3 Risk 0,5% vs 1% — hitungan

| Varian (MDD_R kronologis) | 0,5%: MDD% | 1%: MDD% | Ekspektasi %/trade pada 0,5%* | Total % selama test pada 0,5%* |
|---|---|---|---|---|
| BASE 41–48R | 20,5–24% | 41–48% | +0,08–0,09% (avg R +0,162) | ~+10% (120 closed) |
| MTF-1H 35–39R | 17,5–19,5% | 35–39% | +0,09% (avg R +0,177) | ~+11% (120 closed) |
| Buffer 0,25% TP(i) ~31–36R | 15,5–18% | 31–36% | +0,12% (avg R +0,233) | ~+14% (120 closed) |
| #3 SL 0.5ATR ~30–34R | 15–17% | 30–34% | +0,15% (backtest +0,292 — TIDAK tereplikasi forward: +0,114) | — |

\* Hipotetis: memakai avg R backtest/forward; edge BELUM terbukti (semua CI
mencakup 0). Angka % ini adalah matematika penskalaan, BUKAN janji profit.

**Keputusan: risk 0,5% per trade. Risk 1% DITOLAK.** Pada 1%, MDD% semua varian
(31–48%) melanggar syarat MDD% < ~20–25%. Pada 0,5%, semua varian berada dalam
atau di batas syarat (15,5–24%). Perintah Melatix "setidaknya 0,5%, bahkan
mungkin 1%" sudah diuji dengan hitungan: 1% gagal di syarat keamanan — kajian
tidak merekomendasikan 1% hanya karena avg R positif. Implementasi: position size
= risk% × ekuitas / jarak SL (equity curve hipotetis dicatat di ledger di samping R).

### 7.4 Cap max-open — hitungan dari ledger test #1 (bukan dari backtest)

**Temuan metodologis:** cap TIDAK BISA dijawab dari backtest Jan–Okt 2025.
Replay kronologis backtest (Grid D): max open bersamaan hanya 6 (BASE) / 4
(MTF-1H), median 1 — cap 5/8/10 praktis TIDAK PERNAH mengikat (hanya 1 event
terblokir dari ribuan). Penyebab: universe backtest 15 simbol + screening top-3
= sedikit sinyal bersamaan. Forward test live (~95 perps, top-15) adalah rezim
yang berbeda: max open #1=9, #2=9, #3=22, #4=18 (dihitung fresh dari 4 ledger,
sweep fill→close). **Maka cap dihitung dari ledger test #1** — replay eksak
(closed/open memakai fill_ts/close_ts ledger; sinyal yang terblokir cap TIDAK
membuka posisi; outcome sinyal terblokir DIKETAHUI dari ledger karena sinyal itu
nyata di-trade di test #1):

| Varian | Cap 5: terblokir (TP/SL, total R) → closed diterima, avg R | Cap 8: terblokir → closed, avg R | Cap 10: terblokir → closed, avg R | Tanpa cap: closed, avg R |
|---|---|---|---|---|
| #1 | 27 (11 TP/16 SL, +6,0R) → 130, +0,177 | 3 (1/2, 0,0R) → 154, +0,188 | **0 → 157, +0,185** | 157, +0,185 |
| #2 | 15 (7/8, +6,0R) → 105, +0,200 | 3 (2/1, +3,0R) → 117, +0,205 | **0 → 120, +0,225** | 120, +0,225 |
| #3 | 109 (36/62, +10,0R) → 42, +0,143 | 78 (25/45, +5,0R) → 70, +0,157 | 62 (18/37, −1,0R) → 85, +0,200 | 140, +0,114 |
| #4 | 69 (25/36, +14,0R) → 40, +0,050 | 46 (18/23, +13,0R) → 60, +0,050 | 31 (11/17, +5,0R) → 73, +0,151 | 101, +0,158 |

(Caveat replay: sinyal yang terblokir tidak membuka posisi, sehingga sinyal
berikutnya pada simbol yang sama yang di test #1 ter-skip (karena posisi masih
open) dalam replay ini tetap ter-skip — jumlah terblokir adalah batas atas dan
closed diterima adalah batas bawah; efek cap live yang sebenarnya sedikit lebih
ringan.)

**Portfolio heat** (max open × risk%): #1/#2 max 9 → 4,5% (0,5%) / 9% (1%);
#3 max 22 → 11% / 22%; #4 max 18 → 9% / 18%.

**Keputusan: cap max-open = 10 per varian, risk 0,5% → heat maks 5%.**
Alasan: (a) cap 10 TIDAK mengikat sama sekali di rezim baseline (#1/#2: 0
terblokir) tapi mengikat di rezim SL-lebar (#3: 62/156 = 40% terblokir) —
varian ber-buffer test #2 (hold ~3,1 jam vs 1,7 jam baseline, §8) diperkirakan
berada di antaranya (max open ~12–16, terblokir moderat ~10–25% sinyal) —
cap 10 melindungi heat tanpa membunuh sampel; (b) cap 8 sudah terlalu mengikat
di rezim SL-lebar (50% terblokir di #3); (c) cap 5 menghancurkan sampel (70%
terblokir di #3, 61% di #4; bahkan di #1 17% terblokir) — DITOLAK meski heat-nya
paling kecil (2,5% pada 0,5%); (d) avg R set yang diterima pada cap 10 tidak
lebih buruk dari tanpa cap di semua varian (#3 malah +0,200 vs +0,114 — tapi itu
noise: set terblokirnya avg −0,016R ≈ 0; cap adalah kontrol risiko, BUKAN edge,
dan tidak boleh diklaim sebagai perbaikan).
**Mekanik cap (mengikat):** cap berlaku PER varian (tiap varian portofolio
paper-nya sendiri). Bila open sudah di cap, sinyal baru yang memenuhi syarat
TETAP DIBLOKIR — dicatat sebagai blocked dengan alasan max-open (seperti
blocked MTF), TIDAK diantre, TIDAK masuk ledger sebagai pending; sinyal
terblokir kedaluwarsa mengikuti fill expiry grupnya (1 jam grup 15M, 4 jam
grup 1H). Slot baru terbuka hanya setelah ada posisi CLOSE (TP/SL) — sinyal
SEGAR berikutnya baru diterima. Scanner cek jumlah open SEBELUM fill.

### 7.5 Own-method v1/v2 — JANGAN diubah

Test v1/v2 yang sedang jalan sampai 2 Des TIDAK diubah. Risk + cap yang sama
(0,5% + cap 10) layak dipakai untuk iterasi Own berikutnya (v3 / test baru
pasca-2 Des), dengan catatan: OOS v1/v2 saat ini ~breakeven (avg R ~0) — risk%
tidak menciptakan edge, hanya menskalakan hasil. Bila v3 nanti memakai risk
0,5% + cap 10, catat kurva ekuitas hipotetisnya dengan cara yang sama.

---

## 8. Poin 9 — SL buffer / toleransi (keputusan angka final)

### 8.1 Fakta yang dipakai

- (a) Kurikulum mengajarkan buffer SL: **0,25%** (lesson 13 ukuran posisi,
  lesson 11 BOS, lesson 19 CoC/ChoCH), **0,3%** (lesson 10 SR horizontal,
  lesson 06 top-down), **0,5%** (lesson 18 SR dinamis); lesson 27 liquidity:
  beri buffer di luar cluster / tunggu sweep dulu. Standar kurikulum 0,25%,
  maks 0,5%.
- (b) Metode MK sendiri TIDAK menyebut buffer — SL-nya di bawah entry candle /
  EMA21 mana yang lebih dekat, tanpa buffer. Buffer adalah tambahan dari
  kurikulum + praktik manual Melatix, bukan dari MK.
- (c) Analisis SL-reversal 24 Nov mendukung ide ini: SL terlalu rapat (median
  risiko 0,5%; 3 dari 4 trade SL nyata risikonya 0,05–0,13%); 79–84% puncak
  pasca-entry adalah wick rejection (bukan close); median hidup trade SL hanya
  2–3 candle; 3/4 trade SL sampel sempat naik dulu tapi kena wick-stop.
- (d) TAPI forward test SL 0,5ATR (SL lebih lebar) justru avg R lebih rendah
  (#3 +0,114R vs #1 +0,185R; #4 +0,158R vs #2 +0,225R) — SL lebih lebar tidak
  otomatis lebih baik; paired #3 vs #1 (149 pasang, BLOCKED-REKAP.md): 18
  diselamatkan SL lebar, 72 keduanya kena SL, 12 kebalikan — SL lebih lebar
  mengubah timing, bukan expectancy.

### 8.2 Hasil backtest kandidat buffer (Grid C — event BASE 15M identik, 4.719 event)

| Buffer | TP-def | Trade | WR | Avg R | SE | PF | MDD | Fee 0,02% | Risk/trade | Hold | Paired diff vs no-buffer | SL→TP | TP→SL |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| — (no-buffer) | — | 3.845 | 38,73% | +0,162 | 0,024 | 1,264 | 96R | +0,066 | 0,618% | 1,7 jam | — | — | — |
| **0,25%** | **(i) TP menjauh** | 3.396 | 41,11% | **+0,233** | 0,025 | 1,395 | 72,9R | +0,204 | 0,875% | 3,1 jam | **+0,077** | 309 | 223 |
| 0,25% | (ii) TP tetap | 3.633 | 51,31% | +0,169 | 0,019 | 1,348 | 58,3R | +0,141 | 0,873% | 2,3 jam | +0,011 | 460 | 0 |
| 0,3% | (i) TP menjauh | 3.319 | 41,16% | +0,234 | 0,026 | 1,398 | 89,8R | +0,208 | 0,925% | 3,5 jam | +0,086 | 336 | 242 |
| 0,3% | (ii) TP tetap | 3.607 | 53,01% | +0,165 | 0,019 | 1,352 | 56,9R | +0,139 | 0,923% | 2,4 jam | +0,010 | 521 | 0 |
| 0,5% | (i) TP menjauh | 2.983 | 42,88% | **+0,285** | 0,027 | 1,498 | 73,0R | +0,265 | 1,133% | 5,0 jam | **+0,149** | 411 | 265 |
| 0,5% | (ii) TP tetap | 3.469 | 58,95% | +0,161 | 0,017 | 1,393 | 43,5R | +0,141 | 1,126% | 2,8 jam | +0,014 | 712 | 0 |
| ATR 0,1x | (i) TP menjauh | 3.726 | 39,51% | +0,185 | 0,024 | 1,306 | 79,0R | +0,134 | 0,681% | 2,0 jam | +0,030 | 120 | 83 |
| ATR 0,1x | (ii) TP tetap | 3.786 | 42,16% | +0,168 | 0,022 | 1,291 | 75,0R | +0,117 | 0,682% | 1,8 jam | +0,007 | 131 | 0 |
| ATR 0,25x | (i) TP menjauh | 3.575 | 40,00% | +0,200 | 0,025 | 1,333 | 83,0R | +0,161 | 0,776% | 2,4 jam | +0,053 | 219 | 157 |
| ATR 0,25x | (ii) TP tetap | 3.717 | 46,62% | +0,171 | 0,021 | 1,320 | 72,4R | +0,132 | 0,778% | 2,0 jam | +0,013 | 298 | 0 |

Pada subset MTF-1H (2.993 event): 0,25% TP(i) +0,205R (paired +0,041; SL→TP 170
vs TP→SL 141); 0,5% TP(i) +0,248R (paired +0,104; 240 vs 174); TP(ii) di
keduanya ≈ no-buffer (paired −0,014 / −0,003). Pola yang sama: TP(i) menaikkan
avg R, TP(ii) tidak.

**Koreksi bug yang ditemukan saat kajian:** run pertama grid ini sempat
mengkredit TP(ii) sebagai +2,0R penuh padahal TP(ii) hanya bergerak 2R_lama ≈
1,1R_baru — hasilnya menggelembung palsu (0,5% TP(ii) sempat terbaca +0,769R,
PF 2,87). Sudah diperbaiki (simulator custom, TP dikredit sebesar jarak aktual /
risk baru; assert: identik dengan `simulate_events` pada event tanpa buffer,
3.845 trade). Semua angka TP(ii) di atas adalah hasil koreksi.

### 8.3 Keputusan: buffer 0,25% + TP(i) — dan alasannya

- **Definisi TP yang dipilih: TP(i)** — TP = entry ± 2R dari SL BARU yang sudah
  ber-buffer (TP menjauh, RR tetap 2). Alasan: (1) TP(i) mempertahankan identitas
  metode (RR selalu 2) — yang berubah hanya penempatan SL; TP(ii) mengubah RR
  efektif menjadi ~1,1R (pada buffer 0,5%: R_baru ≈ 1,83× R_lama, TP 2R_lama =
  1,09R_baru) — itu sistem yang berbeda (mendekati 1:1, WR 51–59%) bukan "MK +
  buffer"; (2) TP(i) memberi kenaikan expectancy yang nyata (paired +0,077 s.d.
  +0,149), TP(ii) praktis NOL (paired +0,010 s.d. +0,014) meski WR melonjak —
  TP(ii) menukar ukuran kemenangan dengan frekuensi: expectancy sama, varians
  lebih rendah (MDD terpangkas 40–55%). Bila yang dicari adalah expectancy,
  TP(i) jawabannya; bila yang dicari adalah varians rendah, TP(ii) — tapi
  tujuan test #2 adalah menguji apakah buffer MEMPERBAIKI metode, jadi TP(i).
  Dampak TP(i) yang harus dicatat: TP menjauh → holding lebih lama (1,7 → 3,1
  jam pada 0,25%; 5,0 jam pada 0,5%) → lebih sedikit trade (3.845 → 3.396) dan
  lebih banyak posisi masih open saat cutoff.
- **Angka buffer: 0,25%.** Alasan: (1) standar kurikulum (a-priori), bukan nilai
  maksimum ex-post — 14 kandidat diuji pada data yang sama, dan memilih 0,5%
  karena ia yang tertinggi adalah data-snooping klasik (peringatan skill:
  validasi exit yang menjanjikan pada data out-of-sample SEBELUM forward test —
  forward test inilah validasi out-of-sample-nya, jadi pilihannya harus yang
  berprinsip); (2) 0,25% sudah menangkap lebih dari separuh gain 0,5% (paired
  +0,077 dari +0,149) dengan distorsi paling kecil: trade −12% (vs −22% pada
  0,5%), hold 3,1 jam (vs 5,0 jam — jauh lebih sedikit posisi open saat cutoff
  3 hari), risk/trade 0,875% (vs 1,133%); (3) 0,3% praktis identik dengan 0,25%
  (+0,234R vs +0,233R; paired +0,086 vs +0,077) — selisihnya noise, tidak ada
  alasan memilih 0,3% di atas standar 0,25%; (4) buffer ATR lebih lemah di semua
  ukuran (paired maks +0,053) dan lebih rumit diimplementasi — DITOLAK.
  Dicatat jujur: bila Melatix memilih 0,5% demi keterukuran efek yang lebih
  besar dalam 3 hari (paired diff +0,149R ≈ 2x lipat 0,25%), itu defensibel —
  tapi kajian merekomendasikan 0,25% sebagai pilihan berprinsip; bila forward
  test 0,25% menunjukkan paired diff positif, test berikutnya boleh mencoba 0,5%.
- **Berlaku SAMA di T2-1b, T2-2a, T2-2b, T2-3, T2-4a, T2-4b. T2-1 TIDAK pakai
  buffer** (kontrol original, keputusan 27 Nov 01:11 WIB). Konsekuensinya:
  T2-1 (universe top-200, tanpa buffer) adalah pembanding lintas-test yang
  paling bersih vs test #1 #1 (beda hanya universe); T2-1b adalah baseline untuk
  semua varian ber-buffer lainnya. Efek buffer diuji di forward test via pasangan
  T2-1b vs T2-1 (§9.0).

---

## 9. Poin 6 — Statistik + perbandingan yang dipra-daftarkan

7 varian = risiko cherry-picking varian terbaik setelah hasil keluar. Maka
perbandingan utama ditetapkan SEBELUM test jalan (di bawah). Ukuran utama di semua
perbandingan: **avg R per closed trade + CI 95% + PF / WR / MDD**, BUKAN total R
mentah (jumlah closed berbeda; sinyal yang sama muncul di beberapa varian).

### 9.0 Efek buffer (perbandingan utama #0)

**T2-1b vs T2-1** — paired, sinyal identik, hanya SL beda. Hitung: flips (berapa
wick-stop terselamatkan SL→TP vs TP hilang TP→SL), paired-diff avg R + CI-nya,
dan jumlah trade/closed di masing-masing. Ekspektasi dari backtest: paired diff
+0,077R (0,25% TP(i)); SL→TP 309 vs TP→SL 223 pada 3.341 trade berpasangan.

### 9.a Grup 15M — efek filter (dibandingkan vs T2-1b, BUKAN vs T2-1)

- **T2-2a vs T2-1b** (efek filter 1H); **T2-2b vs T2-1b** (efek filter 1H+4H);
  **T2-2b vs T2-2a** (efek penambahan filter 4H di atas 1H). *(REVISI 27 Nov
  2026: semula "efek filter 4H" / "efek penambahan filter 1H di atas 4H" —
  berubah karena T2-2a diganti dari filter 4H menjadi filter 1H. Lihat Addendum
  27 Nov 22:56 WIB.)*
- PENTING: varian MTF ber-buffer dibandingkan vs T2-1b (baseline ber-buffer),
  agar efek MTF tidak tercampur efek buffer. Membandingkan 2a/2b vs T2-1 akan
  mengacaukan dua efek sekaligus — DILARANG di evaluasi.
- Struktur subset: 2b ⊂ 2a ⊂ 1b (filter hanya membuang sinyal, SL/TP identik) —
  jadi selain avg R masing-masing, laporkan avg R sinyal yang DIBLOKIR tiap
  langkah filter (seperti counterfactual Grid A): bila yang diblokir avg R-nya
  ≥ yang disimpan, filter tidak menyeleksi kualitas.

### 9.b Grup 1H — efek timeframe entry + filter HTF

- **T2-3 vs T2-1b** (efek timeframe entry, keduanya ber-buffer) — head-to-head
  memakai **jendela tumpang-tindih 27–30 Nov (3 hari pertama)**; statistik
  masing-masing varian atas jendela penuhnya dilaporkan terpisah. Alasan:
  T2-1b hanya jalan 3 hari, T2-3 jalan 5–10 hari — membandingkan jendela penuh
  akan mencampur efek durasi.
- **T2-4a vs T2-3** (efek filter 4H di entry 1H); **T2-4b vs T2-3** (efek filter
  4H+1D); **T2-4b vs T2-4a** (efek penambahan filter 1D). Struktur subset sama
  seperti 9.a (4b ⊂ 4a ⊂ T2-3).
- **T2-1 vs test #1 #1** (lintas-test): aturan identik, beda hanya universe
  (top-200-USDT + BTC/ETH masuk vs universe test #1 yang bug) — pembanding
  paling bersih untuk mengukur efek perbaikan universe. Dilaporkan sebagai
  perbandingan sekunder, bukan verdict utama (jendela waktu berbeda).

### 9.c Aturan analisis lainnya

- Verdict per varian: avg R + CI95; "terbukti" hanya bila CI tidak mencakup 0
  DAN replikasi arah backtest — standar yang sama dengan evaluasi test #1.
- Perbandingan antar varian: selisih avg R + SE selisih (atau paired-diff bila
  sinyal identik); selisih < 2 SE = noise, jangan diklaim sebagai kemenangan.
- Total R TIDAK dipakai untuk verdict; total R keempat/ketujuh ledger TIDAK boleh
  dijumlahkan (sinyal yang sama muncul di beberapa varian).
- Ranking per koin/token + kelompok market-cap (MC) dihitung FRESH dari
  ledger final saat evaluasi (bukan draft pagi) — perintah 26 Nov 07:57 WIB yang
  tetap berlaku. Kelompok MC: top-10 / 50 / 100 / 150 / 200 + other
  (lihat bullet berikut). Karena universe test #2 adalah top-200 volume,
  kelompok "bukan-top-200 volume" seharusnya kosong — bila ada, laporkan
  sebagai anomali, bukan sebagai kelompok. Format rekap per koin/token
  (direvisi 27 Nov 15:41 WIB, perintah Melatix): per varian (ledger
  masing-masing — jangan digabung antar varian, sinyal yang sama muncul di
  beberapa varian), kolom posisi, closed, TP, SL, avg R, diurutkan berdasarkan
  rank MC (MC tertinggi dulu; tanpa MC — mis. SQQQ — di akhir, dicatat
  terpisah). Hanya koin/token yang pernah di-trade yang di-list; yang tidak
  pernah di-trade tidak perlu dicantumkan.
- **Kelompok market-cap (MC) untuk evaluasi akhir (direvisi 27 Nov 15:18 WIB,
  disamakan 28 Nov 11:24 WIB, perintah Melatix — SEBELUM hasil keluar, bukan cherry-picking):** analisis
  utama (verdict) tetap pada **overall** — seluruh universe fixed-200
  (top-200 volume USDT 24j saat snapshot test, 27 Nov 09:09 WIB). Selain itu
  evaluasi akhir WAJIB melaporkan analisis yang sama (avg R + CI95, WR, PF,
  total R, ranking varian) yang dibatasi pada kategori berbasis **market cap,
  bukan volume: MC top-10, MC top-50, MC top-100, MC top-150, MC top-200** (tier
  kumulatif) **plus kategori other (MC di luar top-200 + tanpa MC)**. Aturan lama
  (tier inti top-150/top-100 berbasis volume USDT saat evaluasi, 09:22/09:28
  WIB) DIGANTI oleh aturan ini — tier berbasis volume tidak lagi dipakai.
  Peringkat MC diukur saat evaluasi (sumber: CoinGecko market_cap_rank; bila
  CoinGecko tidak mencakup suatu simbol, pakai CoinMarketCap; simbol tanpa MC
  sama sekali — mis. SQQQ, perpetual ETF non-kripto — masuk kategori "other"
  dan dicatat terpisah). Caveat yang sama berlaku: peringkat MC
  saat evaluasi belum tentu sama dengan saat sinyal terjadi, terutama di dekat
  batas 10/50/100/150/200; bila ranking varian / arah kesimpulan berubah antar
  kategori, laporkan perubahan itu secara eksplisit, jangan sembunyikan.
  Catatan: MC top-10 memperkecil sampel paling banyak (terutama grup 1H yang
  sudah kecil), jadi CI-nya akan lebih lebar — itu harga yang dibayar untuk
  ketahanan, bukan alasan membuangnya.
- **Implementasi:** reuse SATU mesin sinyal per entry TF (15M dan 1H) + layer
  filter per varian — bukan 7 scanner independen penuh (hemat token/waktu).
  T2-1 dan T2-1b berbagi mesin sinyal yang sama persis, hanya layer SL yang beda.
  Satu ledger per varian; blocked dicatat dengan alasan (MTF-1H / MTF-4H /
  MTF-1D / max-open) + counterfactual-nya bila memungkinkan.

---

## 10. Langkah implementasi (menunggu keputusan Melatix)

1. **Melatix memutuskan** atas kajian ini (setuju desain di atas / ubah EMA /
   buffer / risk / durasi). Bila ada perubahan, perbarui §1.1 dan pra-daftaran §9
   SEBELUM test jalan — jangan ubah definisi di tengah test.
2. **Snapshot universe top-200** dari OKX `/market/tickers` (volCcy24h × last,
   USDT-SWAP saja) saat test dimulai; simpan daftar + timestamp di
   `mk-method-mtf/` (mis. `universe_test2_20261127.json`). Fixed list untuk
   ketujuh varian.
3. **Satu mesin sinyal per entry TF** (15M: reuse + adaptasi `mtf_scan.py`;
   1H: mesin baru dengan aturan yang sama pada candle 1H) + layer filter per
   varian (1H-EMA50, 4H-EMA50, 1D-EMA50) + layer SL (buffer 0,25% kecuali T2-1)
   + layer cap max-open (cek open sebelum fill) + pencatatan blocked beralasan.
4. **Ledger baru per varian** (7 ledger terpisah; JANGAN pakai ulang
   `paper_ledger.json` test #1; penomoran T2-1/T2-1b/dst. — JANGAN pakai ulang
   #3/#4 lama agar tidak tertukar). Ledger mencatat juga kurva ekuitas hipotetis
   pada risk 0,5% di samping R, plus hitungan blocked max-open.
5. **Cron baru (2 cron):** grup 15M per 15 menit (:01/:16/:31/:46 WIB);
   grup 1H per 1 jam (:01 setelah close 1H). Keduanya mulai Jum 27 Nov 2026
   setelah keputusan. Cron rekap per jam yang sudah ada TIDAK diubah (masih
   melayani own-method v1/v2 s.d. 2 Des).
6. **Space Uji Metode Trading:** daftarkan 7 metode baru, id 8–14, dengan
   definisi §1.1. Verifikasi angka Space vs ledger seperti test #1 (selisih
   total R < 0,001R; posisi expired/tak-ter-fill dicatat 0R).
7. **Evaluasi:** grup 15M 30 Nov 22:00 WIB; grup 1H interim 2 Des 22:00 WIB
   (bareng evaluasi own-method) + final 7 Des 22:00 WIB bila diperpanjang
   (kriteria §6.3). Evaluasi memakai pra-daftaran §9 — tidak ada perbandingan
   baru yang ditambahkan setelah melihat hasil.

---

## 11. Risiko utama + catatan terbuka

1. **Sampel grup 1H terlalu kecil** — risiko terbesar test #2. T2-4b hanya
   ~10 closed dalam 5 hari (CI ±0,9R). Mitigasi: perpanjangan s.d. 10 hari +
   penilaian lewat perbandingan berpasangan, bukan verdict mandiri (§5–§6).
2. **Penyesuaian EMA** — EMA50 di 4H (200 jam) dan 1D (50 hari) sangat lambat;
   filter 1D praktis konstan selama test. Bila 4a/4b ≈ T2-3, itu bukti filter
   lambat tidak membantu — bukan bukti "tren besar tidak penting".
3. **SL buffer 0,25%** — efeknya kecil (paired +0,077R di backtest) dan bisa
   hilang dalam noise forward test (SE ~0,12–0,15R per varian; paired SE lebih
   kecil tapi tetap ~0,07R pada n≈130). Bila T2-1b vs T2-1 ≈ 0, itu HASIL
   (buffer tidak terbukti), bukan kegagalan test.
4. **Risk 0,5% + cap 10** — aman menurut hitungan MDD kronologis, tapi MDD
   kronologis #3/#4 dan varian buffer adalah ESTIMASI (faktor koreksi) — bila
   MDD live melebihi perkiraan, evaluasi harus melaporkannya dan risk untuk
   test berikutnya ditinjau ulang. Jangan naikkan ke 1% di tengah test.
5. **Backtest ≠ forward test** — semua angka backtest di kajian ini berasal dari
   15 simbol Jan–Okt 2025 (satu rezim pasar, tanpa slippage, entry diasumsikan
   ter-fill di close). Forward test adalah arbiter; bila forward test
   berlawanan arah dengan backtest (seperti SL 0,5ATR di test #1), forward test
   yang menang.
6. **3 posisi paper test #1 masih open** saat cron dimatikan (#2: ENA long sejak
   26 Nov 07:00, APT long 21:00, PI short 21:30 — plus posisi open #1/#3/#4,
   total 35 posisi + 3 pending saat evaluasi). Tidak ada scanner yang menutupnya
   lagi — perlu dipantau manual atau diputuskan nasibnya terpisah dari test #2.
   Test #2 TIDAK mengambil alih posisi-posisi itu (ledger baru, sinyal baru).
7. **Data-snooping:** 14 kandidat buffer + 10 varian filter/entry diuji pada
   data backtest yang sama. Pilihan kajian (EMA50, buffer 0,25%) sengaja diambil
   dari prinsip a-priori (standar kurikulum + praktik standar), BUKAN dari nilai
   maksimum backtest — supaya forward test tetap menjadi validasi out-of-sample
   yang jujur.

---

## Lampiran — sumber data kajian ini

- Evaluasi akhir test #1, 26 Nov 2026 22:00 WIB: `mk-method/BACKTEST-REPORT.md`
  (§ "Forward test 2–3 hari", "Kelompok volume USDT") + `mk-method-mtf/BACKTEST-REPORT.md`
  (§ "Forward test (evaluasi akhir — 26 Nov 2026, 22:00 WIB)") +
  `~/workspace/goals/trading-kripto-space-and-curriculum/hidden_files/mk_eval_20261126_final.json`
  (angka cocok satu sama lain).
- Backtest MTF: `mk-method-mtf/BACKTEST-REPORT.md` + `mtf_backtest.py`
  (BASE 3.845/+0,162R; MTF-1H 2.424/+0,177R; MTF-4H 2.063/+0,159R).
- Backtest varian SL: `mk-method/BACKTEST-REPORT.md` (§ "Varian SL") +
  `mk-method/backtest_sl_variants_results.json` (SL 0.5ATR: #1 +0,292R,
  MTF-1H +0,263R — TIDAK tereplikasi di forward test).
- Analisis SL-reversal: `mk-method/ANALISIS-SL-REVERSAL.md` (24 Nov 2026).
- Blocked MTF + paired SL: `mk-method-mtf/BLOCKED-REKAP.md` +
  `blocked_rekap.json` (update 27 Nov 04:08 WIB: 53 terblokir, 52 close,
  19 TP/33 SL, +5,00R; paired #1 vs #3: 149 pasang, 18 diselamatkan/72
  keduanya SL/12 kebalikan; paired #2 vs #4: 106 pasang, 10/53/5).
- Backtest baru kajian ini: `mk-method-mtf/kajian_test2_backtest.py` +
  `mk-method-mtf/kajian_test2_results.json` (Grid A/B/C/D; cek konsistensi
  A0/A1/A2 match persis; koreksi bug TP(ii) tercatat di §8.2).
- Ledger test #1 (4 file, hitungan max-open + replay cap §7.4 dihitung fresh
  dari sini): `mk-method/paper_ledger.json` (#1),
  `mk-method-mtf/paper_ledger.json` (#2),
  `mk-method-sl05atr/paper_ledger.json` (#3),
  `mk-method-mtf-sl05atr/paper_ledger.json` (#4).
- Cek live OKX `/market/tickers` 27 Nov ~08:10 WIB: 557 ticker USDT-SWAP,
  TIDAK ada `volCcyQuote24h`; BTC ~$4,12 miliar, ETH ~$3,48 miliar USDT/24j.
- Skill: `~/workspace/custom-skills/paper_forward_testing/SKILL.md`
  (scan tiap candle close; risk sama lalu bandingkan dalam R; fill expiry 4
  candle; satu aturan exit; catat perubahan rezim; sampel kecil dinyatakan
  terus terang; baseline jalan sebagai kontrol).
- Kurikulum Trading Kripto (buffer SL): lesson 06/10/11/13/18/19/27 —
  standar 0,25%, maks 0,5%.

*— Akhir kajian. Keputusan implementasi menunggu Melatix. —*

---

## Addendum 27 Nov 09:12 WIB — EMA34 + EMA100 (perintah Melatix 09:02 WIB)

**Pertanyaan Melatix:** (a) apakah EMA21 grup 1H terlalu kecil — adakah referensi
EMA antara 21–50 (mis. 32)? (b) untuk T2-4b (filter 4H+1D) mungkin pakai EMA di
atas 50 (mis. 100)? **Jawaban singkat: keduanya TIDAK memperbaiki apa pun —
entry grup 1H tetap EMA21, filter T2-4b tetap EMA50.** Detail di bawah.

**Penamaan:** Grid C/D di addendum ini BERBEDA dari Grid C (SL buffer) dan
Grid D (cap max-open) kajian utama. Di sini Grid C = entry 1H EMA34/EMA30,
Grid D = filter EMA100 pada entry EMA21.

**Script:** `mk-method-mtf/addendum_ema34_ema100.py`, hasil mentah
`mk-method-mtf/addendum_ema34_ema100_results.json`. Setup IDENTIK Grid B
kajian (Binance UM Jan–Okt 2025, 15 simbol, 304 hari; screening top-3/bottom-3
+ quote volume > $5M; entry vol-mult + avoid-on; TP1 2R; timeout 48 jam; exit
di candle 15M; SL menang bila seri; satu posisi per simbol; TANPA buffer SL).
MDD di addendum ini KRONOLOGIS (urut exit_ts) — bukan grouped per-simbol.

### A.1 Reproduksi baseline — MATCH persis

| Varian | Trade | Avg R | Status |
|---|---|---|---|
| B1 EMA21, tanpa filter | 718 | +0,211 | MATCH (718 / +0,211) |
| B5 EMA21 + 4H50 + 1D50 | 196 | +0,087 | MATCH (196 / +0,087) |

Reproduksi cocok 0,000R / 0 trade. Setup terverifikasi — grid baru dapat
dipercaya. Catatan tambahan dari reproduksi: MDD kronologis B1 = 16,7R
(grouped 24,3R) dan B5 = 11,0R (grouped 25,0R) — sekali lagi mengonfirmasi
koreksi §7.2 (MDD grouped melebih-lebihkan ~1,5–2,3x).

### A.2 Grid C — entry 1H EMA34 / EMA30

| Varian | Event | Trade | Trade/hari | WR | Avg R | SE | PF | MDD krono | Fee 0,02% | Risk/trade | Hold |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B1 EMA21, tanpa filter | 788 | 718 | 2,36 | 40,67% | +0,211 | 0,055 | 1,355 | 16,7R | +0,146 | 1,173% | 5,8 jam |
| **C1 EMA34, tanpa filter** | 641 | 596 | 1,96 | 39,26% | +0,169 | 0,060 | 1,278 | 30,7R | +0,115 | 1,143% | 5,9 jam |
| C2 EMA34 + 4H50 | 331 | 309 | 1,02 | 36,89% | +0,089 | 0,082 | 1,142 | 12,0R | +0,062 | 1,225% | 6,1 jam |
| C3 EMA34 + 4H12 | 400 | 372 | 1,22 | 40,86% | +0,211 | 0,076 | 1,358 | 21,7R | +0,190 | 1,255% | 6,7 jam |
| C4 EMA34 + 4H50 + 1D50 | 166 | 156 | 0,51 | 37,18% | +0,105 | 0,116 | 1,167 | 12,0R | +0,081 | 1,252% | 5,8 jam |
| C5 EMA34 + 4H100 + 1D100 | 140 | 132 | 0,43 | 37,12% | +0,101 | 0,126 | 1,161 | 12,0R | +0,070 | 1,160% | 5,9 jam |
| C6 EMA30, tanpa filter | 683 | 633 | 2,08 | 40,44% | +0,203 | 0,058 | 1,340 | 19,7R | +0,119 | 1,138% | 5,9 jam |

Uji selisih vs B1 (SE gabungan) dan vs B5; selisih berpasangan (trade yang
sama: symbol + entry_ts + direction) sebagai pembanding:

| Varian | vs B1: selisih / z | vs B5: selisih / z | Paired vs B1: selisih / z (n) |
|---|---|---|---|
| C1 EMA34 | −0,042 / −0,52 | +0,082 / +0,69 | −0,043 / −1,22 (n=558) |
| C2 EMA34+4H50 | −0,122 / −1,24 | +0,002 / +0,02 | +0,025 / +0,86 (n=291) |
| C3 EMA34+4H12 | 0,000 / 0,00 | +0,124 / +0,97 | +0,004 / +0,14 (n=343) |
| C4 EMA34+4H50+1D50 | −0,106 / −0,83 | +0,018 / +0,12 | +0,050 / +1,20 (n=146) |
| C5 EMA34+4H100+1D100 | −0,110 / −0,80 | +0,014 / +0,09 | +0,058 / +0,98 (n=128) |
| C6 EMA30 | −0,008 / −0,10 | +0,116 / +0,98 | −0,032 / −1,04 (n=607) |

Counterfactual event terblokir (disimulasikan seolah di-trade): C2 yang
diblokir 4H50 avg **+0,258R** (n=291) vs yang disimpan +0,089R; C3 yang
diblokir 4H12 avg +0,114R (n=237) vs yang disimpan +0,211R — SATU-SATUNYA
filter di addendum ini yang membuang trade di bawah rata-rata varian; C4
yang diblokir +0,189R (n=441) vs +0,105R; C5 yang diblokir +0,183R (n=466)
vs +0,101R.

**Interpretasi Grid C — EMA34 TIDAK memperbaiki entry 1H:**
- C1 vs B1: avg R turun −0,042R (tidak signifikan, z −0,52 gabungan /
  −1,22 paired — arahnya negatif di kedua uji), trade −17% (596 vs 718),
  dan MDD kronologis melonjak 16,7R → **30,7R** (hampir 2x). EMA yang lebih
  lambat memberi sinyal lebih sedikit, avg R lebih rendah, DAN drawdown lebih
  dalam. Tidak ada satu pun ukuran yang membaik.
- C6 (EMA30, pembanding): +0,203R ≈ B1 (selisih −0,008R, z −0,10) dengan
  trade −12% dan MDD 19,7R vs 16,7R. Polanya monoton: makin lambat EMA entry
  (21 → 30 → 34), makin sedikit trade dan makin rendah/buruk avg R dan MDD —
  tanpa satu pun perbaikan. EMA30 juga bukan perbaikan, hanya B1 yang lebih
  sedikit sampelnya.
- C3 (EMA34+4H12) = +0,211R, persis sama dengan B1 — tapi di bawah B3
  (EMA21+4H12, +0,266R); selisih C3−B3 = −0,055R (z ≈ −0,53, noise).
  Filter 4H12 tetap filter yang "paling tidak buruk", tapi tidak ada alasan
  mengganti entry-nya ke EMA34 untuk mendapatkannya.
- C5 vs C4: mengganti filter 4b dari EMA50 ke EMA100 pada entry EMA34 tidak
  mengubah apa pun (+0,101R vs +0,105R, selisih −0,004R) — hanya mengurangi
  trade 156 → 132.

### A.3 Grid D — filter EMA100 pada entry EMA21

| Varian | Event | Trade | Trade/hari | WR | Avg R | SE | PF | MDD krono | Fee 0,02% | Risk/trade | Hold |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B1 EMA21, tanpa filter | 788 | 718 | 2,36 | 40,67% | +0,211 | 0,055 | 1,355 | 16,7R | +0,146 | 1,173% | 5,8 jam |
| B5 EMA21 + 4H50 + 1D50 | 209 | 196 | 0,64 | 36,22% | +0,087 | 0,103 | 1,136 | 11,0R | −0,052 | 1,256% | 5,3 jam |
| **D1 EMA21 + 4H100** | 379 | 355 | 1,17 | 38,31% | +0,135 | 0,077 | 1,219 | 16,7R | +0,046 | 1,213% | 5,7 jam |
| D2 EMA21 + 4H50 + 1D100 | 159 | 147 | 0,48 | 34,69% | +0,041 | 0,118 | 1,062 | 13,0R | −0,138 | 1,192% | 5,5 jam |
| D3 EMA21 + 4H100 + 1D50 | 236 | 222 | 0,73 | 37,39% | +0,122 | 0,098 | 1,194 | 14,0R | −0,006 | 1,215% | 5,3 jam |
| **D4 EMA21 + 4H100 + 1D100** | 174 | 162 | 0,53 | 34,57% | +0,037 | 0,112 | 1,057 | 16,0R | −0,130 | 1,154% | 5,5 jam |

Uji selisih vs B1 dan vs B5 (SE gabungan). Catatan metodologis: uji
berpasangan (paired) untuk varian filter TIDAK bermakna — entry-nya identik
(EMA21), jadi trade yang disimpan di kedua varian adalah trade yang SAMA
persis dengan outcome yang sama; paired diff = 0,0 menurut konstruksi.
Alat yang benar untuk filter adalah counterfactual event terblokir:

| Varian | vs B1: selisih / z | vs B5: selisih / z | Yang diblokir (counterfactual) |
|---|---|---|---|
| D1 4H100 | −0,076 / −0,80 | +0,048 / +0,37 | +0,283R (n=373) vs disimpan +0,135R |
| D2 4H50+1D100 | −0,170 / −1,30 | −0,046 / −0,29 | +0,258R (n=572) vs disimpan +0,041R |
| D3 4H100+1D50 | −0,089 / −0,80 | +0,035 / +0,25 | +0,256R (n=501) vs disimpan +0,122R |
| D4 4H100+1D100 | −0,174 / −1,39 | −0,050 / −0,33 | +0,265R (n=557) vs disimpan +0,037R |

**Interpretasi Grid D — EMA100 MEMPERBURUK 4b, bukan memperbaikinya:**
- D4 (T2-4b bila pakai EMA100): +0,037R vs B5 +0,087R (selisih −0,050R,
  z −0,33 — tidak signifikan secara formal, tapi arahnya negatif di semua
  ukuran: WR 34,57% vs 36,22%, PF 1,057 vs 1,136, fee-adj 0,02% **−0,130R**
  vs −0,052R — fee-adj terburuk di seluruh addendum). Trade 162 vs 196.
- Yang diblokir filter EMA100 rata-rata **+0,256–0,283R** — jauh DI ATAS
  yang disimpan (+0,037–0,135R). Pola yang sama seperti filter 4H50 di
  Grid A: filter lambat membuang trade yang LEBIH BAIK dari yang disimpan.
  Yang paling merusak adalah filter 1D100: D2 (hanya ganti 1D50 → 1D100)
  jatuh ke +0,041R; D3 (hanya ganti 4H50 → 4H100) masih +0,122R.
- D1 (4H100 saja) +0,135R vs B2 (4H50, +0,153R): selisih −0,018R, noise —
  filter 4H100 tidak lebih baik dari 4H50, hanya lebih sedikit trade
  (355 vs 373).

### A.4 Estimasi sampel 5 hari (metode §5.2: kalibrasi live/backtest 3,5x; bersih −12,5%)

| Varian | Trade/hari (backtest) | Closed 5 hari (bersih) | CI95 avg R pada n tsb |
|---|---|---|---|
| B1 EMA21 (T2-3) | 2,36 | ~36 | ±0,48R |
| C1 EMA34 | 1,96 | ~30 | ±0,53R |
| C6 EMA30 | 2,08 | ~32 | ±0,51R |
| B5 EMA21+4H50+1D50 (T2-4b) | 0,64 | ~10 | ±0,92R |
| C5 EMA34+4H100+1D100 | 0,43 | ~7 | ±1,12R |
| **D4 EMA21+4H100+1D100** | 0,53 | **~8** | **±1,01R** |

EMA34 dan EMA100 sama-sama memperkecil sampel grup 1H yang sudah kecil.
D4 dalam 5 hari hanya ~8 closed dengan CI ±1,01R — praktis tidak bisa
disimpulkan apa-apa; C5 lebih buruk lagi (~7 closed, CI ±1,12R). Bahkan
dalam 10 hari, D4 hanya ~16 closed (CI ±0,72R) vs B5 ~20 (CI ±0,64R).

### A.5 Rekomendasi tegas

1. **Entry grup 1H: TETAP EMA21. JANGAN pindah ke EMA34 (atau EMA30).**
   Alasan: EMA34 memberi avg R lebih rendah (−0,042R vs B1), trade −17%,
   dan MDD kronologis hampir 2x (30,7R vs 16,7R). EMA30 tidak berbeda dari
   B1 kecuali trade lebih sedikit. Tidak satu pun varian entry yang
   mengalahkan B1 pada ukuran apa pun. Referensi Fibonacci (34) itu nyata,
   tapi bukti backtest menolaknya untuk metode ini — "standar" bukan berarti
   "lebih baik". Tujuan Melatix (sinyal grup 1H yang agak jinak) SUDAH
   tercapai lewat pergantian TF saja: EMA21 1H = 2,36 trade/hari vs entry
   15M ~12,6 trade/hari di backtest yang sama.
2. **Filter T2-4b: TETAP EMA50 (4H dan 1D). JANGAN pindah ke EMA100 —
   sebagian maupun seluruhnya.** Alasan: D4 (+0,037R) lebih buruk dari B5
   (+0,087R) di avg R, WR, PF, dan fee-adj; filter EMA100 membuang trade
   +0,26–0,28R sambil menyimpan trade +0,04–0,14R; sampel 5 hari menyusut
   10 → ~8 closed. Pergantian 1D50 → 1D100 saja (D2, +0,041R) sudah cukup
   untuk merusak 4b; pergantian 4H saja (D3, +0,122R) tidak membantu.
   T2-4b tetap varian terlemah — itu diterima sejak awal (§5.2): nilainya
   pada perbandingan berpasangan 4b vs 4a, bukan pada verdict mandiri.
3. **Satu pengecualian yang dicatat tapi TIDAK direkomendasikan sebagai
   pengganti:** C3 (EMA34 + 4H12) = +0,211R dengan fee-adj terbaik
   (+0,190R) dan satu-satunya filter yang membuang trade di bawah rata-rata
   (+0,114R diblokir vs +0,211R disimpan). Tapi C3 tidak mengalahkan B3
   (EMA21 + 4H12, +0,266R) dan tidak mengalahkan B1 — jadi tidak ada alasan
   mengganti entry ke EMA34 demi C3. Bila Melatix ingin satu probe tambahan
   untuk filter 4H12 di grup 1H, varian itu adalah B3 (sudah ada di kajian),
   bukan C3.
4. **Tidak ada varian addendum yang lolos sebagai pengganti desain kajian.**
   Desain Test #2 di §10–§11 TIDAK BERUBAH: T2-3 EMA21, T2-4a 4H50,
   T2-4b 4H50+1D50. Addendum ini MENUTUP pertanyaan EMA34 dan EMA100 dengan
   bukti, bukan membuka varian baru. Implementasi Test #2 tetap menunggu
   keputusan Melatix atas kajian + addendum ini.

*— Akhir addendum. Keputusan implementasi menunggu Melatix. —*

---

## Addendum 27 Nov 2026 22:56 WIB — Revisi desain T2-2a: filter 4H → filter 1H (keputusan Melatix)

**Latar:** Pada rekap 22:04 WIB, T2-2a dan T2-2b tercatat hasil sementara sama
persis (20 closed, −2,0R). Pengecekan 22:30 WIB membuktikan keduanya memang
diterapkan dengan benar (MOODENG short 13:30 kena blokir `mtf-1h` di 2b dan
`mtf-4h` di 2a) — kesamaan itu karena dari 26 sinyal, filter 1H baru sekali
menolak dan sinyal itu juga ditolak 4H (0 kasus pembeda). Melatix lalu
menanyakan apakah T2-2a seharusnya 1H, dan menjelaskan logikanya: pola yang
dimaksud adalah [TF-lebih-rendah saja, TF-lebih-rendah + TF-lebih-tinggi],
yaitu [1H, 1H+4H] di grup 15M dan [4H, 4H+1D] di grup 1H. Desain awal
([4H, 1H+4H]) keliru dari sisi ini karena 4H lebih dominan sehingga kedua
varian terlalu mirip. Melatix menyetujui perubahan + restart ("restart gapapa").

**Perubahan (HANYA T2-2a; varian lain tetap):**
- T2-2a: filter [4H EMA50] → **[1H EMA50]** (buffer 0,25% tetap).
- T2-2b tetap [1H EMA50 + 4H EMA50]. Pola baru grup 15M: [1H, 1H+4H],
  sejajar grup 1H [4H, 4H+1D].
- Perbandingan §9.a berubah: 2a vs 1b = efek filter 1H; 2b vs 2a = efek
  penambahan filter 4H di atas 1H. Struktur subset 2b ⊂ 2a ⊂ 1b tetap berlaku.

**Penanganan data v1 (filter 4H, jalan 27 Nov 09:31–22:56 WIB):**
- Ledger diarsipkan: `mk-method-test2/ledger_T2-2a_v1_4H_20261127.json`
  (22 posisi: 20 closed −2,0R + 2 pending GIGADEV/MINIMAX sinyal 22:30
  ditutup expired 0R saat penghentian). Data v1 TIDAK digabung ke evaluasi v2.
- Method Space 14 diarsipkan; method baru v2 = id 15
  (`test-2-t2-2a-v2-mk-15m-mtf-1h-ema50-buffer`).
- Ledger `ledger_T2-2a.json` direset kosong; 18 kunci dedup T2-2a dihapus dari
  `signals_state_15M.json`.
- Cron diperbarui: `mk-test2-15m-scan` (slug/id 2a baru), `test2-hourly-recap`
  (id 15), `mk-test2-15m-eval` (id 15 + perbandingan baru + catatan v1
  dikecualikan). Cron scan sempat dijeda ~22:55–23:00 WIB selama perubahan,
  lalu diaktifkan lagi.
- T2-2a v2 mulai ~23:00 WIB 27 Nov; evaluasi grup 15M tetap 30 Nov 22:00 WIB,
  sehingga sampel v2 ~2,5 hari (lebih pendek dari varian lain). Bila kriteria
  perpanjangan §6.3 terpenuhi untuk 2a, evaluasi melaporkannya dan Melatix
  yang memutuskan — bukan otomatis.

**Catatan kejujuran:** filter 1H-saja sebagai varian tunggal di grup 15M
tidak pernah di-backtest terpisah dalam kajian ini (yang di-backtest adalah
filter 1H sebagai bagian dari kombinasi, dan filter 1H-EMA50 test #1 #2).
V2 ini murni forward test; tidak ada klaim dukungan backtest untuknya.
