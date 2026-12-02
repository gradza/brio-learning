# RENCANA T2-5 — Metode Atif Hussain: 4H Arah + 15M Sweep + Pola Entry (REVISI v3 — 28 Nov 08:39 WIB, FINAL)

**Tanggal:** 28 Nov 2026 (revisi v3) | **Status:** BACKTEST BERJALAN (keputusan Melatix 08:39 WIB: backtest dulu, lihat hasilnya)
**Sumber metode:** post X @AtifHussainOG status 2028165570345000988 (teks dikirim Melatix 28 Nov 08:08 WIB) + PDF "FVG_Trading_Strategy.pdf" dari Alif (28 Nov 08:25 WIB)
**File ini:** `~/workspace/brio-belajar/trading-kripto/mk-method-test2/RENCANA-T2-5-FVG-4H-15M.md`

---

## 0. Catatan kejujuran sumber — BACA DULU

**X masih memblokir Muse** (403 di kedua cloud browser, bahkan homepage x.com) — post itu tetap belum dibuka langsung. Teks post berasal dari transkripsi Melatix; bila file screenshot nanti menunjukkan detail berbeda, rencana direvisi lagi.

**Dua versi Atif yang diuji (keduanya dari Atif sendiri, dan keduanya berbeda):**
- **Versi sempit (PDF, "Fair Value Gap Trading Strategy (4H and 15 Min)"):** FVG 4H → harga kembali → FVG 15M baru searah → entry di FVG 15M → SL swing low/high → TP maksimal 3R (2R juga bagus). Tidak ada sweep, OB/OTE, filter 1H, atau liquidity pool. Ini versi yang ada di kepala Melatix. **Pemahaman Melatix (28 Nov 08:46 WIB): FVG di PDF ini = void (bukan ketat 3 candle)** — jadi varian N-5b (void) adalah versi PDF murni; N-5a (ketat 3 candle) hanya pembanding textbook ICT, bukan versi PDF. **Verifikasi chart PDF (28 Nov 09:44 WIB, screenshot Melatix, contoh bullish USD/JPY):** zona 4H FVG ~156,30–156,90 — zona lebar di dalam kaki displacement multi-candle (kenaikan 16–19 Des), harga kembali ke zona itu 3× dan memantul (21 Des, 30 Des, 4 Jan); zona 15M FVG ~156,60–156,75 (pita tipis) ditinggalkan pantulan dari 4H FVG; contoh trade: entry di 15M FVG, SL di swing low ~156,35, TP ~3R (position tool menunjukkan Risk/Reward 3) — semua cocok dengan aturan backtest N-5b. Jumlah candle pasti (3 vs 5 vs 8) tidak bisa ditentukan dari screenshot HP, jadi ketat 3 candle tidak 100% tersingkir untuk zona 4H — tapi void didukung chart + menang di OOS backtest (+0,123 vs +0,072), jadi definisi void dipertahankan dan backtest TIDAK perlu diulang.
- **Versi luas (post X):** 4H liquidity pool + bias → sweep di level kunci → pola entry FVG/OB/OTE → TP pool 4H berlawanan. "1H harus searah dengan 4H" hanya tambahan di **comment**, bukan di post (koreksi Melatix 28 Nov 08:34 WIB) — diperlakukan sebagai pembanding, bukan aturan wajib.

**Klaim penulis yang perlu dicatat:** Atif sendiri bilang dia **TIDAK** men-backtest metode ini 10 tahun. Tidak ada angka win rate / avg R dari penulis. Jadi T2-5 adalah uji dari nol.

**Baseline FVG dari kurikulum (pelajaran 51, 23 Nov 2026):** FVG = celah 3 candle, CE = 50% gap. Pengukuran jujur: 10/15 gap 4H (BTC/SOL/ETH, lebar ≥0,5× ATR, maks 1/hari) terisi penuh = 67% — dekat klaim umum 71–76%, tapi per aset 40–80%. Pelajaran: **definisi mengubah hasil**.

---

## 1. Metode dalam satu paragraf (dua versi)

**Sempit (PDF):** tandai FVG 4H. Tunggu harga kembali ke FVG 4H; harga melesat dan tinggalkan FVG 15M baru yang lebih kecil dan searah. Entry di FVG 15M itu. SL di swing low (bullish) / swing high (bearish). Target maksimal 3RR (2RR juga bagus). Risk maksimal 1% per trade. Pakai di banyak pair.

