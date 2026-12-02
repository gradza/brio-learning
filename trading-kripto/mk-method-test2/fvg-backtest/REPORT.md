# LAPORAN BACKTEST T2-5 — Metode FVG Atif Hussain (12 kombinasi)

**Tanggal:** 28 Nov 2026 | **Status:** BACKTEST SELESAI — menunggu keputusan forward test
**Spec:** `RENCANA-T2-5-FVG-4H-15M.md` revisi v3 (28 Nov 2026) — pra-daftar, tidak diubah selama backtest
**Data:** Binance UM klines (dipakai ulang dari own-method-v3, tidak diubah); 15 simbol; walk-forward IS 2024 / OOS Jan–Okt 2025; fee 0,04% dilaporkan terpisah
**Kode + hasil:** `fvg-backtest/` — `fvg_engine.py`, `fvg_runner.py`, `verify_trade.py`, `sensitivity_tp2r.py`, `fvg_results.json`, `sensitivity_N5b_TP2R.json`

**Pelabelan (koreksi Melatix 28 Nov 08:46 WIB):** FVG murni PDF = **void (N-5b)**; N-5a (ketat 3 candle) = pembanding textbook ICT, bukan versi PDF. N-5b+1H = PDF + modifikasi filter 1H.

---

## 1. Ringkasan eksekutif

- **3 dari 12 kombinasi lolos target pra-daftar** (OOS avg R ≥ +0,10R, PF ≥ 1,2, n ≥ 30, fee-adj 0,04% > 0, IS avg R > 0): **B-5d, B-5d+1H, B-5a+1H**.
- **Pemenang statistik: B-5d (OTE, tanpa 1H)** — OOS **+0,516R, PF 1,673, n=833, t=4,50**, fee-adj +0,439, 2,74 sinyal/hari. Satu-satunya kombinasi dengan t-stat yang meyakinkan.
- **Versi PDF murni (N-5b) nyaris lolos** — OOS +0,123R, n=328, fee-adj +0,087, IS +0,046; hanya PF yang gagal, **1,179 vs 1,20 (selisih 0,021)**.
- **Filter 1H tidak membantu secara umum** (detail §4): dia membantu hanya B-5a, netral/merugikan di 5 keluarga lain, dan di semua tempat memangkas frekuensi sinyal 40–75%.
- **OB (B-5c) banjir dan gagal** — 5,26 sinyal/hari, 84% SL, MDD IS 548,6R. Definisi OB yang dipakai terlalu longgar (lihat §5.3).
- **Peringatan terpenting:** dengan frekuensi sinyal terukur, forward test 2,5 hari (28–30 Nov) hanya akan menghasilkan ~13 trade untuk keempat kombinasi rekomendasi gabungan — **tidak cukup untuk vonis** (aturan plan: n ≥ 10 per varian). Uji 2,5 hari hanya memvalidasi mesin, bukan edge. Vonis butuh ~2 minggu (lihat §3.3).

---

## 2. Tabel hasil (IS 2024 / OOS Jan–Okt 2025)

Target pra-daftar: OOS avg R ≥ +0,10 **dan** PF ≥ 1,2 **dan** n ≥ 30 **dan** fee-adj 0,04% > 0 **dan** IS avg R > 0.

