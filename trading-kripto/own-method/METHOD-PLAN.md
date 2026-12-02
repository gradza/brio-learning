# Own-Method v1 — "Brio Top-Down Confluence"

Per 25 Nov 2026 07:00 WIB. Disusun atas perintah Melatix (cron own-method-compose).
Gate kurikulum: LULUS — getDashboard 25 Nov 07:00 WIB: completedTotal 64/64,
masteredTotal 64, level Expert 100%, XP 11.200, streak 5.

## 0. Prinsip desain (dari mana tiap aturan berasal)

v1 MURNI dari kurikulum Trading Kripto 64 topik + skill trading terinstall
(61 skill claude-trading-skills + freqtrade) + riset snaptrader 25 Nov 05:00 WIB.
Metode mkbijaksana (15M EMA21) TIDAK dipakai sebagai template desain — hanya
referensi metodologi (cara backtest, metrik, format laporan), sesuai keputusan
Melatix 24 Nov 15:36 WIB. Ide exit R/S + Fibonacci TIDAK ada di v1 — khusus v2
(keputusan Melatix 24 Nov 15:24 WIB).

Bukti-bukti kurikulum yang membentuk v1 (semua terverifikasi dari data nyata
di RINGKASAN-HARI-4 dan RINGKASAN-HARI-5):

| Bukti kurikulum | Implikasi desain |
|---|---|
| L62 sistem utuh: bias HTF → pullback → konfirmasi → eksekusi; pasangan TF koheren D1/H1/M15 | Arsitektur MTF: bias D1 → zona H4 → timing 15M |
| L46: filter bias HTF memangkas 6/11 + 6/7 + 2/5 setup LTF yang buruk; long melawan bias D1 bearish selalu gagal | Aturan keras: JANGAN trade LTF melawan bias HTF |
| L42: zona konfluensi skor-3 memantul 2,71× ATR dan 2,22× ATR, tidak tembus; zona skor-2 "tidak layak ditunggu" | Entry hanya di zona skor konfluensi ≥ 3 |
| L43: 5 dari 6 order block TEMBUS saat retest; satu-satunya OB yang bertahan berimpit dengan konfluensi skor-3 | OB/FVG saja TIDAK cukup — harus + konfluensi |
| L41: 30 pola engulfing, hanya 1 menang (3,3%); L49/L50: pola candle & golden zone tanpa konteks gagal | Pola candle hanya sebagai trigger konfirmasi, BUKAN sinyal utama |
| L51: FVG terisi penuh 66,7% gabungan (sebaran 40–80% per aset) | FVG = 1 poin konfluensi, bukan jaminan |
| L44/L58: ATR(14) untuk jarak stop; Fib extension 161,8% sebagai target price discovery | SL = level logis + buffer ATR; TP2 = extension 161,8% |
| L62: TP bertingkat, partial exit, trailing setelah 2R, break-even | TP1 2R (50%), TP2 extension (50%), SL sisa → breakeven setelah TP1 |
| L53: total heat ≤5–6%, daily loss limit 3%, korelasi BTC–ETH 0,922 | Risiko 0,5%/trade, maks 4 posisi paralel, maks 1/simbol |
| L61: kill-switch −2R harian; L62: aturan 30 trade sebelum menilai sistem | Kill-switch −2R/hari; TIDAK ada putusan sebelum 30 closed trade |
| L47/L55: EMA 9/21 & 20/50 GAGAL walk-forward di BTC/SOL/ETH (9 jendela OOS, hanya 3 positif) | v1 TIDAK memakai crossover EMA sebagai sinyal |
| L55/L47: ranking in-sample ≠ out-of-sample; satu periode tidak memprediksi periode lain | Backtest WAJIB walk-forward: IS 2024 vs OOS 2025 |
| Snaptrader riset: skor konfluensi /5 + gate deterministik R:R ≥ 1,5 (LLM tidak menghitung) | Gate: skor ≥ 3 DAN R:R rencana ≥ 2 |
| mkbijaksana series: disiplin + ekspektasi > strategi; checklist sebelum entry | Checklist go/no-go tertulis; disiplin eksekusi di atas sinyal |