**Luas (post):** buka 4H, tandai major liquidity pools, tentukan bias. Bila bias jelas, turun ke 15M. Tunggu liquidity sweep di level kunci. Tunggu pola entry terbentuk setelah sweep: FVG, OB, atau OTE. Entry. Targetkan opposing liquidity pool di 4H. Bila tidak ada yang selaras, sit out. 4H memberi arah, 15M memberi timing. (Comment: 15M dan 1H harus searah dengan 4H.)

---

## 2. Definisi operasional (pra-daftar — ini yang diuji)

### 2.1 Filter 1H — pembanding on/off di KEDUA arm (keputusan Melatix 28 Nov 08:39 WIB)

- **1H setuju bila candle 1H terakhir yang sudah close berada di sisi bias dari EMA50-1H** (di atas untuk long, di bawah untuk short). Proksi mekanis untuk "1H searah", memakai konvensi EMA50 Test #2.
- Di arm sempit, "bias" = arah FVG 4H (FVG bullish = bias long).
- Alasan Melatix: patokannya 4H; di tengah jalan harga bisa naik-turun dulu sebelum sampai target — jadi filter 1H tidak wajib. Diuji sebagai pembanding: apakah dia membantu atau justru membuang winner.

### 2.2 Arm sempit (PDF) — varian N-5a / N-5b, masing-masing × 1H off/on

1. **FVG 4H** (terbaru per simbol per arah; lebar minimum ≥ 0,5× ATR(4H)).
2. **Kembali:** harga menyentuh zona FVG 4H (wick masuk).
3. **FVG 15M baru** terbentuk **dalam 8 candle 15M (2 jam)** setelah sentuhan pertama, **searah** FVG 4H. Jendela 2 jam adalah pilihan pra-daftar Brio ("quickly shoot off" di PDF) — flag: judgment call.
4. **Entry:** limit di **tepi dekat** FVG 15M baru. Fill bila harga menyentuh dalam 4 jam (16 candle 15M), bila tidak → expired, 0R. (Diubah dari 1 jam atas keputusan Melatix 28 Nov 10:34 WIB — lihat §6.)
5. **SL:** swing low / swing high kaki return (ekstrem gerakan masuk ke FVG 4H). Bila tidak ada swing yang jelas → setup batal.
6. **TP:** **3R** tetap. Dicatat juga apakah 2R sempat tersentuh (penulis: 2RR juga bagus).
7. Timeout 48 jam. Invalidasi sebelum fill: FVG 15M ditembus close body → setup batal.

| Varian | FVG (4H dan 15M) | Filter 1H |
|---|---|---|
| **N-5a** | Ketat 3 candle (ICT kanonik, wick-to-wick; lebar min ≥ 0,5× ATR TF-nya) | OFF (pembanding textbook — BUKAN versi PDF) |
| **N-5a+1H** | Ketat 3 candle | ON |
| **N-5b** | Void multi-candle (lubang gerakan searah beberapa candle; definisi luas Melatix 07:39 WIB) | OFF (**PDF apa adanya — versi PDF murni = void**, pemahaman Melatix 08:46 WIB) |
| **N-5b+1H** | Void multi-candle | ON (PDF + modifikasi 1H) |

### 2.3 Arm luas (post) — varian B-5a / B-5b / B-5c / B-5d, masing-masing × 1H off/on

1. **4H:** liquidity pool = swing high/low signifikan 4H dalam 20 candle 4H terakhir (fraktal 2 candle) + equal high/low. Bias dari struktur swing 3 swing terakhir (HH+HL = long; LH+LL = short; selain itu = tidak jelas → SIT OUT).
2. **Sweep 15M di level kunci:** wick mengambil swing ekstrem 15M terbaru ke arah berlawanan dari bias, lalu satu candle 15M close kembali ke sisi bias. Swing yang disapu harus dalam **0,5× ATR(4H)** dari salah satu pool 4H yang ditandai (flag: judgment call).
3. **Pola entry 15M** (setelah sweep, searah bias) — empat varian:

| Varian | Pola entry 15M | Definisi pra-daftar |
|---|---|---|
| **B-5a** | FVG ketat | 3 candle ICT kanonik, lebar min ≥ 0,5× ATR(15M) |
| **B-5b** | FVG void | Multi-candle (definisi luas Melatix) |
| **B-5c** | OB (order block) | Candle berlawanan arah terakhir sebelum kaki displacement; zona = high–low candle itu |
| **B-5d** | OTE (optimal trade entry) | Zona retracement Fibonacci **0,618–0,79** dari kaki sweep-ke-displacement |