| Kombinasi | IS avg R (n) | OOS avg R | OOS PF | OOS n | OOS WR | OOS t | OOS MDD | fee-adj 0,04% | sinyal/hari OOS | Vonis |
|---|---|---|---|---|---|---|---|---|---|---|
| N-5a (ketat) | +0,197 (404) | +0,072 | 1,102 | 353 | 28,6% | 0,79 | 22,9R | +0,035 | 1,16 | GAGAL (avgR, PF) |
| N-5a+1H | +0,178 (222) | −0,038 | 0,948 | 185 | 26,0% | −0,31 | 25,6R | −0,078 | 0,61 | GAGAL |
| **N-5b (PDF murni, void)** | +0,046 (361) | **+0,123** | 1,179 | 328 | 30,2% | 1,27 | 18,2R | +0,087 | 1,09 | **NYARIS — gagal PF 0,021** |
| N-5b+1H | +0,148 (218) | +0,127 | 1,186 | 210 | 29,5% | 1,06 | 23,7R | +0,094 | 0,70 | NYARIS — gagal PF 0,014 |
| B-5a (FVG ketat) | −0,109 (162) | +0,355 | 1,487 | 151 | 27,2% | 1,65 | 18,5R | +0,289 | 0,50 | GAGAL (IS < 0) |
| B-5a+1H | +0,178 (43) | +0,581 | 1,813 | 42 | 28,6% | 1,15 | 8,3R | +0,528 | 0,14 | **LOLOS (target) — tapi lihat §3.2** |
| B-5b (FVG void) | −0,211 (115) | −0,060 | 0,920 | 113 | 25,7% | −0,36 | 20,8R | −0,102 | 0,38 | GAGAL |
| B-5b+1H | −0,207 (44) | −0,251 | 0,674 | 35 | 22,9% | −1,01 | 14,5R | −0,290 | 0,12 | GAGAL |
| B-5c (OB) | −0,219 (2002) | +0,031 | 1,038 | 1598 | 17,7% | 0,37 | 85,6R | −0,080 | 5,26 | GAGAL |
| B-5c+1H | −0,140 (433) | −0,036 | 0,954 | 314 | 22,3% | −0,32 | 33,8R | −0,167 | 1,03 | GAGAL |
| **B-5d (OTE)** | +0,071 (1048) | **+0,516** | **1,673** | 833 | 23,4% | **4,50** | 38,0R | **+0,439** | 2,74 | **LOLOS** |
| **B-5d+1H** | +0,049 (274) | **+0,440** | **1,590** | 189 | 25,4% | 2,15 | 21,2R | **+0,370** | 0,62 | **LOLOS — tapi lihat §3.2** |

Catatan: t-stat dan MDD bukan bagian dari target pra-daftar — ditampilkan sebagai konteks kekuatan bukti. MDD = max drawdown kronologis dalam R (pada risk 0,5%/trade, MDD 38R ≈ 19% ekuitas; MDD IS B-5d 131,9R ≈ 66% — lihat §5.5).

---

## 3. Rekomendasi forward test (maksimal 3–4 kombinasi)

### 3.1 Yang direkomendasikan

| # | Kombinasi | Alasan |
|---|---|---|
| 1 | **B-5d (OTE, tanpa 1H)** | Satu-satunya yang lolos dengan bukti kuat: OOS +0,516R, PF 1,673, n=833, t=4,50; frekuensi tertinggi (2,74/hari); profit OOS tersebar di 13 dari 15 simbol, bukan 1 simbol. |
| 2 | **B-5d+1H (OTE + 1H)** | Lolos target; pasangan berpasangan dengan B-5d untuk menguji efek filter 1H — pertanyaan yang Melatix ajukan. Catatan: profit OOS-nya terkonsentrasi di 10 trade teratas (di luar 10 itu avg R ≈ −0,02) — lebih rapuh dari B-5d. |
| 3 | **N-5b (PDF murni, void)** | Bukan pelolos formal (PF 1,179 vs 1,20), tapi ini versi yang Melatix maksud sejak awal; selisih PF 0,021 ada dalam noise; semua bar lain lolos (avgR +0,123, n=328, fee-adj +0,087, IS +0,046); frekuensi 1,09/hari. |
| 4 | **N-5b+1H (PDF + 1H)** | Pasangan berpasangan dengan N-5b untuk efek 1H di arm sempit; PF 1,186 (gagal 0,014); frekuensi 0,70/hari. |

### 3.2 Yang TIDAK direkomendasikan meski lolos target: B-5a+1H

