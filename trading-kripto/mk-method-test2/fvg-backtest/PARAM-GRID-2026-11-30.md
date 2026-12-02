# GRID PARAMETER T2-5 — Eksplorasi Offline (30 Nov 2026)

**Tanggal:** 30 Nov 2026 | **Status:** SELESAI — rekomendasi untuk forward test BERIKUTNYA
**Latar:** forward test live T2-5 (28 Nov–2 Des 2026) buruk di lengan broad — B-5d live 69 closed avg **−0,376R** (backtest OOS +0,516R), B-5d+1H −0,437R; N-5b +0,091R, N-5b+1H +0,600R. Melatix menilai metodenya secara logika masuk akal dan minta dicoba kombinasi parameter yang lebih pas. **Pekerjaan ini murni backtest offline; test live TIDAK disentuh dan tetap jalan sampai mid-eval 30 Nov 22:00 WIB.**
**Kode + hasil:** `fvg-backtest/` — `fvg_engine_param.py` (salinan `fvg_engine.py` + parameterisasi OTE/SL-buffer/TP/sweep; `fvg_engine.py` ASLI TIDAK DIUBAH), `param_grid.py`, `verify_param_grid.py`, `param_grid_results.json` (15 kombinasi, semua trade).
**Konfigurasi dasar semua grid:** fill window **4 jam** (16 candle 15M = konfigurasi live), timeout fixed 48 jam, universe 15 simbol Binance yang sama, IS 2024 / OOS Jan–Okt 2025, fee 0,04% dilaporkan terpisah, risk 0,5%. Satu faktor diubah per kombinasi (kecuali 2 follow-up 2-faktor, ditandai).
**Target lolos** (sama seperti sebelumnya, pra-daftar): OOS avg R ≥ +0,10 **dan** PF ≥ 1,2 **dan** n ≥ 30 **dan** fee-adj 0,04% > 0 **dan** IS avg R > 0.

---

## 1. Tabel utama (15 kombinasi)

| Kombinasi | IS avg R (n) | IS t | OOS avg R | OOS PF | OOS n | OOS WR | OOS t | fee-adj OOS | sig/hari OOS | MDD OOS | Vonis |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B5d-base (OTE 0.618–0.79, buf 0,25%, floor 1,5R, sweep 0,5 ATR) | +0,030 (1122) | 0,41 | +0,501 | 1,654 | 906 | 23,4% | 4,65 | +0,426 | 2,98 | 38,6R | LOLOS |
| B5d-ote050 (OTE 0,50–0,618) | +0,107 (980) | 1,35 | +0,390 | 1,529 | 814 | 26,2% | 4,17 | +0,326 | 2,68 | 34,6R | LOLOS |
| B5d-ote079 (OTE 0,786–0,886) | +0,126 (1058) | 1,40 | **+0,628** | 1,802 | 860 | 21,6% | 4,84 | +0,531 | 2,83 | 43,5R | LOLOS |
| **B5d-buf0 (SL buffer 0%)** | **+0,343 (1279)** | 2,54 | **+1,061** | 2,307 | 1029 | 18,9% | 5,25 | +0,858 | 3,39 | 64,7R | **LOLOS** |
| B5d-buf050 (SL buffer 0,5%) | −0,089 (971) | −1,37 | +0,440 | 1,619 | 787 | 28,8% | 4,83 | +0,391 | 2,59 | 33,1R | GAGAL (IS) |
| B5d-floor2 (TP floor 2,0R) | +0,018 (1052) | 0,23 | +0,529 | 1,682 | 861 | 22,5% | 4,68 | +0,454 | 2,83 | 38,0R | LOLOS |
| B5d-tp3 (TP tetap 3R) | +0,196 (1286) | 3,85 | +0,280 | 1,412 | 1046 | 32,0% | 4,86 | +0,206 | 3,44 | 26,0R | LOLOS |
| B5d-sweep1 (sweep–pool 1,0 ATR) | +0,092 (1837) | 1,54 | +0,376 | 1,488 | 1519 | 23,0% | 4,72 | +0,301 | 5,00 | 41,4R | LOLOS |
| N5b-base (TP 3R, SL swing, void ≥0,5 ATR) | +0,044 (439) | 0,54 | +0,205 | 1,310 | 408 | 32,8% | 2,34 | +0,170 | 1,35 | 23,2R | LOLOS |
| N5b-tp2 (TP 2R) | +0,055 (443) | 0,82 | +0,169 | 1,284 | 408 | 40,0% | 2,36 | +0,134 | 1,35 | 13,0R | LOLOS |
| N5b-tp4 (TP 4R) | +0,063 (436) | 0,69 | +0,216 | 1,309 | 402 | 28,6% | 2,14 | +0,180 | 1,34 | 23,4R | LOLOS |
| N5b-slbuf (SL swing + 0,25%) | −0,001 (432) | −0,01 | +0,180 | 1,273 | 405 | 33,1% | 2,08 | +0,153 | 1,34 | 20,4R | GAGAL (IS) |
| N5b-w1 (void min 1,0 ATR) | +0,055 (138) | 0,38 | +0,030 | 1,044 | 154 | 29,2% | 0,23 | +0,003 | 0,51 | 23,4R | GAGAL |
| **B5d-ote079-buf0 (OTE dalam + buf 0%)** | **+0,830 (1190)** | **3,48** | **+2,009** | **3,380** | **950** | 15,6% | **5,51** | **+1,626** | 3,13 | 51,9R | **LOLOS** |
| B5d-buf0-floor2 (buf 0% + floor 2R) | +0,352 (1237) | 2,52 | +1,089 | 2,329 | 1001 | 18,1% | 5,25 | +0,884 | 3,29 | 63,7R | LOLOS |