## 1. Nama & ringkasan

**Brio Top-Down Confluence** — sistem trend-following MTF: ikut bias harian,
beli pullback ke zona konfluensi H4, konfirmasi di 15M, keluar bertingkat.

## 2. Aturan (terkuantifikasi)

### 2.1 Bias HTF — D1 (dievaluasi tiap close D1)

- **Bullish** bila SEMUA: (a) close D1 > EMA 200 (D1); (b) struktur D1 bullish:
  swing high terakhir > swing high sebelumnya DAN swing low terakhir >
  swing low sebelumnya (swing = fractal 5 candle: high > 2 high kiri & kanan).
- **Bearish**: cerminan (close < EMA 200; LH/LL).
- Selain itu: **NO BIAS → tidak ada trade** ke arah mana pun.

### 2.2 Zona MTF — H4 (pullback ke zona konfluensi)

- **Impulse leg** (long): swing low H4 terakhir → swing high H4 terakhir
  (swing = fractal 5 pada H4; leg harus ≥ 3× ATR(14) H4, supaya bukan noise).
- **Golden zone** = retracement 0,618–0,786 dari leg (harga di dalam zona ini).
- **Skor konfluensi** (1 poin tiap item, butuh **≥ 4 sejak revisi v1.1
  25 Nov 2026** — v1.0 memakai ≥3 dan gagal OOS; lihat §7):
  1. Harga pullback masuk golden zone 0,618–0,786.
  2. **S/R flip**: zona berimpit (±0,5× ATR(14) H4) dengan swing high/low H4
     sebelumnya (resistance lama jadi support / sebaliknya).
  3. **FVG atau OB** di dalam zona: FVG H4 yang belum terisi penuh
     bertumpang tindih dengan zona, atau OB = candle terakhir sebelum leg impulsif.
  4. **EMA 50 H4** berada di dalam zona atau ≤ 0,5× ATR(14) H4 dari zona.
  5. **Angka bulat**: zona mengandung kelipatan 10^(floor(log10(harga))−1)
     (BTC kelipatan $1.000, ETH $100, SOL $10 — dihitung dari harga, bukan asumsi).
- Zona **valid** sampai: harga close H4 di bawah zona low − 0,5× ATR(14) H4
  (long), atau 96 jam berlalu sejak leg terbentuk. Satu zona = maks 1 trade.

### 2.3 Timing LTF — 15M (konfirmasi, searah bias)

Setelah harga 15M menyentuh zona (low 15M ≤ zona high untuk long), tunggu:
- **CHoCH 15M**: close 15M menembus swing high 15M terakhir (fractal 5)
  setelah lower low — perubahan karakter searah bias; DAN
- **Candle reversal**: bullish engulfing (body menelan body candle merah
  sebelumnya) ATAU hammer (lower wick ≥ 2× body, close di setengah atas range); DAN
- **Volume** candle konfirmasi ≥ 1,5× volume candle 15M sebelumnya.
- **Entry**: close candle konfirmasi (limit order di harga itu; tidak ter-fill
  = tidak ada trade — dimodelkan sebagai fill di close, dicatat sebagai
  keterbatasan optimistis, sama seperti backtest MK).

### 2.4 Stop loss

- Long: **SL = zona_low − 0,25× ATR(14) 1H**. Short: cerminan.
- SL di level logis (di bawah zona, bukan di bawah candle entry semata) +
  buffer ATR terhadap stop hunt (L43: liquidity sweep).
- SL **tidak pernah digeser** menjauhi posisi.

### 2.5 Take profit (bertingkat)

- **TP1 = entry + 1,5R** (sejak revisi v1.1 25 Nov 2026 — v1.0 memakai 2R
  dan gagal OOS; lihat §7): tutup **50%** posisi.