B-5a+1H lolos kelima bar target (OOS +0,581R, PF 1,813, n=42, fee-adj +0,528, IS +0,178) — tapi **bukti terlemah dari semua pelolos**:
- n OOS hanya 42 dan t=1,15 (tidak signifikan).
- Seluruh profit OOS (+24,4R) berasal dari 10 trade teratas (+51,8R); **di luar 10 itu avg R = −0,86R**.
- Frekuensi 0,14 sinyal/hari → dalam 2,5 hari forward test ekspektasi **~0,35 trade (praktis nol)**. Kombinasi ini tidak bisa divalidasi dalam jendela 28–30 Nov; butuh ≥ 2 minggu.
- Bila Melatix tetap menginginkannya, perlakukan sebagai slot ke-5 dengan jendela lebih panjang — bukan pengganti salah satu dari empat di atas.

### 3.3 Durasi forward test — kejujuran tentang 2,5 hari

Frekuensi terukur (OOS) × 2,5 hari ≈ ekspektasi trade: B-5d ~7, B-5d+1H ~1,5, N-5b ~3, N-5b+1H ~2. **Total ~13 trade untuk keempatnya — tidak ada yang mencapai n ≥ 10.** Jadi forward test 28–30 Nov hanya bisa menjawab "apakah scanner/ledger/Space jalan dan apakah sinyalnya muncul seperti di backtest", **bukan** "apakah edge-nya nyata". Untuk vonis per varian (n ≥ 10): B-5d butuh ~4 hari, N-5b ~9 hari, B-5d+1H/N-5b+1H ~2 minggu. Keputusan durasi ada di Melatix — rekomendasi Brio: jalankan 28–30 Nov sebagai uji mesin, lalu perpanjang yang menjanjikan sampai checkpoint 2 Des (atau lebih) sebelum memberi vonis.

---

## 4. Perbandingan pra-daftar

### 4.1 Efek filter 1H (berpasangan, on vs off)

| Pasangan | OOS avg R off → on | OOS n off → on | Sinyal/hari off → on | Kesimpulan |
|---|---|---|---|---|
| N-5a → N-5a+1H | +0,072 → −0,038 | 353 → 185 | 1,16 → 0,61 | 1H **merugikan** (membalik avgR) |
| N-5b → N-5b+1H | +0,123 → +0,127 | 328 → 210 | 1,09 → 0,70 | Netral (avgR sama, n −36%) |
| B-5a → B-5a+1H | +0,355 → +0,581 | 151 → 42 | 0,50 → 0,14 | Membantu avgR, tapi n −72% |
| B-5b → B-5b+1H | −0,060 → −0,251 | 113 → 35 | 0,38 → 0,12 | Merugikan |
| B-5c → B-5c+1H | +0,031 → −0,036 | 1598 → 314 | 5,26 → 1,03 | Merugikan |
| B-5d → B-5d+1H | +0,516 → +0,440 | 833 → 189 | 2,74 → 0,62 | Sedikit merugikan, n −77% |

**Vonis:** logika Melatix (28 Nov 08:34 WIB) terbukti benar secara umum — patokan 4H saja sudah cukup; filter 1H bukan aturan wajib. Dia hanya membantu satu keluarga (B-5a, FVG ketat arm luas) dan di sana pun dengan harga frekuensi yang runtuh. Sebagai pembanding dia informatif; sebagai aturan dia tidak direkomendasikan.

### 4.2 Ketat vs void (definisi FVG)

- **Arm sempit:** OOS void menang (+0,123 vs +0,072), IS ketat menang (+0,197 vs +0,046); total ALL ketat menang (+0,139 vs +0,083). **Tidak ada pemenang jelas** — hasil tergantung periode.
- **Arm luas:** ketat menang telak — B-5a OOS +0,355 (IS −0,109) vs B-5b OOS −0,060 (IS −0,211). Void arm luas gagal di kedua periode.
- **Kesimpulan:** hipotesis "void = versi PDF" benar untuk arm sempit (N-5b > N-5a di OOS), tapi void **bukan** definisi yang lebih baik secara umum — di kerangka luas, FVG ketat 3 candle jauh lebih baik. Definisi void yang dipakai di sini belum diverifikasi terhadap chart contoh PDF (screenshot dari Melatix masih ditunggu — lihat §7).

### 4.3 Antar pola entry (arm luas, tanpa 1H)

