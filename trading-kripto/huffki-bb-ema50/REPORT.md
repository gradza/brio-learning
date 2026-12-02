# LAPORAN BACKTEST — Metode HuffKi24015 "Bollinger Band × EMA50"

**Tanggal:** 28 Nov 2026 | **Status:** BACKTEST SELESAI — 6 dari 6 kombinasi GAGAL target
**Spec:** `STUDY.md` di folder ini (28 Nov 2026) — pra-daftar, tidak diubah selama backtest
**Data:** Binance spot klines 30m (data.binance.vision, monthly zips) untuk 15 simbol kripto; **XAUT dari OKX spot history-candles API** (Binance TIDAK punya histori XAUTUSDT 2024–2025 — candle pertama 2026-03-26, lihat §7). 16 simbol; walk-forward IS 2024 / OOS Jan–Okt 2025; warmup Des 2023; fee 0,04% dilaporkan terpisah
**Kode + hasil:** folder ini — `huffki_engine.py`, `huffki_runner.py`, `verify_trade.py`, `fetch_xaut_okx.py`, `huffki_results.json`, `data/klines/` (345 zip Binance), `data/XAUT-USDT-30m.csv` (33.648 candle OKX)

Target pra-daftar (sama seperti v3/FVG): OOS avg R ≥ +0,10 **dan** PF ≥ 1,2 **dan** n ≥ 30 **dan** fee-adj 0,04% > 0 **dan** IS avg R > 0.

---

## 1. Ringkasan eksekutif

- **0 dari 6 kombinasi lolos target.** Yang terbaik pun masih negatif: **S0-SLmid OOS −0,007R, PF 0,967** — gagal keempat bar target sekaligus (avgR, PF, fee-adj, IS). Yang terburuk: S1-SLbrk OOS −0,019R, PF 0,946.
- **Hasilnya seragam negatif di kedua periode dan semua varian** — IS −0,016 s/d −0,058R; OOS −0,007 s/d −0,019R. Ini bukan noise (n OOS 12–14 ribu per kombinasi, t-stat −1,1 s/d −1,9) — ini metode yang secara sistematis kalah sedikit di setiap trade.
- **XAUT (proxy gold — instrumen asli metode ini) justru PALING BURUK:** IS **−0,296R, PF 0,331, WR 20,9%**; OOS −0,048 s/d −0,093R. Kripto saja (tanpa XAUT) OOS −0,003 s/d −0,015R — tetap negatif, tapi lebih baik dari XAUT. Jadi jawaban pertanyaan Melatix ("hanya cocok untuk gold atau kripto umumnya?"): **di data ini tidak cocok untuk keduanya — dan lebih buruk di gold.**
- **Akar masalahnya struktural, bukan parameter:** aturan exit penulis ("candle berlawanan arah close kembali ke dalam band → TP") di kripto M30 hampir selalu terpicu **1 candle setelah entry** (48% trade; 71% dalam 2 candle; 84% dalam 3 candle; hanya 1% yang bertahan >4 jam). "Ride the band" yang ditunjukkan di contoh chart praktis tidak pernah terjadi — band mengejar harga, sehingga candle berikutnya hampir pasti close "di dalam band".
- **Sinyalnya bukan langka — banjir:** ~30.600 trade total (S0), ~46 trade/hari se-universe, ~2,9 trade/simbol/hari. Pada BTC, 12,35% candle close di luar band (6,24% di atas +2σ, 6,11% di bawah −2σ). Breakout ±2σ di kripto M30 adalah kejadian rutin, bukan setup langka seperti kesan dari post.
- **Filter squeeze tidak membantu:** S1 hanya memblokir 19,5% sinyal dan avg R-nya sedikit LEBIH BURUK dari S0 di ketiga pasangan SL.
- **Angka avg R yang dilaporkan masih TERLALU BAIK:** 10 trade teratas S0-SLema OOS menyumbang **+274,3R** sementara totalnya −153,3R — tanpa 10 trade itu avg R OOS −0,031 (bukan −0,011). Trade terbesar (+55,8R, XAUT long) punya risk hanya 0,0162% dari harga — artefak risk mendekati nol, bukan edge (lihat §5.4).
- **Biaya dan drawdown:** fee-adj OOS −0,044 s/d −0,134R (fee rata-rata 0,03–0,12R/trade — besar karena risk tipis); MDD kronologis 197–1.036R (≈ 98–518% ekuitas pada risk 0,5%) — ekuitas-R ini bukan jalur ekuitas realistis pada 45 trade/hari, tapi menunjukkan bleed yang stabil.
- **Vonis: JANGAN forward test metode ini apa adanya.** Dua chart contoh di post adalah cherry-pick; backtest 22 bulan × 16 simbol menunjukkan tidak ada edge — di kripto maupun di gold.

