# Analisis Pembalikan (Reversal) — Trade SL Metode 15M EMA21 & MTF-1H-EMA50

**Tanggal:** 24 Nov 2026 · **Pertanyaan Melatix (10:11 WIB):** untuk metode EMA21 (#1) dan
MTF-1H-EMA50 (#2), khususnya trade yang kena SL — apakah harga sempat naik dulu sebelum kena SL?
Pembalikan terjadi pada kondisi bagaimana?

## Ringkasan eksekutif

1. **3 dari 4 trade SL nyata sempat naik dulu** (JUP, GRT jelas; DGAI nyaris tidak, +0,16R);
   1 tidak pernah naik sama sekali (CFX — malah rally +5,3R *setelah* stop).
2. **Pola pembalikan terbagi 3 kondisi** (dari 4.433 trade SL backtest #1 + 2.748 trade #2):
   - **A — "Mati di tempat" (46%):** puncak < 0,5R, harga langsung berbalik / tidak pernah naik.
   - **B1 — "Naik dulu, lalu ikut BTC" (8%):** sempat ≥ 0,5R, lalu BTC bergerak berlawanan ≥ 0,5%.
   - **B2 — "Naik dulu, lalu idiosinkratik" (46%):** sempat ≥ 0,5R, BTC datar — koinnya sendiri yang berbalik.
3. **Perilaku hampir sama di semua tier koin** (BTC, ETH, LINK, JUP, PYTH, GRT) dan di kedua
   metode — filter MTF **tidak** mengubah perilaku puncak-sebelum-SL.
4. **Temuan paling penting: SL-nya terlalu ketat secara sistematis.** SL = max(low candle, EMA21),
   dan karena entry mensyaratkan close di atas EMA21, SL sering kali = EMA21 yang hanya
   0,05–0,7% di bawah entry (median 0,5%). Akibatnya trade SL median hanya hidup 2–3 candle
   (30–45 menit), puncaknya median +0,56R berupa **wick** (79–84% puncak adalah rejection wick),
   dan median *close* tertinggi tidak pernah melewati entry (−0,07R). Trade jadi taruhan noise
   15M, bukan taruhan momentum.
5. **TP diperkecil?** Perkiraan kasar: ~30% trade SL sempat menyentuh +1R, ~16% menyentuh +1,5R.
   TP 1R kira-kira *wash* (exp. ~+0,15R vs +0,16R sekarang), TP 1,5R mungkin sedikit lebih
   baik (~+0,21R) — **tapi ini perkiraan kasar yang WAJIB dibuktikan backtest varian TP dulu**,
   bukan kesimpulan. Trailing stop prospeknya lemah di 15M (gerakan tidak bertahan; hanya ~12%
   trade SL yang close-nya pernah ≥ +1R).

---

## Bagian A — 4 trade SL nyata (forward test, candle OKX 15M)

Jendela = candle **fill → candle exit** (ground truth `fill_ts`/`close_ts` dari
`paper_ledger.json`; SL/TP dicek mulai candle *setelah* candle fill).

| Trade | Metode | Risiko | Puncak high | Puncak close | Waktu ke puncak | Kondisi pembalikan |
|---|---|---|---|---|---|---|
| **JUP LONG** #1 | EMA21 | **0,054%** (SL=EMA21) | **+14,19R** (+0,77%) | +3,74R | 1 candle (candle fill) | Wick rejection 70% di puncak, lalu 1 candle merah besar (body −0,9) menembus SL. BTC −0,05%, di bawah EMA21. |
| **CFX LONG** #1 | EMA21 | **0,081%** (SL=EMA21) | **−0,38R** (tidak pernah di atas entry sebelum stop) | −2,27R | — | Candle fill tidak pernah di atas entry; candle exit **buka di bawah SL** (gap-down menembus SL di open), lalu rally +5,31R *setelah* stop. BTC +0,01% (datar). |
| **DGAI LONG** #2 | MTF-1H | **1,67%** (SL=low candle) | **+0,16R** (+0,27%) | +0,04R | 3 candle | Layu perlahan 45 menit, lalu 1 candle merah bervolume (1,44× volume sinyal) menembus SL yang lebar. **BTC malah naik +0,49%** → idiosinkratik. |
| **GRT LONG** #2 | MTF-1H | **0,127%** (SL=EMA21) | **+1,88R** (+0,24%) | +1,41R | 1 candle (candle fill) | **Wick-stop:** candle exit menusuk SL lewat low-nya tapi **close di atas SL** (0,01674 > SL 0,0167287). Volume puncak hanya 0,10× volume sinyal (tipis). BTC +0,13%. |

Detail per trade (waktu WIB, 24 Nov 2026):

- **JUP LONG (entry 0,2468, SL 0,246666).** Sinyal 00:45, fill 01:00, exit 01:15.
  Candle fill (01:00) buka 0,2467 → spike 0,2487 (+0,77% = +14,19R) → close 0,2473
  (+3,74R) dengan upper wick 70%. Candle berikut (01:15) buka 0,2472, langsung dump ke
  0,2443, close 0,2444 (body −0,9) — SL tertembus. Catatan: SL = EMA21 (0,246647),
  bukan low candle sinyal (0,2432, 1,46% di bawah entry). Kalau SL = low candle, trade
  ini tidak akan kena SL di candle itu.
- **CFX LONG (entry 0,03264, SL 0,0326136).** Sinyal 06:45, fill 07:00, exit 07:15.
  Candle fill (07:00): high 0,03263 — *di bawah entry* — tidak pernah naik. Candle exit
  (07:15) buka 0,03258 (sudah di bawah SL), lalu rally ke 0,03278 (+5,31R) dan close
  +3,79R. Stop kena di open, lalu harga bergerak ke arah yang benar tanpa trader.
  SL = EMA21 (0,032613); low candle sinyal 0,03244 (0,61% di bawah entry).
- **DGAI LONG (entry 1,0996, SL 1,0812).** Sinyal 07:00, fill 07:15, exit 08:00.
  Satu-satunya SL lebar (1,67%, SL = low candle karena EMA21 1,0798 lebih rendah lagi).
  Harga drift sideways-down 3 candle, puncak cuma +0,27% (+0,16R, close +0,04R), lalu
  candle 08:00 (volume 1,44×) menusuk SL ke 1,079 dan close 1,0949 (di atas SL).
  BTC naik +0,49% selama trade — pembalikan murni idiosinkratik, bukan ikut pasar.
- **GRT LONG (entry 0,01675, SL 0,0167287).** Sinyal 07:00, fill 07:15, exit 07:30.
  Candle fill hijau solid (body 0,71) ke +1,88R high / +1,41R close — tapi volume
  0,10× volume sinyal. Candle exit menusuk SL lewat low (0,01668) lalu close 0,01674,
  **di atas SL**. Stop murni noise intra-candle pada risiko 0,127%.

**Pola Bagian A:** 2 dari 4 (JUP, GRT) naik dulu lalu berbalik dalam 1 candle; 1 (DGAI)
hampir tidak naik lalu layu; 1 (CFX) tidak pernah naik dan kena gap-down open. Dalam
**persen** puncaknya kecil semua (0,24–0,77%); dalam **R** terlihat besar (sampai +14R)
hanya karena risikonya mikroskopis (0,05–0,13%). BTC di bawah EMA21-15M di keempat
jendela, tapi return BTC-nya kecil (−0,05% s.d. +0,49%) — bukan crash pasar, melainkan
noise koin + SL tipis.

---

## Bagian B — Backtest Jan–Okt 2025, 6 koin representatif

**Koin (rank CoinGecko top-200, 23 Nov 2026):** BTC (1), ETH (2), LINK (16, top-50 di
luar BTC/ETH/SOL), JUP (79, rank 51–100), PYTH (107, rank 101–150), GRT (153,
rank 151–200). SOL tidak dipakai — dianggap mengekor BTC.

**Metode:** engine sama persis dengan `backtest.py` / `screened_backtest.py` /
`mtf_backtest.py` (vol=mult 1,5×, avoid=on, SL/TP1 2R, SL menang seri, timeout 48 jam,
1 posisi per simbol). Dua sumber:
- **Screened (tersimpan):** trade dari `backtest_screened_avoid_on.json` (#1) dan
  `backtest_mtf-1h-ema50.json` (#2) — hanya BTC/ETH/LINK yang tercakup.
- **Unscreened replay:** keenam koin, kedua varian, script `sl_reversal_analysis.py`.
  Screening tidak bisa direplikasi untuk tier 51–200 (butuh universe harian penuh) —
  tapi cross-check screened vs unscreened pada BTC/ETH/LINK menunjukkan gambaran yang
  sama, jadi kesimpulan kokoh terhadap screening.

### B.1 Distribusi puncak-sebelum-SL (unscreened replay)

| Koin | #1 n SL | #1 median peak | #1 peak ≥1R | #1 median peak close | #2 n SL | #2 median peak | #2 peak ≥1R |
|---|---|---|---|---|---|---|---|
| BTC | 822 | 0,47R (+0,089%) | 27,6% | −0,11R | 512 | 0,42R | 24,4% |
| ETH | 624 | 0,60R (+0,194%) | 29,8% | −0,15R | 383 | 0,61R | 29,2% |
| LINK | 675 | 0,58R (+0,270%) | 30,4% | −0,05R | 434 | 0,54R | 25,8% |
| JUP | 767 | 0,56R (+0,352%) | 33,4% | −0,03R | 448 | 0,53R | 31,2% |
| PYTH | 733 | 0,57R (+0,317%) | 28,4% | −0,08R | 447 | 0,54R | 28,2% |
| GRT | 812 | 0,61R (+0,249%) | 33,1% | −0,04R | 524 | 0,64R | 33,6% |
| **Pooled** | **4.433** | **0,56R** | **30,5%** | **−0,07R** | **2.748** | **0,54R** | **28,8%** |

Screened (BTC/ETH/LINK, tersimpan) — gambaran sama: median peak #1 0,55–0,66R,
#2 0,44–0,57R; peak ≥1R 26–34%.

### B.2 Pengelompokan kondisi pembalikan (pooled, unscreened)

| Kondisi | #1 (4.433 SL) | #2 (2.748 SL) | Keterangan |
|---|---|---|---|
| **A — Tak sempat naik** (puncak < 0,5R) | **46,4%** | **47,5%** | Harga langsung berbalik / tidak pernah naik. Contoh nyata: CFX, DGAI. |
| **B1 — Naik dulu, lalu ikut BTC** (puncak ≥ 0,5R + BTC berlawanan ≥ 0,5%) | **7,6%** | **8,5%** | Pembalikan dipicu pasar. Minoritas kecil. |
| **B2 — Naik dulu, lalu idiosinkratik** (puncak ≥ 0,5R + BTC datar) | **45,9%** | **44,0%** | Koinnya sendiri yang berbalik. Contoh nyata: JUP, GRT. |

Per koin, grup A berkisar 44–52% dan B1 hanya 6–9% — **tidak ada tier yang menonjol**.

### B.3 Sifat mekanis pembalikan (pooled, unscreened)

- **Puncak datang di candle pertama setelah entry** (median candles-to-peak = 1,0 di semua
  koin & kedua varian). Momentum entry habis dalam 1 candle.
- **Puncak hampir selalu berupa wick, bukan close:** 79–84% candle puncak punya
  rejection wick ≥ 40% (sisi trade). Median peak close **negatif** (−0,07R) — trade SL
  median tidak pernah *close* di atas entry.
- **Trade SL hidup singkat:** median 2–3 candle (30–45 menit) sampai SL.
- **~50% trade SL sempat close kembali melewati EMA21** sebelum SL kena (48–54%) —
  sinyal entry-nya sendiri yang batal sebelum SL dieksekusi.
- **Risiko median melebar ke bawah tier:** BTC 0,22% → ETH 0,39% → LINK 0,57% →
  GRT 0,54% → JUP 0,70% → PYTH 0,69%. (Alasan: range candle altcoin lebih besar.)
  Tapi perilaku puncak (median R, grup) hampir identik antar tier.
- **Ekor kanan gemuk:** mean peak R (1,0–3,1R) jauh di atas median (0,4–0,6R) karena
  outlier wick raksasa; ada trade dengan peak +600R lebih — itu artefak risiko ~0,001%
  (entry candle close nyaris tepat di EMA21), bukan gerakan harga besar. **Baca peak
  dalam R selalu bersama peak dalam %** (median peak hanya +0,09% BTC s.d. +0,37% JUP).

### B.4 Metode #1 vs #2 — filter MTF tidak mengubah perilaku puncak

Median peak #1 0,56R vs #2 0,54R (pooled); grup A/B1/B2 hampir identik
(46/8/46 vs 48/9/44); median peak close sama (−0,07R). Filter MTF hanya membuang
~37% trade (4.433 → 2.748 SL), bukan memperbaiki kualitas pembalikan — konsisten
dengan temuan backtest MTF (avg R naik tipis +0,162 → +0,177R karena DD turun, bukan
karena entry lebih bagus).

### B.5 Apakah TP lebih kecil akan menyelamatkan trade SL? (dari distribusi puncak)

| Ambang TP | % trade SL yang sempat menyentuh (high), #1 | % yang close-nya pernah ≥ ambang, #1 |
|---|---|---|
| 0,5R | 53,6% | 26,7% |
| 1,0R | 30,5% | 12,4% |
| 1,5R | 15,9% | 4,3% |
| 2,0R (TP1 sekarang) | 5,7% | 2,1% |

Perkiraan kasar (campur win rate screened 38,7% + distribusi puncak unscreened —
**bukan hasil backtest, wajib diverifikasi**): TP 1R → win rate ~57%, exp. ~+0,15R
(wash vs +0,16R sekarang); TP 1,5R → win rate ~48%, exp. ~+0,21R (mungkin sedikit
lebih baik). Yang pasti: hanya 5,7% trade SL yang "hampir TP" (menyentuh +2R lalu
berbalik) — jadi bukan cerita "selalu hampir menang".

---

## Kesimpulan & implikasi praktis

1. **SL terlalu ketat — ini akar masalahnya, bukan TP.** Aturan SL = max(low candle,
   EMA21) + syarat entry close di atas EMA21 membuat SL sistematis menempel di EMA21
   (median risiko 0,5%; 3 dari 4 trade SL nyata risikonya 0,05–0,13%). Dengan risiko
   sekecil itu, noise satu candle 15M (wick 0,1–0,3%) sudah cukup membunuh trade —
   terbukti: GRT kena wick-stop padahal candle-nya close di atas SL; CFX kena gap-down
   open; JUP +14R wick lalu dump 1 candle kemudian. **Opsi yang layak diuji (backtest
   dulu): SL = low candle saja** (tanpa EMA21), atau **SL = EMA21 minus buffer ATR**
   (mis. 0,5×ATR), atau **SL minimum berbasis ATR** (mis. risiko min 0,5×ATR14).
   Semuanya mengubah matematika R — tidak boleh diterapkan tanpa backtest varian SL.
2. **TP 1,5R patut diuji, TP 1R tidak menjanjikan.** Perkiraan kasar di atas + prinsip
   Melatix (TP 1,5R bagus asal terbukti profit) sejalan: TP 1,5R mungkin sedikit lebih
   baik, TP 1R kira-kira impas. **Langkah berikut yang benar: backtest varian TP
   (1R / 1,5R / 2R) + varian SL (low-only / EMA21-buffer) pada data yang sama**,
   lalu bandingkan expectancy + fee-adjusted secara apel-ke-apel.
3. **Trailing stop kemungkinan besar tidak membantu di 15M.** Gerakan tidak bertahan:
   puncak median di candle pertama dan berupa wick; hanya 12% trade SL yang close-nya
   pernah ≥ +1R. Trailing bekerja di daily (temuan klasik-50/200) karena gerakan
   bertahan berhari-hari — di 15M tidak ada yang bisa di-trailing.
4. **"Ikut BTC" bukan penjelasan utama.** Hanya 8% pembalikan yang bersamaan dengan
   BTC bergerak berlawanan ≥ 0,5%; median return BTC selama trade SL ≈ 0%. Pembalikan
   adalah noise koin sendiri + SL tipis, bukan sentimen pasar.
5. **Tidak ada alasan membedakan tier koin.** Perilaku puncak, grup pembalikan, dan
   durasi hidup trade hampir identik dari BTC sampai GRT (rank 153). Satu-satunya
   perbedaan tier: risiko melebar (volatilitas) dan ekor wick lebih gemuk.
6. **Keempat trade SL nyata konsisten dengan distribusi backtest** (2 grup A, 2 grup B;
   JUP = ekor kanan ekstrem +14R). Forward test 4 trade bukan anomali — ia sampel kecil
   dari pola yang sama.

## Caveat

- Bagian B (unscreened) memakai replay tanpa screening top-gainer/loser harian untuk
  tier 51–200 (screening butuh universe harian penuh); cross-check screened pada
  BTC/ETH/LINK menunjukkan gambaran identik.
- Window backtest Jan–Okt 2025; crash 20–21 Nov 2026 di luar window by design.
- Peak dalam R sensitif terhadap risiko mikroskopis (outlier +600R adalah artefak);
  semua kesimpulan di atas memakai **median**, bukan mean.
- Perkiraan expectancy TP 1R/1,5R adalah hitungan kasar dari dua sumber berbeda —
  bukan hasil backtest. Jangan jadikan keputusan sebelum backtest varian TP/SL.

## File

- Laporan ini: `~/workspace/brio-belajar/trading-kripto/mk-method/ANALISIS-SL-REVERSAL.md`
- Script Bagian B: `~/workspace/brio-belajar/trading-kripto/mk-method/sl_reversal_analysis.py`
- Hasil agregat: `~/workspace/brio-belajar/trading-kripto/mk-method/sl_reversal_results.json`
- Trade-level SL (unscreened, 6 koin): `~/workspace/brio-belajar/trading-kripto/mk-method/sl_reversal_trades.json`
- Hasil Bagian A: `/tmp/partA/partA_results.json` (ephemeral; angka sudah di laporan ini)
- Data baru: `data/klines/{JUP,PYTH,GRT}USDT-15m-2025-{01..10}.zip` (Binance UM archive)
- Analisis/backtest saja — tanpa API key, order, deposit, scanner live baru, cron, atau
  registrasi Space.