- **TP2 = extension Fibonacci 161,8%** dari leg H4, diukur dari swing low
  pullback: TP2 = pullback_low + 1,618 × (leg_high − leg_low). Bila TP2 ≤ TP1,
  TP2 = TP1 (tidak ada split; seluruh posisi keluar di TP1).
- Setelah TP1 kena: SL sisa 50% dipindah ke **breakeven** (entry).
- **Timeout**: bila TP2 belum kena dalam 7 hari (672 candle 15M), tutup sisa
  di harga pasar. Bila SL kena duluan, seluruh posisi −1R.

### 2.6 Sizing & risk management

- Risiko **0,5% modal per trade** (kurikulum maks 1%; 0,5% dipilih supaya
  6 loss beruntun = −3% = daily loss limit, dan heat 4 posisi = 2% ≤ 5–6%).
- **Maks 4 posisi paralel**, maks 1 posisi per simbol.
- **Kill-switch**: setelah realized −2R dalam satu hari kalender (WIB), tidak
  ada entry baru sampai hari berikutnya.
- **Daily loss limit 3%** (6R pada risiko 0,5%) — kill-switch −2R mengikat duluan.
- Korelasi tinggi antar alt (BTC–ETH 0,922, L53) dicatat: 4 posisi altcoin
  searah dihitung sebagai heat terkonsentrasi — scanner live memberi peringatan
  bila ≥3 posisi searah di aset berkorelasi >0,8.

### 2.7 Screening / universe

- **Backtest**: 15 simbol liquid (BTC, ETH, SOL, XRP, DOGE, ADA, LINK, AVAX,
  LTC, DOT, NEAR, ATOM, UNI, ARB, OP — USDT perp, sama dengan universe backtest
  MK agar metodologi bisa dibandingkan apel-ke-apel; universe BUKAN desain MK,
  hanya himpunan simbol liquid).
- **Scanner live**: top-200 USDT perpetual OKX berdasarkan volume 24j (filter
  likuiditas generik, bukan momentum top-gainer/loser MK). Sistem yang
  memfilter adalah checklist konfluensi, bukan screening momentum.
- **Perubahan 25 Nov 23:56 WIB (perintah Melatix)**: universe top-30 → top-100 — diduga 0 sinyal sejak 07:46 WIB karena universe terlalu sempit. Forward test 25 Nov 07:46–23:56 berjalan di top-30; mulai run 26 Nov 00:01 WIB di top-100. Evaluasi 2 Des 22:00 WIB harus mencatat perubahan universe ini; angka backtest (15 simbol) tidak berubah.
- **Perubahan 26 Nov 01:11 WIB (perintah Melatix)**: universe top-100 → top-200, samakan dengan pool screening #1–#4 (top-200). Forward test 26 Nov 00:01–01:01 berjalan di top-100; mulai run 01:16 WIB di top-200. Rank 200 (GRASS) masih $8,92M volume 24j, di atas floor $5M — ekor universe tetap likuid. Cek 24j no-signal 26 Nov 07:46 kini mencakup jendela campuran top-30/top-100/top-200; evaluasi 2 Des harus mencatat kedua perubahan ini.

### 2.8 Checklist go/no-go (sebelum entry, di scanner)

1. Bias D1 searah? 2. Skor zona ≥ 3? 3. CHoCH + reversal + volume 15M?
4. R:R rencana ≥ 2 (jarak TP1 vs SL)? 5. Posisi paralel < 4? 6. Kill-switch
tidak aktif hari ini? 7. Bukan jendela crash 20–21 Nov 2026 (untuk evaluasi
live)? Semua YA → GO. Satu TIDAK → NO-GO, catat alasannya.

## 3. Backtest (spesifikasi)

- Data: klines Binance USDT-perp ASLI dari `data.binance.vision`
  (arsip bulanan; API Binance geo-blocked dari VM, arsipnya tidak).
  Interval: 1D + 4H + 1H + 15M. Simbol: 15 di atas.