OTE (+0,516) > FVG ketat (+0,355, tapi IS negatif) > OB (+0,031) > FVG void (−0,060). OTE menang karena TP-nya besar (median TP_R yang masuk 5,7R — lihat §5.4) dengan WR 23,4%: breakeven WR pada TP_R rata-rata 6,8R hanya ~13%.

---

## 5. Temuan diagnostik

### 5.1 Corong (funnel) arm sempit — kebanyakan sentuhan tidak jadi trade (N-5b)

12.039 sentuhan FVG 4H → 1.236 pola 15M terbentuk (10,3%) → 1.124 pending → 691 fill (61% pending; 433 fill expired karena harga tidak retrace ke tepi gap dalam 1 jam) → 689 trade tertutup. 9.606 sentuhan (80%) kedaluwarsa tanpa pola dalam 8 candle. **Metode ini memang jarang** — ~1 sinyal/hari untuk 15 simbol gabungan — sesuai sifatnya, bukan bug.

### 5.2 Corong arm luas — sweep itu kejadian biasa, filter level kunci yang bekerja (B-5d)

85.452 sweep-breakdown (wick di bawah level lalu close di bawah = level jebol, bukan sweep) dan 28.239 sweep bukan-di-level-kunci, vs 5.812 sweep terkonfirmasi di level kunci. Artinya: swing low 15M disapu setiap saat; yang langka adalah sweep **di dekat pool 4H** (0,5 ATR). Setelah sweep: 5.347 pola OTE terbentuk (92% sweep menghasilkan pola — OTE terbentuk di akhir run apa pun), 926 di-skip floor TP < 1,5R, 1.786 pending terinvalidasi (close menembus level 0,79 sebelum fill — 42% pending), 627 fill expired, 1.881 fill. **Sit-out:** bias 4H tidak jelas pada **39,75%** langkah 15M — hampir 40% waktu tidak ada trade yang dicari sama sekali.

### 5.3 OB banjir (B-5c) — tafsir terlalu longgar, bukan uji OB yang adil

B-5c menghasilkan 6.721 pola dari 5.630 sweep (1,19 pola per sweep) dan 5,26 sinyal/hari — melewati ambang banjir (>5/hari). Penyebab: "displacement run" didefinisikan hanya sebagai 2 candle close searah, tanpa syarat kekuatan — jadi hampir setiap sweep menghasilkan OB (candle berlawanan arah terakhir hampir selalu ada). Hasilnya: WR 17,7%, 84% SL, MDD IS 548,6R (≈ 274% ekuitas pada risk 0,5% — strategi ini akan bangkrut di IS). **Vonis: B-5c bukan bukti OB tidak bekerja; ini bukti definisi OB di sini terlalu longgar.** Uji OB yang adil butuh filter kekuatan displacement (mis. kaki ≥ 1× ATR(15M) atau run ≥ 3 candle kuat) — diusulkan sebagai varian lanjutan, bukan redefinisi diam-diam.

### 5.4 Distribusi jarak TP arm luas — TP-nya besar, itu sumber edge OTE

TP_R yang ditawarkan (semua pola yang mencapai tahap TP): B-5d mean 6,1R, median 4,7R, p90 12,6R, maks 50,4R; 17,4% di bawah floor 1,5R (di-skip). Yang masuk trade: mean 6,8R, median 5,7R. SL OTE kecil secara struktural (risk = 0,382 × kaki, karena entry di retracement 0,618 dan SL di swept level), sementara TP = pool 4H — jauh. Edge OTE = WR rendah (23,4%) × TP_R besar. Konsekuensi: hasil sangat sensitif pada beberapa trade TP besar (lihat §5.5).

### 5.5 Konsentrasi outlier — B-5d kuat, B-5d+1H dan B-5a+1H rapuh

| Kombinasi | OOS total R | Top-10 trade | Ex-top-10 avg R | IS ex-top-10 avg R |
|---|---|---|---|---|
| B-5d | +429,6 (n=833) | +159,5 (37%) | **+0,328** (masih positif) | −0,055 (negatif!) |
| B-5d+1H | +83,2 (n=189) | +86,6 (104%) | −0,02 (breakeven) | — |
| B-5a+1H | +24,4 (n=42) | +51,8 (212%) | −0,86 | — |