---

## 2. Tabel hasil (IS 2024 / OOS Jan–Okt 2025)

| Kombinasi | IS avg R (n) | OOS avg R | OOS PF | OOS n | OOS WR | OOS t | OOS MDD | fee-adj 0,04% | trade/hari OOS | Vonis |
|---|---|---|---|---|---|---|---|---|---|---|
| S0-SLema | −0,016 (16.576) | −0,011 | 0,958 | 14.014 | 31,0% | −1,10 | 324,8R | −0,122 | 46,1 | GAGAL |
| S0-SLbrk | −0,058 (16.456) | −0,013 | 0,963 | 13.895 | 31,6% | −1,38 | 302,0R | −0,074 | 45,7 | GAGAL |
| **S0-SLmid** | −0,034 (16.367) | **−0,007** | **0,967** | 13.807 | 32,2% | −1,21 | 204,5R | −0,044 | 45,4 | GAGAL (terbaik, tetap negatif) |
| S1-SLema | −0,041 (14.277) | −0,015 | 0,942 | 12.160 | 30,7% | −1,44 | 309,5R | −0,134 | 40,0 | GAGAL |
| S1-SLbrk | −0,054 (14.162) | −0,019 | 0,946 | 12.066 | 31,2% | −1,93 | 308,1R | −0,082 | 39,7 | GAGAL |
| S1-SLmid | −0,033 (14.086) | −0,011 | 0,949 | 11.985 | 31,8% | −1,73 | 196,9R | −0,049 | 39,4 | GAGAL |

Catatan: t-stat dan MDD bukan bagian dari target pra-daftar — konteks kekuatan bukti. MDD = max drawdown kronologis dalam R (risk 0,5%/trade; MDD 200R ≈ 100% ekuitas).

---

## 3. XAUT terpisah — gold (instrumen asli) vs 15 kripto

| Kombinasi | XAUT IS avg R (n) | XAUT IS PF | XAUT IS WR | XAUT OOS avg R (n) | XAUT OOS PF | Kripto saja OOS avg R (n) | fee-adj XAUT OOS |
|---|---|---|---|---|---|---|---|
| S0-SLema | **−0,296 (860)** | 0,331 | 20,9% | −0,048 (814) | 0,860 | −0,009 (13.200) | −0,415 |
| S0-SLbrk | −0,349 (879) | 0,392 | 19,1% | −0,061 (809) | 0,856 | −0,010 (13.086) | −0,320 |
| S0-SLmid | −0,298 (852) | 0,331 | 21,8% | −0,082 (803) | 0,740 | −0,003 (13.004) | −0,240 |
| S1-SLema | −0,339 (641) | 0,276 | 19,7% | −0,046 (613) | 0,873 | −0,014 (11.547) | −0,468 |
| S1-SLbrk | −0,370 (649) | 0,367 | 18,2% | −0,082 (611) | 0,813 | −0,015 (11.455) | −0,369 |
| S1-SLmid | −0,337 (632) | 0,285 | 20,7% | −0,093 (604) | 0,717 | −0,007 (11.381) | −0,270 |

- **XAUT IS negatif di SEMUA 12 bulan 2024** (S0-SLema: −0,10 s/d −0,49R/bulan) — bukan satu periode buruk, melainkan kekalahan konsisten. OOS 2025 membaik (sebagian besar bulan −0,07 s/d −0,32R; Agu 2025 +0,54R — bulan itu didongkrak satu trade +55,8R, lihat §5.4).
- Per-simbol OOS (S0-SLema, 16 simbol): tidak ada simbol dengan edge — terbaik DOT +0,068R, BTC +0,041R, ETH +0,034R; terburuk ADA −0,050R, XAUT −0,048R, ARB −0,037R. 11 dari 16 simbol negatif. (S0-SLmid: XAUT terburuk −0,082R; terbaik DOT +0,030R.)
- **Kesimpulan §3:** metode ini tidak bekerja di instrumen aslinya (gold) pada data 2024–2025 — apalagi di kripto. Penulis memposting contoh dari tren gold Nov 2026 yang sedang kuat; backtest menunjukkan di luar jendela itu aturannya kalah.