- Jendela: **Jan 2024 – Okt 2025** (22 bulan; mencakup bull, range, koreksi).
  Crash 20–21 Nov 2026 di luar jendela (aturan Melatix terpenuhi).
- **Walk-forward**: in-sample Jan–Des 2024, out-of-sample Jan–Okt 2025 —
  putusan memakai OOS; IS hanya untuk kalibrasi awal.
- Model trade: entry di close candle konfirmasi; exit sentuhan pertama
  TP1/SL lalu aturan §2.5; SL menang bila TP & SL dalam satu candle
  (konservatif); timeout 7 hari untuk sisa posisi; 1 posisi per simbol.
- Fee dihitung terpisah: 0,02% dan 0,04% round-trip (dalam R, memakai
  risk% tiap trade). Tanpa slippage (dicatat sebagai keterbatasan).
- Metrik: trade count, win rate, avg R, profit factor, max drawdown (R dan
  % modal pada risiko 0,5%/trade), hold rata-rata, distribusi per simbol,
  per-alasan-exit (TP1+TP2 / TP1 lalu SL-BE / SL / timeout), fee-adjusted
  avg R, dan pemisahan IS vs OOS.
- **Aturan 30 trade**: bila closed trade < 30, putusan = "BELUM BISA DINILAI".

## 4. Forward test (rencana, setelah backtest)

- Scanner tiap 15 menit (menit :01/:16/:31/:46 WIB, setelah close candle 15M),
  universe OKX top-200 volume 24j; sinyal → posisi paper di Space
  "Uji Metode Trading" + ledger `paper_ledger.json` + laporan harian.
- Durasi 1 minggu; evaluasi setelah 30 closed trade atau akhir minggu,
  mana dulu. Revisi metode selama forward test BOLEH — dicatat di file ini
  + Space (updatemethod) dengan alasan + tanggal.

## 5. Yang TIDAK ada di v1 (sengaja)

- Exit R/S + Fibonacci sebagai modul exit utama → itu v2.
- Crossover EMA sebagai sinyal → gagal WFA (L47/L55).
- Pola candle sebagai sinyal utama → tidak ada edge tanpa konteks (L41).
- OB/FVG berdiri sendiri → gagal saat retest (L43/L51).
- Screening momentum top-gainer/loser → itu desain MK, bukan kurikulum.
- Klaim profit apa pun sebelum backtest + forward test membuktikannya.

## 7. Revisi v1.1 (25 Nov 2026) — v1.0 GAGAL OOS, direvisi sebelum forward test

**v1.0** (skor ≥3, TP1 2R, SL zona −0,25×ATR 1H): backtest walk-forward
Jan 2024–Okt 2025 — IS +0,129R (PF 1,206, n=59, t-stat 0,61 = noise),
OOS **−0,169R (PF 0,755, n=47)**. Putusan: TIDAK LAYAK. File v1.0:
`backtest_results_v1.0.json` + `BACKTEST-REPORT.md` §1–8.

**Grid revisi** (`grid_runner.py`, 8 kombinasi, kriteria lolos dideklarasikan
sebelum melihat hasil: OOS avg R > 0 DAN PF > 1 DAN n ≥ 30):

| Kombinasi | IS avg R / PF / n | OOS avg R / PF / n | OOS fee-adj (0,02% / 0,04%) |
|---|---|---|---|
| v1.0: SL 0,25, skor ≥3, TP1 2R | +0,129 / 1,206 / 59 | −0,169 / 0,755 / 47 | −0,184 / −0,199 |
| SL 0,25, skor ≥3, TP1 1,5R | +0,178 / 1,305 / 60 | −0,069 / 0,891 / 50 | −0,083 / −0,097 |
| SL 0,25, skor ≥4, TP1 2R | +0,225 / 1,388 / 38 | −0,110 / 0,840 / 30 | −0,128 / −0,146 |
| **v1.1: SL 0,25, skor ≥4, TP1 1,5R** | **+0,330 / 1,628 / 38** | **+0,104 / 1,185 / 31** | **+0,087 / +0,069** |
| SL 0,5, skor ≥3, TP1 2R | +0,003 / 1,004 / 60 | +0,018 / 1,026 / 46 | +0,008 / −0,001 |
| SL 0,5, skor ≥3, TP1 1,5R | +0,043 / 1,068 / 60 | −0,145 / 0,781 / 49 | −0,155 / −0,164 |
| SL 0,5, skor ≥4, TP1 2R | +0,085 / 1,135 / 38 | −0,167 / 0,764 / 29 | −0,176 / −0,186 |
| SL 0,5, skor ≥4, TP1 1,5R | +0,193 / 1,333 / 38 | −0,007 / 0,988 / 30 | −0,017 / −0,026 |