- **B-5d OOS kokoh:** di luar 10 trade teratas pun avg R +0,328; profit tersebar di 13/15 simbol (ETH +1,06, SOL +1,04, hanya UNI −0,03 dan LTC +0,04 yang lemah).
- **Tapi IS-nya rapuh:** total IS +74,3R seluruhnya dari 10 trade teratas (+131,8R); di luar itu avg R −0,055, dan 6/15 simbol negatif di IS. Edge OTE tidak stabil antar rezim — 2024 (IS, uptrend kuat) basisnya negatif, 2025 (OOS) basisnya positif.
- **B-5d+1H dan B-5a+1H:** profit OOS seluruhnya dari segelintir trade besar. Lolos target di atas kertas, rapuh secara statistik.

### 5.6 Sweep-break (A-B3) — TIDAK merugikan B-5d

29% fill B-5d (545/1.881) terjadi setelah harga sempat close menembus swept level antara sweep dan entry — kondisi yang secara teori seharusnya membatalkan setup (spec tidak menjadikannya invalidasi; hanya dicatat). Hasil split: OOS trade "broken" avg R **+0,841** vs "clean" +0,390; IS broken +0,023 vs clean +0,091. **Menambah invalidasi sweep-break TIDAK akan memperbaiki B-5d** (di OOS justru merugikan). Tidak ada perubahan aturan yang diusulkan dari temuan ini.

### 5.7 Sensitivitas TP 2R vs 3R (N-5b, di luar 12 kombinasi)

Penulis PDF bilang 2RR juga bagus — diuji sebagai sensitivitas terpisah (`sensitivity_tp2r.py`, bukan bagian vonis): TP 2R memberi OOS +0,085R / PF 1,136 / WR 36,9% vs TP 3R +0,123R / PF 1,179 / WR 30,2%. **TP 3R tetap lebih baik di OOS** (IS hampir sama: +0,051 vs +0,046). Pilihan pra-daftar TP 3R dipertahankan; tidak ada alasan menggantinya dengan 2R.

### 5.8 Drawdown — bahkan pemenang pun dalam

MDD kronologis: B-5d IS 131,9R (≈ 66% ekuitas pada risk 0,5%), OOS 38,0R (≈ 19%). N-5b OOS 18,2R (≈ 9%). Metode-metode ini, bila di-forward-test dengan risk 0,5%, harus siap menghadapi drawdown puluhan R. Ini bukan alasan menolak — tapi ekspektasi yang harus dicatat sebelum forward test.

---

## 6. Sanity check (hand-check 3 trade vs candle mentah)

Tiga trade N-5b dipilih acak (1 TP, 1 SL, 1 timeout) dan diverifikasi baris-per-baris terhadap candle mentah dengan `verify_trade.py`. **Ketiganya cocok persis** — zona FVG 4H (void), sentuhan, pola 15M, entry/SL/TP, fill, dan exit:

1. **LTC short TP +3,0R** (7 Jan 2026): void 4H bear [66,08, 72,53] dari crash 3 Jan; sentuhan 13:00 (high 66,39 = SL); void 15M [65,92, 66,08] terbentuk 14:45; fill 15:00 @ 65,92; TP 64,51 kena 23:45.
2. **ETH long SL −1,0R** (1 Jan 2026): void 4H bull [2234,4, 2377,59]; sentuhan 07:00; void 15M [2299,16, 2305,3] terbentuk 08:45; fill 09:00 @ 2305,3; SL 2282,97 kena 10:15.
3. **DOGE short timeout +0,80R** (29–31 Jan 2026): void 4H bear [0,08281, 0,09107]; sentuhan 20:00; void 15M [0,08084, 0,08128]; fill 21:15 @ 0,08084 (candle sebelumnya high 0,08083 — meleset 0,00001, fill baru candle berikut); timeout 48 jam @ 0,07907.