---

## 4. Perbandingan pra-daftar

### 4.1 Efek filter squeeze (S0 → S1, berpasangan)

| Pasangan | OOS avg R off → on | OOS n off → on | Sinyal diblokir | Kesimpulan |
|---|---|---|---|---|
| SLema | −0,011 → −0,015 | 14.014 → 12.160 | 6.383 (19,5%) | Squeeze **merugikan** |
| SLbrk | −0,013 → −0,019 | 13.895 → 12.066 | 6.379 (19,5%) | Squeeze **merugikan** |
| SLmid | −0,007 → −0,011 | 13.807 → 11.985 | 6.376 (19,5%) | Squeeze **merugikan** |

Squeeze hanya memblokir ~1 dari 5 sinyal (breakout ±2σ hampir selalu didahului bandwidth rendah — karena band menyempit adalah kondisi normal sebelum gerakan apa pun) dan yang diblokir bukan yang buruk. Aturan "tunggu band tipis" tidak menyeleksi kualitas.

### 4.2 Perbandingan SL (tanpa squeeze, S0)

SLmid (−0,007) > SLema (−0,011) > SLbrk (−0,013) di OOS; di IS urutannya SLema (−0,016) > SLmid (−0,034) > SLbrk (−0,058). **Tidak ada SL yang mengubah vonis** — selisihnya kecil dan semuanya negatif. Mekanismenya: SLmid paling lebar → paling jarang kena SL (4,8% trade vs 11,3% SLema, 16,1% SLbrk); SLbrk paling ketat (low/high candle breakout) → paling sering kena SL. Semua varian didominasi exit-rule (89% trade), bukan SL.

---

## 5. Temuan diagnostik

### 5.1 Corong (funnel) — breakout itu rutin, bukan langka (S0-SLema)

30.590 sinyal breakout segar (15.083 long + 15.507 short) → 30.590 entry (semua sinyal jadi posisi; entry langsung di close, tanpa pending) → 30.590 closed (0 open tersisa di akhir data, 0 timeout). Hanya 541 candle close-di-luar-band yang BUKAN penyeberangan segar (band-walk) — artinya syarat "body menyeberang" (A-H1) hampir tidak memfilter apa pun: 98% close-di-luar-band adalah penyeberangan segar. Pada BTC, 6,24% candle close di atas +2σ dan 6,11% di bawah −2σ. **Setup ini muncul ~3x per simbol per hari** — bertolak belakang dengan kesan "tunggu dengan sabar" di post.

### 5.2 Aturan exit membunuh trade — tidak ada "ride the band"

Distribusi lama hold (S0-SLema, semua trade): **48% keluar 1 candle setelah entry, 71% ≤ 2 candle, 84% ≤ 3 candle, hanya 1% bertahan > 8 candle (4 jam)**. Rata-rata hold 1,1 jam. Alasan exit: 89% exit-rule, 11% SL, **0% timeout** (48 jam tidak pernah tercapai). Mekanisme: setelah candle breakout besar, upper band ikut naik (band dihitung dari 20 close terakhir termasuk candle breakout) — sehingga candle berikutnya yang bearish hampir pasti close "di dalam band" dan memicu exit. Aturan exit penulis praktis setara dengan "keluar di candle berlawanan arah pertama". Di gold M30 contoh penulis, tren berjalan dengan candle-candle searah berurutan sehingga ride terjadi; di kripto M30, arah candle berganti setiap 1–2 candle dan ride tidak pernah terbentuk.

### 5.3 Sinyal terlalu sering + fee

~46 trade/hari se-universe (OOS). Fee rata-rata 0,03–0,12R/trade (0,04% round-trip dibagi risk) — besar karena risk-nya tipis (band ±2σ di M30 hanya ~0,1–0,8% dari harga). Fee-adj OOS −0,044 s/d −0,134R: **bahkan sebelum fee pun metodenya sudah negatif, dan fee memperburuknya 4–10x lipat dari avg R mentah.**

### 5.4 Konsentrasi outlier — angka headline menyanjung metode ini