**v1.1 yang didaftarkan** (pemenang grid): skor ≥4, TP1 1,5R, SL tetap
zona −0,25×ATR 1H. IS +0,330R (PF 1,628, n=38), OOS +0,104R (PF 1,185,
n=31, WR 41,9%, MDD hanya 3,64R), fee-adj tetap positif (+0,087/+0,069R).
Arah konsisten IS→OOS (keduanya positif) — berbeda dari v1.0.

**KOREKSI 25 Nov 2026 (ditemukan saat backtest v2 — BUG PEMBUKUAN).**
`backtest.py` membukukan separuh pertama TP1 sebagai +1,0R (nilai v1.0,
TP1 2R) padahal TP1 v1.1 = 1,5R × 50% = **+0,75R** — semua 30 trade
TP1-hit kelebihan catat +0,25R. Bug diperbaiki (`TP1_HALF = 0.5 × TP1_R`,
5 tempat) dan grid dijalankan ulang: baseline v1.0 terreproduksi persis
(tidak terpengaruh), dan **v1.1 yang benar: IS +0,219R (PF 1,415, n=38),
OOS −0,001R (PF 0,999, n=31, WR 41,9%, MDD 4,50R), fee-adj OOS
−0,018/−0,036R**. Angka lama (+0,330/+0,104) adalah overstatement dan
TIDAK berlaku lagi. Di bawah pembukuan benar, TIDAK ADA kombinasi grid
yang lolos kriteria OOS > 0 secara bermakna (satu-satunya "lolos",
SL 0,5/skor ≥3/TP1 2R, OOS +0,018R dengan IS +0,003R — breakeven di
mana-mana, MDD 13,06R; beralih ke sana hanya mengejar noise, tidak dilakukan).

**Status v1.1 (terkoreksi): breakeven, BELUM TERBUKTI.** Forward test
1 minggu yang sudah berjalan adalah satu-satunya validasi; bila gagal
(avg R ≤ 0 atau win rate jauh di bawah ~42%), hentikan dan revisi lagi
atau buang metodenya. File v1.1: `backtest_results_v1.1.json` (sudah
diganti versi terkoreksi), `grid/grid_results.json` (grid ulang).
`own_rules.py` sudah diperbarui ke parameter v1.1 (SCORE_MIN=4, TP1_R=1.5);
scanner memakai konstanta itu dan TIDAK terpengaruh bug (level TP1
dihitung dari TP1_R dengan benar; bug hanya di akuntansi R backtest).

## 8. Revisi

| Tanggal | Revisi | Alasan |
|---|---|---|
| 25 Nov 2026 | v1 awal | — |
| 25 Nov 2026 | **v1.1: skor ≥4, TP1 1,5R** | v1.0 gagal OOS (−0,169R); grid 8 kombinasi, pemenang lolos kriteria OOS > 0, PF > 1, n ≥ 30 |
| 25 Nov 2026 | **Koreksi bug pembukuan TP1** | `backtest.py` membukukan separuh pertama TP1 +1,0R (v1.0) padahal v1.1 = +0,75R; v1.1 terkoreksi IS +0,219R / OOS −0,001R (breakeven, belum terbukti); grid diulang, baseline v1.0 tidak berubah |