12 dari 15 kombinasi lolos target formal. Yang gagal: B5d-buf050, N5b-slbuf (IS ≤ 0), N5b-w1 (avg R + PF).

---

## 2. Temuan

### 2.1 SL buffer: makin kecil makin bagus — monoton di KEDUA periode (temuan terkuat)
| Buffer | IS avg R | OOS avg R | OOS PF | OOS n | OOS WR |
|---|---|---|---|---|---|
| 0% | **+0,343** | **+1,061** | 2,307 | 1029 | 18,9% |
| 0,25% (baseline) | +0,030 | +0,501 | 1,654 | 906 | 23,4% |
| 0,5% | −0,089 | +0,440 | 1,619 | 787 | 28,8% |

Pola monoton sempurna di IS **dan** OOS — bukan noise satu periode. Mekanisme (terverifikasi berpasangan, §3): SL tepat di swept level = risiko per trade lebih kecil → TP_R yang sama (jarak ke pool 4H tidak berubah) menjadi lebih besar. Trade yang sama dengan baseline membayar **+1021R vs +460R** (885 trade yang sama, OOS). Harga yang dibayar: WR turun (18,9% vs 23,4%) dan MDD naik (64,7R vs 38,6R ≈ 32% ekuitas pada risk 0,5%) — losing streak lebih panjang, tapi tiap kemenangan membayar jauh lebih besar.

### 2.2 OTE lebih dalam (0,786–0,886) juga menang di kedua periode
OOS +0,628 vs +0,501 baseline; IS +0,126 vs +0,030. Mekanisme yang sama: entry lebih dekat ke swept level → risiko lebih kecil → TP_R lebih besar. Zona dangkal (0,50–0,618) justru merugikan OOS (+0,390) meski IS membaik — retracement yang terlalu dangkal berarti entry terlalu cepat/tinggi, risiko lebih besar. **Kedua pemenang 1-faktor bekerja lewat jalur yang sama (risiko lebih kecil), jadi kombinasinya super-aditif** — lihat §2.3.

### 2.3 Kombinasi 2-faktor: OTE dalam + buffer 0% = 4× baseline
**B5d-ote079-buf0: OOS +2,009R, PF 3,380, n=950, t=5,51, fee-adj +1,626; IS +0,830R, t=3,48.** Ini bukan sekadar penjumlahan: trade yang sama dengan baseline membayar +1411R vs +261R (470 trade), PLUS 480 trade baru yang rata-rata +1,037R (zona OTE yang berbeda menghasilkan entry yang tidak pernah diambil baseline). MDD 51,9R — lebih rendah dari buf0 sendirian (64,7R). WR 15,6% — paling rendah di grid; losing streak panjang adalah harga yang harus diterima.
Kombinasi kedua (buf0 + floor 2R, OOS +1,089) praktis tidak menambah apa-apa di atas buf0 (+1,061) — floor 2R tidak layak dibawa.