| Kombinasi | OOS total R | Top-10 trade | Ex-top-10 avg R |
|---|---|---|---|
| S0-SLema | −153,3 (n=14.014) | **+274,3R (−179% dari total)** | **−0,031** (vs −0,011 headline) |
| S0-SLbrk | −173,7 | +176,9 | −0,022 |
| S0-SLmid | −100,2 | +84,5 | −0,013 |
| S1-SLema | −187,2 | +274,3 | −0,037 |

Trade terbesar S0-SLema OOS: **XAUT long +55,8R** (entry 3.336, risk hanya 0,0162% dari harga — SL EMA50 nyaris menempel di entry). 5 trade teratas semuanya punya risk 0,02–0,16% dari harga. Ini artefak aritmetika R saat risk → 0: dengan risk 0,5% ekuitas per trade, risk 0,016% harga berarti ukuran posisi ~30x notional ekuitas — tidak realistis (tidak ada bursa yang memberi leverage itu untuk XAUT spot, dan slippage akan memakan semuanya). **Tanpa 10 trade freak ini, semua kombinasi tampak LEBIH buruk.** Trade dengan risk < 0,1% harga (303 trade OOS di S0-SLema) totalnya justru −11R — jadi monster-R ini untung-untungan, bukan pola.

### 5.5 Drawdown — bleed stabil, bukan satu kecelakaan

MDD kronologis OOS 197–325R, IS 410–1.036R. Total R IS S0-SLbrk −960R (MDD 1.036R): kurva ekuitas-R turun hampir monoton. Dengan ~45 trade/hari, angka R ini bukan jalur ekuitas yang bisa dijalankan (akun akan bangkrut jauh sebelum MDD itu) — tapi arahnya jelas: metode ini kalah sedikit, sangat sering, tanpa henti.

---

## 6. Sanity check (hand-check 3 trade vs candle mentah)

Tiga trade dipilih acak (seed 20261128) dan diverifikasi baris-per-baris dengan `verify_trade.py` — **3/3 COCOK**: entry (penyeberangan body + EMA50), level SL per varian, alasan exit, dan outcome R semuanya sesuai candle mentah, tanpa lookahead:

1. **DOGE short exit +0,6969R** (S1-SLema, 22 Agu 2025): entry 0,21418, SL EMA50 0,21722; exit 13:30 di candle bullish pertama yang close kembali di atas −2σ.
2. **ARB long exit −0,1208R** (S0-SLema, 20 Apr 2024): entry 1,1442, SL EMA50 1,13261; exit 15:00 (1,5 jam setelah entry).
3. **XAUT long SL −1,0R** (S0-SLema, 1 Mei 2024): entry 2.301,3, SL EMA50 2.300,93 (risk hanya 0,37 poin = 0,016%); SL kena 12:30, satu candle setelah entry.

Indikator juga diverifikasi independen: SMA20/upper/EMA50 engine = hitungan manual pada candle BTC ke-1000 (43774,93 / 44197,54 / 43632,98 — sama persis). Harga XAUT diverifikasi terhadap harga emas yang diketahui: $2.060 (1 Jan 2024), $2.632 (1 Okt 2024), $3.862 (1 Okt 2025).

---

## 7. Asumsi & tafsir tambahan (di luar spec — semua didokumentasikan)