Tidak ditemukan lookahead, kesalahan level, atau fill yang mustahil. Engine arm sempit dinyatakan benar. (Arm luas memakai mesin posisi/fill yang sama; pola OB/OTE diverifikasi lewat diagnostik hitungan §5, bukan hand-check per trade — dicatat sebagai batasan.)

---

## 7. Asumsi & tafsir tambahan (di luar spec — semua didokumentasikan)

| # | Asumsi/tafsir | Rujukan spec |
|---|---|---|
| A-T1 | Semua state 4H/1H yang dipakai pada langkah candle 15M adalah state per **close-time** candle itu (candle 4H/1H yang close-nya ≤ close 15M sudah diketahui). Entry hanya dari pola yang terbentuk pada close candle sebelumnya; fill hanya pada candle-candle setelahnya. | §2 (implisit) |
| A-V1 | Void = run close monoton (naik/turun) yang berakhir di candle j; lubang diukur dari candle **sebelum run dimulai** (dibatasi span maks 8 candle); span ≥ 3; lebar ≥ 0,5 ATR. | §2.2 (definisi luas) |
| A-N1 | Anchor invalidasi arm sempit: close 15M menembus ujung jauh FVG 4H (gap terisi penuh) → setup batal. | §2.2.7 (hanya menyebut invalidasi FVG 15M) |
| A-N2 | FVG 15M harus terbentuk **setelah** sentuhan (form_i > touch_idx); pola yang selesai tepat di candle sentuhan tidak dihitung. | §2.2.3 ("baru terbentuk") |
| A-B1 | Setelah sweep, **beberapa** displacement run boleh terjadi dalam jendela 8 candle (tiap run = peluang pola baru). | §2.3 (tidak dirinci) |
| A-B2 | OB = candle berlawanan arah terakhir sebelum run, dicari maks 8 candle ke belakang dari awal run. | §2.3.3 |
| A-B3 | Close menembus swept level setelah sweep **bukan** invalidasi (spec tidak menyebutnya) — hanya dicatat sebagai diagnostik; hasilnya §5.6. | §2.3.7 |

**Batasan yang masih terbuka:**
- Definisi void (A-V1) belum diverifikasi terhadap **chart contoh PDF** — screenshot dari Melatix masih ditunggu (catatan 28 Nov 08:55 WIB). Bila chart menunjukkan definisi berbeda, void harus direvisi dan backtest diulang.
- Fill limit dimodelkan pada harga limit (bukan harga gap) — sedikit optimistis saat gap; standar backtest.
- Seleksi pemenang memakai OOS → angka pemenang optimistis (data-snooping); forward test adalah validasi sebenarnya (caveat yang sama seperti v3).
- Satu posisi per simbol per kombinasi; cap max-open 10 tidak pernah mengikat (sinyal jarang) — tidak berpengaruh pada hasil.
- Crash window 20–21 Nov 2026 berada di luar jendela backtest (2024–Okt 2025) sehingga tidak relevan di sini.

---

## 8. Vonis akhir

- **Metode Atif sebagai paket (12 kombinasi): TIDAK terbukti secara keseluruhan** — 9 dari 12 kombinasi gagal target, termasuk versi PDF murni (N-5b, gagal PF 0,021) dan kedua varian void arm luas.
- **Tapi satu pola menonjol: OTE arm luas (B-5d)** — lolos target dengan t=4,50 dan profit tersebar luas di OOS. Ini satu-satunya kandidat yang layak forward test dengan keyakinan.
- **Rekomendasi: forward test B-5d, B-5d+1H, N-5b, N-5b+1H** (maksimal 4, §3.1), dengan catatan durasi §3.3 — 2,5 hari hanya uji mesin; vonis butuh perpanjangan.
- **Tidak direkomendasikan:** B-5a+1H (lolos target tapi bukti terlemah + terlalu jarang), B-5c/B-5c+1H (OB perlu definisi ulang dengan filter kekuatan displacement), B-5b/B-5b+1H (void arm luas gagal total), N-5a/N-5a+1H (ketat arm sempit kalah dari void di OOS; +1H membalik avgR jadi negatif).