4. **Entry:** limit di tepi dekat zona pola (OTE = level 0,618). Fill window 4 jam, bila tidak → expired, 0R. (Diubah dari 1 jam atas keputusan Melatix 28 Nov 10:34 WIB — lihat §6.)
5. **SL:** di luar **level yang disapu** + buffer **0,25%** (satu aturan, semua pola; dari newsletter Atif — post tidak menyebut SL).
6. **TP:** **pool 4H berlawanan yang terdekat**. Bila pool itu < **1,5R** dari entry → trade dilewati (floor pra-daftar; sensitivitas floor 2R/3R dicek saat evaluasi). Tanpa trailing, tanpa partial.
7. Timeout 48 jam. Invalidasi sebelum fill: zona pola ditembus close body → batal; bias 4H berbalik → batal.

Masing-masing dari B-5a s.d. B-5d diuji **dengan dan tanpa** filter 1H (§2.1) → 8 kombinasi arm luas.

### 2.3a Istilah akhir posisi (ditetapkan 29 Nov 2026, atas pertanyaan Melatix — bedakan, jangan samakan)

- **expired** — HANYA untuk pending yang **tidak pernah ter-fill dalam window 4 jam**. Status ledger `expired`, close_reason `expired`, 0R.
- **timeout** — HANYA untuk posisi yang **sudah ter-fill tapi tidak kena TP/SL dalam 48 jam** → force close di harga pasar. Status ledger `closed`, close_reason `timeout_48h` (engine sudah mencatat begitu sejak awal — ledger TIDAK pernah menyamakan keduanya).
- **cancelled** — pending dibatalkan **sebelum fill** karena setup invalid (anchor invalid, FVG superseded, bias 4H berbalik, zona ditembus close body). Bukan soal jam.
- **Space:** enum `exit_reason` Space kini mengenal `timeout` (ditambahkan 29 Nov 2026 atas persetujuan Melatix — tampil sebagai "timeout (force close)" di kartu posisi dan opsi "Timeout (force close)" di form tutup posisi). Sync Space memakai `timeout` langsung untuk force close 48 jam; `expired` hanya untuk pending tak ter-fill.
- Evaluasi (mid 30 Nov, akhir 2 Des) melaporkan jumlah **timeout terpisah dari expired** — jangan digabung.

### 2.4 Yang TIDAK dipakai

- **Filter sesi** (London/New York): Atif menulisnya untuk forex. Kripto 24/7 — tidak dipakai; jam sinyal dicatat sebagai dimensi analisis saat evaluasi.
- **TP parsial / trailing:** tidak ada.

### 2.5 Parameter tes (mengikuti konvensi Test #2 supaya sebanding)