### 2.4 Yang TIDAK membantu
- **TP tetap 3R** (ganti pool): OOS +0,280 — jauh lebih buruk dari TP pool (+0,501), meski IS-nya bagus (+0,196, t=3,85). Pool 4H sebagai target tetap lebih baik; TP tetap memotong kemenangan besar (TP_R median yang masuk di baseline 5,7R).
- **Sweep–pool dilonggarkan ke 1,0 ATR**: trade melonjak (1519 vs 906) tapi kualitas turun (OOS +0,376). Filter level kunci 0,5 ATR memang menyaring — melonggarkannya hanya menambah noise.
- **TP floor 2,0R**: wash (+0,529 vs +0,501 OOS; IS malah turun). Tidak ada nilai tambah.
- **Narrow (N-5b): tidak ada perbaikan yang berarti.** TP 4R (+0,216 vs +0,205) dan TP 2R (+0,169) semuanya dalam noise; SL + buffer gagal IS; void ≥1,0 ATR meruntuhkan frekuensi (408 → 154 trade) tanpa memperbaiki kualitas (OOS +0,030). **Arm sempit sudah mentok di parameter yang diuji — jangan buang slot forward test untuk varian narrow baru.**

### 2.5 Catatan: baseline B-5d sendiri lemah di IS
IS baseline hanya +0,030R (t=0,41 — praktis nol). Kekuatan B-5d selama ini bertumpu pada OOS. Varian-varian baru justru memperbaiki IS secara dramatis (buf0 t=2,54; combo t=3,48) — ini bukti terbaik yang tersedia bahwa perbaikan ini struktural, bukan sekadar memaksimalkan angka OOS (lihat §5 untuk batas kejujurannya).

---

## 3. Robustness (OOS, kandidat utama)

| Kombinasi | ex-top-10 avg R | top-10 = % total | Simbol positif | IS t |
|---|---|---|---|---|
| B5d-base | +0,329 | 35% | 15/15 | 0,41 |
| B5d-ote079 | +0,413 | 35% | 15/15 | 1,40 |
| B5d-buf0 | +0,611 | 43% | 15/15 | 2,54 |
| **B5d-ote079-buf0** | **+1,154** | 43% | **14/15** | **3,48** |
| B5d-buf0-floor2 | +0,626 | 43% | 15/15 | 2,52 |
| N5b-base | +0,135 | 36% | 12/15 | 0,54 |
| N5b-tp4 | +0,119 | 46% | 11/15 | 0,69 |

- **Tidak didorong outlier:** ex-top-10 combo masih +1,154R (vs +0,329 baseline) — konsentrasi top-10 (43%) tidak lebih buruk dari baseline (35%) secara material.
- **Tersebar lintas simbol:** combo positif di 14/15 simbol OOS (hanya DOT negatif, −14R). Terbesar: ETH +273R, SOL +235R, NEAR +187R, XRP +178R, AVAX +171R, BTC +170R — bukan satu simbol.
- **Perbandingan berpasangan vs baseline (OOS):** buf0 — 885 trade sama (R +1021 vs +460), 144 trade baru (+0,489R), hanya 21 trade baseline hilang. Combo — 470 trade sama (R +1411 vs +261), 480 trade baru (+1,037R), 436 trade baseline hilang (zona OTE berbeda → entry berbeda). Keuntungan datang dari trade yang SAMA yang membayar lebih (risiko lebih kecil), bukan dari trade yang berbeda saja.

---

## 4. Verifikasi

- **Baseline faithful:** B5d-base dan N5b-base di engine parameter **identik trade-level** dengan `sensitivity_fillwindow.json` @4h (B-5d: 2028 trade; N-5b: 847 trade; semua field symbol/entry_ts/outcome_R/reason cocok). Engine salinan terbukti tidak mengubah perilaku pada parameter default.
- **Headline terverifikasi independen:** `verify_param_grid.py` menghitung ulang n, avg R, PF, WR, fee-adj, t-stat, dan MDD dari daftar trade mentah untuk **15 kombinasi × IS/OOS — SEMUA COCOK** dengan ringkasan `param_grid.py` (toleransi <0,005).
- **Tidak ada yang disentuh di luar `fvg-backtest/`:** ledger live, scanner, cron, dan Space tidak dibaca untuk ditulis — hanya angka live dari rekap (B-5d live −0,376R) dipakai sebagai pembanding di §1.