| # | Asumsi/tafsir |
|---|---|
| A-H1 | Entry butuh **penyeberangan segar**: long = open ≤ upper < close (body menyeberang dari dalam band); short mirror. Candle yang open-nya sudah di luar band lalu close makin jauh (band-walk) BUKAN sinyal baru. (Post hanya bilang "body menembus +2σ" — penyeberangan adalah tafsir paling setia; tanpa syarat ini, setiap candle band-walk akan dihitung sebagai entry baru.) |
| A-H2 | Exit hanya pada candle **berlawanan arah** (bearish untuk long, bullish untuk short) yang close-nya kembali ke dalam band. Candle searah yang close kembali ke dalam band TIDAK memicu exit (sesuai teks: "陰線が確定" = candle bearish terkonfirmasi). |
| A-H3 | Squeeze ON: breakout harus didahului squeeze — ada candle dalam **48 candle (24 jam) sebelum breakout** yang bandwidth-nya di bawah **persentil-20 dari 100 bandwidth sebelumnya**. |
| A-H4 | BB periode **20** (asumsi — penulis tidak menyebut; standar industri). Deviasi 2σ sesuai post. Std = std populasi (pembagi N), seperti TradingView. EMA50 di-seed SMA50. |
| A-H5 | SL ditetapkan dari candle entry dan TIDAK bergerak (bukan trailing): SLema = EMA50 saat entry; SLbrk = low/high candle breakout; SLmid = SMA20 saat entry. Trade dengan risk ≤ 0 dilewati (0 kejadian). |
| A-H6 | SL menang atas exit bila keduanya kena pada candle yang sama (konservatif, konvensi v3/FVG). Entry di close candle breakout (tanpa slippage — sedikit optimistis, standar backtest). |
| A-H7 | 1 posisi per simbol per kombinasi; **tanpa cap max-open** (spec tidak menyebut) dan tanpa kill-switch. Timeout 48 jam (96 candle) — 0 kejadian. |
| A-H8 | Periode IS/OOS dibagi dari **tanggal entry**: IS < 1 Jan 2025, OOS 1 Jan–31 Okt 2025. Trade yang masih open di akhir data dikeluarkan (0 kejadian — semua trade sudah close). |

**Perbedaan sumber data (dicatat eksplisit):**
- 15 kripto: **Binance spot** klines 30m (data.binance.vision, monthly zips, 345 file, 0 missing). Catatan teknis: file zip 2025 memakai timestamp **mikrodetik** (bukan milidetik) — dinormalisasi di loader (÷1000); ditemukan 28 Nov 2026.
- XAUT: **OKX spot** history-candles API (337 call, 33.648 candle, 0 gap). Alasan: Binance TIDAK punya histori XAUTUSDT untuk 2024–2025 — data.binance.vision 404 untuk semua interval, dan klines API (data-api.binance.vision) mengembalikan candle pertama **2026-03-26**. OKX XAUT-USDT listing sejak Jul 2022. Perilaku API terukur: param `before` diabaikan server (selalu mengembalikan 100 candle terbaru); paginasi mundur harus pakai `after` (lihat `fetch_xaut_okx.py`).
- Backtest sebelumnya (v3/FVG) memakai **Binance UM (futures)** klines 15m; backtest ini memakai **spot** 30m sesuai instruksi tugas. Untuk metode breakout body 30m, perbedaan spot-vs-perp tidak diharapkan mengubah kesimpulan (harga spot dan perp bergerak bersama; funding tidak dimodelkan di keduanya).

**Batasan yang masih terbuka:**
- Seleksi "pemenang" memakai OOS → angka pemenang optimistis (data-snooping). Di sini tidak relevan: tidak ada yang lolos, jadi tidak ada seleksi.
- Entry dimodelkan tepat di close (tanpa slippage/gap). Dengan ~46 trade/hari, slippage nyata hanya akan memperburuk hasil.
- XAUT OKX spot ≠ XAUUSD CFD/forex yang dipakai penulis (spread, sesi, dan likuiditas berbeda) — tapi sebagai proxy arah harga emas, datanya valid (harga terverifikasi §6).
- Crash window 20–21 Nov 2026 berada di luar jendela backtest (2024–Okt 2025).

---

## 8. Vonis akhir

- **Metode HuffKi24015 (Bollinger × EMA50) sebagai paket 6 kombinasi: TIDAK terbukti — 0 dari 6 lolos target, semuanya negatif di IS dan OOS, di kripto maupun di XAUT (gold).**
- **Tidak direkomendasikan forward test apa adanya.** Perbaikan yang paling mungkin berarti (bukan disetujui, hanya dicatat): aturan exit harus ditulis ulang (mis. exit hanya setelah N candle, atau trailing mengikuti band, atau TP berbasis kelipatan risk) — karena exit saat ini menutup 71% trade dalam 1 jam. Tapi itu sudah menjadi metode lain, dan basisnya (avg R −0,01R dengan WR 31%) terlalu lemah untuk diselamatkan oleh satu perubahan exit.
- **Jawaban pertanyaan Melatix:** bukan soal gold vs kripto — di data 2024–2025 metode ini kalah di keduanya, dan lebih parah di gold (XAUT IS −0,30R). Dua chart contoh di post adalah cherry-pick dari tren gold Nov 2026; bukan bukti edge.