- Universe backtest: **15 simbol yang sama dengan backtest own-method v3** (BTC, ETH, SOL, XRP, DOGE, ADA, LINK, AVAX, dst. — lihat `own-method-v3/engine_v3/backtest.py` SYMBOLS). Universe forward test: fixed top-200 USDT (snapshot 27 Nov 09:09 WIB, sama seperti Test #2).
- Risk: **0,5%** per trade (PDF bilang maksimal 1%, tapi risk% tidak mengubah avg R/WR/PF — jadi 0,5% dipakai supaya sebanding dengan Test #2). Cap max-open **10 per varian** (open + pending_fill).
- Scan forward test: **tiap 1 jam, backfill penuh** — tiap run memproses SEMUA candle 15M yang close sejak run terakhir secara berurutan (bukan hanya candle terakhir), sehingga sinyal/fill/TP/SL tercatat di candle yang benar, identik dengan scan 15 menit. (Diubah dari tiap 15 menit atas keputusan Melatix 28 Nov 10:47 WIB — granularitas 15M tetap dipakai buat entry/exit, frekuensi scan yang dilonggarkan; laporan maksimal 1 jam basi, selaras dengan rekap per jam.)
- Paper only. Tidak ada real trading, API key, order, deposit.
- Crash window 20–21 Nov 2026 dikecualikan sebagai bukti (aturan baku semua evaluasi).

---

## 3. Urutan kerja (backtest dulu — BERJALAN — baru forward test)

### Fase 1 — Backtest (BERJALAN, 28 Nov 2026)
- Data: Binance, 15 simbol (§2.5), walk-forward **IS 2024 / OOS Jan–Okt 2025**, candle 4H + 1H + 15M. Fee 0,04%.
- **12 kombinasi di-backtest semua:** N-5a, N-5a+1H, N-5b, N-5b+1H, B-5a, B-5a+1H, B-5b, B-5b+1H, B-5c, B-5c+1H, B-5d, B-5d+1H.
- Target pra-daftar (sama seperti v3): OOS **avg R ≥ +0,10R, PF ≥ 1,2, n ≥ 30, fee-adj 0,04% > 0, IS avg R > 0**.
- Output wajib per kombinasi: n, WR, avg R, PF, MDD, fee-adj, t-stat, **frekuensi sinyal** (sinyal/hari), **frekuensi sit-out** (bias tidak jelas / 1H tidak setuju), dan untuk arm sempit **berapa % trade yang sempat menyentuh 2R**. Untuk arm luas: distribusi jarak TP (TP kini variabel).
- Bila semua kombinasi gagal target → T2-5 **TIDAK** lanjut ke forward test; laporan ditulis dan metode ini berhenti di meja riset.
- Caveat seleksi (sama seperti v3): memilih pemenang berdasarkan OOS membuat angka pemenang optimistis (data-snooping); forward test tetap validasi sebenarnya.

### Fase 2 — Forward test T2-5 (SETELAH backtest, hanya bila ada yang lolos)
- **Maksimal 3–4 kombinasi**, dipilih dari hasil backtest (avg R + PF + frekuensi sinyal). FVG ketat hanya ikut bila hasil backtest-nya jelas lebih baik dari void. (Batas awalnya maks 2; diubah jadi 3–4 atas keputusan Melatix 28 Nov 08:43 WIB: "forward test tdk perlu dibatasi 2, bisa 3-4 jika perlu".)
- **Durasi: 28 Nov–2 Des 2026 (~4,5 hari), fill window 4 jam. Mid-evaluasi 30 Nov 22:00 WIB** (bareng evaluasi grup 15M Test #2) — laporan interim + kriteria perpanjangan; **evaluasi akhir 2 Des 22:00 WIB** (bareng checkpoint grup 1H). Bila mid-evaluasi menunjukkan sampel masih terlalu kecil, perpanjangan diputuskan Melatix di tanggal 30 Nov (bisa diperpanjang jika perlu).
- **Peringatan jujur:** rantai 4H → (1H) → sweep → pola → retrace itu langka. Dengan durasi ~4,5 hari, perkiraan trade: B-5d ~13, N-5b ~6, varian +1H ~3–5 — cukup untuk uji mesin, **belum cukup untuk vonis** kecuali B-5d. Evaluasi 2 Des melaporkan avg R + CI dan status sampel per varian; vonis hanya bila n closed ≥ 10.
- Pelaksanaan: engine + scanner baru, ledger per varian, method Space baru (id menyusul), cron scan 1 jam (backfill penuh) + cron mid-eval 30 Nov 22:00 WIB + cron eval akhir 2 Des 22:00 WIB.
- Rekap per jam (`test2-hourly-recap`) ikut mencakup T2-5 tanpa perubahan format; sinyal T2-5 **TIDAK** dikirim ke side chat Sinyal (aturan itu hanya untuk T2-4a/4b).

### Fase 3 — Evaluasi (mid-eval 30 Nov 22:00 WIB + evaluasi akhir 2 Des 22:00 WIB)
- Ukuran utama: **avg R + CI 95%** per varian (bukan total R mentah).
- Perbandingan pra-daftar: antar pola entry; efek filter 1H (on vs off, berpasangan); masing-masing vs T2-1b (baseline buffered Test #2).
- Aturan §9.c Test #2 berlaku dengan penyesuaian 28 Nov 11:20 WIB: kategori market cap **top-10, top-50, top-100, top-150, top-200 (kumulatif) + other** (MC di luar top-200 + tanpa MC, mis. SQQQ), ranking saat evaluasi via CoinGecko/CMC + rekap per koin (pos/closed/TP/SL/avg R, urut rank MC, hanya koin yang pernah di-trade).
- **Catatan Melatix 28 Nov 10:34 WIB:** filter 1H sebenarnya tidak perlu (dari backtest), tapi dipertahankan sebagai pembanding — siapa tahu di forward test beda, atau bagus untuk segmen tertentu (mis. top-10 atau top-50). Karena itu evaluasi akhir WAJIB memeriksa perbandingan +1H vs tanpa-1H per segmen MC (top-10, top-50, dst.), bukan hanya keseluruhan.
- Kriteria vonis minimum: **n closed ≥ 10 per varian**; di bawah itu → "belum terbukti, sampel kurang".

---

## 4. Risiko & hal yang bisa membuat tes ini gagal (dicatat di depan)

1. **"Major liquidity pool", "bias jelas", "significant level", dan jendela "quickly shoot off" (2 jam) adalah tafsir mekanis Brio.** Bila hasil backtest aneh (0 sinyal atau sinyal membanjir), tafsirnya yang salah, bukan pasarnya.
2. **Post tidak mendefinisikan SL** — SL arm luas diambil dari newsletter Atif; SL arm sempit (swing low/high) dari PDF.
3. **TP arm luas variabel (pool berlawanan):** distribusi R lebih lebar dari TP tetap — WR antar pola tidak bisa dibandingkan tanpa avg R.
4. **Atif tidak pernah men-backtest metode ini** (pengakuannya sendiri). Tidak ada angka acuan dari penulis.
5. **Teks post berasal dari transkripsi Melatix** (§0) — bila file screenshot nanti menunjukkan detail berbeda, rencana direvisi lagi.
6. **12 kombinasi × rantai yang langka = sampel tipis per kombinasi** — itu sebabnya forward test dibatasi maksimal 3–4 kombinasi.
7. **2,5 hari hampir pasti terlalu pendek untuk vonis** — lihat §3 Fase 2.

---

## 5. Keputusan (SELESAI — 28 Nov 08:39 WIB)

1. **Lingkup backtest:** semua 12 kombinasi, termasuk filter 1H on/off di kedua arm (arm sempit = PDF + modifikasi 1H). ✅ diputuskan Melatix 08:39 WIB.
2. **Go backtest:** YA — backtest berjalan 28 Nov 2026. ⏳
3. **Forward test — DISETUJUI Melatix 28 Nov 10:34 WIB:** 4 kombinasi — **B-5d, B-5d+1H, N-5b, N-5b+1H** — fill window **4 jam**, durasi **28 Nov–2 Des 2026** (bisa diperpanjang jika perlu, lihat mid-evaluasi 30 Nov 22:00 WIB; evaluasi akhir 2 Des 22:00 WIB). Filter 1H dipertahankan sebagai pembanding (dari backtest sebenarnya tidak perlu — lihat catatan di §3 Fase 3).
4. **Parameter §2.5** (universe, risk 0,5%, cap 10): berlaku kecuali Melatix mengubah sebelum pra-daftar dikunci.

---

## 6. Catatan berjalan — fill window (28 Nov 09:51 WIB, DIPUTUSKAN 10:34 WIB)

Melatix: fill window 1 jam kemungkinan terlalu ketat untuk metode ini — entry limit menunggu harga retrace masuk ke zona ("menunggu sampai dijemput"). Data backtest mendukung kekhawatiran ini: N-5b 433 dari 1.124 pending (39%) expired karena harga tidak retrace ke tepi gap dalam 1 jam; B-5d 627 fill expired (dari 4.294 pending). Jendela 1 jam adalah konvensi Brio (dipinjam dari grup 15M Test #2), BUKAN aturan Atif — PDF/post tidak memberi batas waktu fill.

Sensitivitas selesai 28 Nov 09:55 WIB (1 jam vs 4 jam vs 12 jam, 4 kombinasi rekomendasi) + putaran N-5a 10:11 WIB — rekomendasi **fill window 4 jam, DIPUTUSKAN Melatix 10:34 WIB** bersamaan dengan go forward test. §2 sudah direvisi ke 4 jam. Angka backtest 12 kombinasi di REPORT.md tetap berlaku sebagai baseline 1 jam; hasil window baru dilaporkan terpisah (tidak menimpa baseline).

Sensitivitas sedang dijalankan (subagent, 28 Nov 09:51 WIB): fill window 1 jam (baseline) vs 4 jam vs 12 jam, untuk 4 kombinasi rekomendasi (N-5b, N-5b+1H, B-5d, B-5d+1H), semua aturan lain tetap. Batas atas 12 jam = setengah hari; di atas itu zona dianggap basi. Keputusan window final + forward test menunggu hasil sensitivitas. Bila window berubah, angka backtest 12 kombinasi di REPORT.md tetap berlaku sebagai baseline 1 jam; hasil window baru dilaporkan terpisah (tidak menimpa baseline).

**HASIL — selesai 28 Nov 09:55 WIB** (laporan `fvg-backtest/SENSITIVITY-FILLWINDOW.md`, data `sensitivity_fillwindow.json`; sudah diverifikasi parent — angka cocok dengan REPORT.md, hanya `E.FILL_WINDOW` yang diubah):

| Kombinasi | 1 jam | 4 jam | 12 jam |
|---|---|---|---|
| N-5b (PDF murni) | +0,123R, PF 1,179 — GAGAL | **+0,205R, PF 1,310, t=2,34 — LOLOS** | +0,208R, PF 1,313 — LOLOS |
| N-5b+1H | +0,127R — GAGAL | **+0,185R, PF 1,277 — LOLOS** | +0,202R — LOLOS |
| B-5d (OTE) | +0,516R — LOLOS | +0,501R — LOLOS | +0,474R — LOLOS |
| B-5d+1H | +0,440R — LOLOS | +0,422R — LOLOS | +0,445R tapi IS −0,004 — GAGAL |

Temuan: (1) trade marginal 1h→4h berkualitas tinggi — N-5b +0,545R/trade, B-5d +0,330R — "menunggu sampai dijemput" memang cara kerja metode ini; 4h→12h melemah (B-5d marginal −0,956R/trade). (2) Window panjang TIDAK menaikkan invalidasi (N-5b invalidated 51→57→60; expired 433→228→106 — expiry berubah jadi fill). (3) Robustness terjaga di 4h (N-5b ex-top-10 +0,135; B-5d ex-top-10 +0,329). **Rekomendasi: fill window 4 jam** — menangkap hampir semua nilai, 4h→12h nyaris tidak ada tambahan. Implikasi: bila 4 jam diadopsi, scanner forward test HARUS memakai 4 jam juga (§2 masih menulis 1 jam — revisi setelah keputusan Melatix). Frekuensi naik sedikit (N-5b 1,09→1,35/hari; B-5d 2,74→2,98/hari) — forward test 2,5 hari tetap hanya uji mesin. Keputusan adopsi + forward test di tangan Melatix.

**Verifikasi chart PDF dari screenshot JELAS (28 Nov 10:05 WIB, 3 halaman lengkap) — koreksi pengukuran 09:44:** zona 4H FVG **~155,500–156,400** (~90 pip) — angka 09:44 (156,30–156,90) salah karena screenshot HP blur; zona 15M FVG ~156,600–156,750 tetap benar. Zona 4H terbentuk di sekitar SATU candle displacement besar (candle lain di kaki naik itu kecil) — jadi strict 3 candle vs void MASIH belum bisa dipisahkan dari gambar (celah 3 candle adalah kasus batas dari void); yang pasti zona itu BUKAN lubang yang mencakup seluruh kaki naik multi-hari (152,5→157,9). Mekanika trade terkonfirmasi presisi dari hal. 3/3: entry 156,751 (tepi dekat 15M FVG), SL 156,447 (swing low), TP ~157,7, Risk/Reward tepat 3 (risk 0,304 / reward 0,912) — cocok dengan aturan backtest. Harga kembali ke zona 4H berkali-kali dan memantul (21 Des, 30 Des, 2 Jan, 6 Jan). Konsekuensi: bila PDF ternyata strict, varian PDF-murni adalah N-5a (bukan N-5b) — dan N-5a belum pernah diuji di window 4 jam/12 jam. Sensitivitas fill window N-5a + N-5a+1H (1h vs 4h vs 12h) sedang dijalankan (subagent, 10:05 WIB) supaya keputusan forward test terlindungi di kedua pembacaan. Contoh bearish belum dikirim.

**HASIL sensitivitas N-5a — selesai 28 Nov 10:11 WIB** (`fvg-backtest/SENSITIVITY-FILLWINDOW-N5A.md`, sudah diverifikasi parent): N-5a GAGAL di semua window — 1 jam +0,072R PF 1,102; 4 jam +0,092R PF 1,131 t=1,09; 12 jam +0,134R PF 1,193 (near-miss, kurang 0,007). N-5a+1H juga GAGAL di semua window (−0,038 → +0,083 → +0,101). Di window 4 jam N-5b unggul +0,113R atas N-5a (+0,205 vs +0,092; PF 1,310 vs 1,131; ex-top-10 +0,135 vs +0,021) — kesenjangan justru membesar dibanding 1 jam. **KESIMPULAN: rekomendasi forward test TIDAK BERUBAH di kedua pembacaan** — set tetap B-5d, B-5d+1H, N-5b, N-5b+1H, window 4 jam. Bahkan bila PDF ternyata strict, varian PDF-murni (N-5a) tetap yang lebih lemah. Celah definisi sudah tertutup; keputusan forward test di tangan Melatix.