---

## 5. Rekomendasi — maksimal 3 kombinasi untuk forward test berikutnya

| # | Kombinasi | Aturan (selain baseline) | Bukti backtest |
|---|---|---|---|
| 1 | **B5d-ote079-buf0** | OTE 0,786–0,886; SL tepat di swept level (buffer 0%); TP pool 4H floor 1,5R; fill 4 jam | OOS +2,009R PF 3,38 n=950 t=5,51; IS +0,830R t=3,48; ex-top10 +1,154R; 14/15 simbol + |
| 2 | **B5d-buf0** | OTE 0,618–0,79 (baseline); SL tepat di swept level (buffer 0%); sisanya baseline | OOS +1,061R PF 2,31 n=1029 t=5,25; IS +0,343R t=2,54 — varian 1-perubahan, lebih sederhana, cadangan bila #1 dinilai terlalu hasil-tuning |
| 3 | — | **Tidak ada varian narrow baru.** N-5b tetap versi baseline (TP 3R) bila lengan narrow mau diteruskan; TP 4R hanya wash (+0,011R) | N-5b: tidak ada parameter yang menang bermakna |

**Usulan desain forward test berikutnya:** jalankan #1 dan #2 berdampingan (plus N-5b baseline sebagai kontrol lengan narrow bila slot tersedia), fill window 4 jam, durasi minimal 2 minggu (frekuensi ~3,1–3,4 trade/hari → n ≥ 10 dalam ~4 hari, tapi vonis butuh n lebih besar + minimal satu regime berbeda). Kriteria vonis sama seperti sebelumnya (n ≥ 10, avg R + CI).

---

## 6. Kejujuran soal overfitting — BACA SEBELUM MEMAKAI

1. **OOS sudah dipakai dua kali.** OOS Jan–Okt 2025 yang dulu memilih B-5d/N-5b kini dipakai lagi untuk memilih buf0/ote079. Angka pemenang (+2,009R) adalah angka **optimistis** — ekspektasi jujurnya lebih rendah. Yang meredam kekhawatiran ini (tapi tidak menghilangkannya): (a) pola buffer monoton di KEDUA periode, (b) IS varian baru jauh lebih kuat (t=3,48) padahal IS baseline lemah (t=0,41), (c) mekanismenya struktural dan terverifikasi berpasangan (trade yang sama membayar lebih karena risiko lebih kecil), bukan pola acak. Tetap saja: **varian hasil tuning WAJIB forward test sendiri sebelum dipakai — jangan klaim edge terbukti dari backtest saja.**
2. **Regime live ≠ OOS.** Forward test live B-5d saat ini −0,376R avg padahal backtest OOS-nya +0,501R — jurang regime Nov 2026 vs 2025 nyata dan besar. Varian baru yang 4× lebih baik di backtest bisa tetap gagal live. Forward test berikutnya adalah satu-satunya vonis yang berarti.
3. **MDD dan WR adalah harga nyata.** Combo: WR 15,6%, MDD OOS 51,9R (≈26% ekuitas pada risk 0,5%); buf0: MDD 64,7R (≈32%). Di live, losing streak panjang + drawdown dalam akan terasa jauh lebih berat daripada di spreadsheet. Bila forward test dijalankan, pantau MDD berjalan, bukan hanya avg R.
4. **SL buffer 0% sensitif terhadap eksekusi.** SL tepat di swept level berarti setiap wick yang menyentuh level = stop. Backtest memodelkan fill limit pada harga limit dan SL pada sentuhan candle — sedikit optimistis saat gap/slippage. Di live, slippage di sekitar level bisa menggerus sebagian keunggulan; forward test akan mengukur ini (paper, tanpa slippage — tetap ada celah vs real).
5. **Tidak ada klaim di luar yang diuji.** Grid ini tidak menguji: filter 1H pada varian baru (backtest lama: 1H umumnya tidak membantu), PATTERN_WINDOW selain 8 candle, timeout selain 48 jam, atau universe selain 15 simbol. Bila salah satunya mau diuji, itu grid berikutnya — bukan asumsi.
