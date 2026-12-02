# RINGKASAN HARI 2 — Trading Kripto, Sabtu 2026-11-21

Hari pertama tempo 2x: 16 pelajaran (2 per jalur, topik 2+3 tiap jalur), masing-masing 3 putaran sampai Mahir. Set hari ini BERSIH — terverifikasi tidak ada topik yang terlewat.

## Angka verifikasi akhir (dibaca langsung dari dashboard Space `trading-kripto`, 2026-11-21 ~13:10 WIB)

- **todayDone 16/16, todayTotal 16**
- **masteredTotal 24** (8 dari Day-1 + 16 hari ini), **completedTotal 24**
- **reviewsDue 0**, dueReviews kosong
- **XP 4200, streak 2, level Menengah** (nextLevelAt 40)
- Semua 16 pelajaran: **mastered=true, roundsDone=3, quizCorrect=true, pendingReview=null** (dicek satu per satu lewat getDashboard)

Target tugas tercapai penuh: 16/16 Mahir, reviewsDue 0.

## Per pelajaran

### L9 — Fondasi: Candle Bullish vs Bearish dan Konteks Tren
- Kuis: R1=1, R2 (reviewId 18)=1, R3 (reviewId 32)=1. Mahir 3 putaran.
- File: `lesson-09-candle-bullish-bearish/r1_candle_bullish_bearish.py`, `review2_space_candle_m15.py`, `review3_space_candle_sol_m30.py` + masing-masing `*_hasil.txt`.

### L10 — S/R: S/R Horizontal dari Swing High dan Swing Low
- Kuis: R1=1, R2 (25)=1, R3 (38)=1. Mahir 3 putaran.
- File: `lesson-10-sr-horizontal/r1_sr_horizontal.py`, `review2_space_sr_horizontal.py`, `review3_space_sr_horizontal.py` + `*_hasil.txt`.

### L11 — Struktur: BoS — Searah Tren = Lanjutan
- Kuis: R1=0, R2 (24)=1, R3 (42)=1. Mahir 3 putaran.
- **R2 (resmi, ETH/USDT H1, 200 candle, 13–21 Nov):** BoS bearish paling bersih 20 Nov 22:00, close 1.655,57 menembus LL 1.717,82 (margin −62,25), lanjut ke LL 1.581,47. Wick-only 20 Nov 11:00 (low 1.717,82, close 1.727,31). BoS bullish "buku teks" 19 Nov 20:00 margin hanya +0,01 dan GAGAL — BoS bullish bersih tidak ditemukan di 50/100/200 candle. Rencana paper short (retest 1.717,82, SL 1.764,03, target 1.625,40, RR 1:2, size 1,0820 ETH): retest tidak pernah datang (high tertinggi setelahnya 1.661,85) → **tidak ada trade, P/L $0**.
- **R3:** tidak ada BoS valid searah uptrend dalam 200 candle ETH H1 — dilaporkan apa adanya.
- File: `lesson-11-bos/r1_bos.py`, `review2_space_bos.py`, `review3_space_bos.py` + `*_hasil.txt`. Catatan: peristiwa 19 Nov 10:00 diklasifikasikan sebagai break pengonfirmasi uptrend di L11 dan sebagai CHoCH di L19 — batas definisi dijelaskan eksplisit di kedua file.

### L12 — Indikator: Moving Average — SMA vs EMA
- Kuis: R1=0, R2 (19)=1, R3 (39)=1. Mahir 3 putaran.
- File: `lesson-12-sma-ema/r1_sma_ema.py`, `review2_space_sma_ema.py`, `review3_space_sma_ema.py` + `*_hasil.txt`.

### L13 — Risk: Rumus Ukuran Posisi = (Akun × %Risiko) ÷ Jarak Stop
- Kuis: R1=0, R2 (22)=1, R3 (34)=1. Mahir 3 putaran.
- Catatan jujur: putaran 2 menghasilkan notional 139,6% akun pada salah satu skenario — dilaporkan apa adanya (dampak leverage/ukuran posisi terhadap risiko).
- File: `lesson-13-ukuran-posisi/r1_ukuran_posisi.py`, `review2_space_ukuran_posisi.py`, `review3_space_ukuran_posisi.py` + `*_hasil.txt`.

### L14 — MTF: Pasangan Timeframe yang Koheren (D1/H1/M15 dan Variasinya)
- Kuis: R1=1, R2 (28)=1, R3 (36)=1. Mahir 3 putaran.
- File: `lesson-14-pasangan-timeframe/r1_peta_timeframe.py`, `review2_space_peta_koheren.py`, `review3_space_pasangan_timeframe.py` + `*_hasil.txt`.

### L15 — Bot: CCXT — Library Universal 100+ Exchange
- Kuis: R1=0, R2 (44)=1, R3 (47)=1. Mahir 3 putaran. **CCXT asli v4.5.93 BERJALAN** (venv `/tmp/venv-ccxt`, ephemeral).
- **R2 (resmi, satu kode, ganti hanya nama exchange):** ETH/USDT — Binance 1568,65, Kraken 1568,38, OKX 1568,66 (selisih max-min 0,28 USDT / 0,0179%). Spread Binance & OKX 0,00064%, Kraken 0,02424% (~38x lebih lebar). Kraken paling lambat di OHLCV/order book (~1,2 dtk), Binance/OKX <0,4 dtk. 20 candle 15m lengkap di ketiganya, tanpa error rate limit. Uji `ETH/XYZ`: ketiganya melempar `BadSymbol`, ditangkap try/except. Audit kode: tidak ada `apiKey`/`secret`/`create_order` — hanya endpoint publik.
- **R3 (resmi, SOL/USDT M15, 25 candle, fungsi generik `fetch_data(nama_exchange)`, run 12:09 WIB):** Binance last 65,96 USDT (vol rata-rata 58.773,63 SOL/candle), Kraken last 65,96 USDT (vol rata-rata 696,18 SOL/candle), selisih close 0,0000%. **Bybit GAGAL — geo-block CloudFront 403** ("blocked access from your country") di `instruments-info`, dipetakan CCXT secara menyesatkan sebagai `RateLimitExceeded`; retry mengonfirmasi blokir persisten. try/except membuat kegagalan tidak menggagalkan skrip. SOL turun ~69,47 → 65,96 selama 25 candle. Ide paper SHORT (close 65,96 < SMA-25 68,0112, ATR 0,5204): entry 65,96, SL 69,2404, TP 59,3992 (R:R 1:2), ukuran 0,9238 SOL, notional Rp1.005.365 (20,1% modal Rp5.000.000), rugi maks Rp50.000 (1%). Tidak dieksekusi. Catatan: tidak ada skill "CCXT" di katalog skill Muse — yang dipakai dok resmi CCXT + introspeksi library.
- File: `lesson-15-ccxt/r1_ccxt_dua_exchange.py`, `review2_space_ccxt_tiga_exchange.py`, `review3_space_ccxt_tiga_exchange.py` + `*_hasil.txt`.

### L16 — AI/Grok: Grok Bot 1.0 (Perkantoran), Bukan Trading
- Kuis: R1=1, R2 (30)=1, R3 (43)=1. Mahir 3 putaran.
- File: `lesson-16-grok-bot-1-0/r1_catatan_riset_btc.md`, `r1_ringkasan_ai_perkantoran.md`, `review2_catatan_riset_eth.md`, `review3_catatan_riset_sol.md` + file pendukung.

### L17 — Fondasi: Doji dan Indecision — Kapan Pasar Ragu
- Kuis: R1=1, R2 (17)=1, R3 (31)=2. Mahir 3 putaran.
- Catatan jujur: putaran 3 hanya 3 dari 6 doji yang diminta lolos kriteria — dilaporkan apa adanya, tidak dipaksakan.
- File: `lesson-17-doji/r1_doji.py`, `review2_space_doji_m15.py`, `review3_space_doji_eth_m15.py` + `*_hasil.txt`.

### L18 — S/R: S/R Dinamis — Trendline dan Channel
- Kuis: R1=0, R2 (27)=1, R3 (37)=1. Mahir 3 putaran.
- File: `lesson-18-sr-dinamis/r1_trendline_channel.py`, `review2_space_sr_dinamis.py`, `review3_space_sr_dinamis.py` + `*_hasil.txt`.

### L19 — Struktur: CoC/CHoCH — Melawan Tren = Awal Reversal
- Kuis: R1=1, R2 (20)=2, R3 (46)=1. Mahir 3 putaran.
- **R2 (resmi, ETH H1):** downtrend 19 Nov 21:00–21 Nov 04:00 (5 LH + 5 LL). CHoCH 19 Nov 10:00, close 1.793,88 > LH 1.787,42 (margin +6,46; wick 08:00 bukan CHoCH). Retest: pullback terendah 1.793,05, level tidak pernah tersentuh; HH/HL sempat terbentuk lalu GAGAL (invalidasi 22:00 close 1.781,89, LL baru 1.750,63). Rencana paper long (retest 1.787,42, SL 1.744,14, target 1.873,98, RR 1:2, size 2,3105 ETH): retest tidak datang → **tidak ada trade, P/L $0**. What-if entry di close CHoCH: SL kena 20 Nov 04:00 (low 1.736,28), rugi penuh $100 — CHoCH valid ≠ reversal terkonfirmasi. **Koreksi file:** versi pertama pekerja paralel salah menyebut CHoCH 18 Nov 04:00 (margin +0,60) "terkonfirmasi" dan SL paper-nya sebenarnya kena (−$100); file diganti versi terkoreksi, temuan lama dilestarikan sebagai "CHoCH pembanding kedua". Penandaan R2 tetap sah (jawaban kuis [2] cocok server).
- **R3 (resmi, reviewId 46, ETH H1):** CHoCH utama 16 Nov 21:00, close 1.846,46 > LH 1.814,50 (margin +31,96, dipilih by rule: margin penutupan terbesar). Retest: 9 candle menyentuh level, semua close kembali di atas level (terendah 1.814,62) → LH jadi support; HH baru 1.843,49 (17 Nov 12:00). Lalu **invalidasi 17 Nov 16:00** (close 1.812,16), LL baru 1.785,81, BoS 17 Nov 22:00 (close 1.785,45 < LL 1.785,81). Paper trade (modal $10.000, risiko 1%): entry retest 1.814,50, SL 1.782,64, target 1.878,22 (RR 1:2), size 3,1387 ETH → **LOSS −1,00% (−$100)**, SL kena 17 Nov 22:00; keluar saat invalidasi hanya rugi $7,34 (0,07%). Kesimpulan: CHoCH valid secara definisi tapi berakhir false break.
- File: `lesson-19-coc-choch/r1_choch.py`, `review2_space_choch.py`, `review3_space_choch.py` + `*_hasil.txt`.

### L20 — Indikator: EMA 9/21 untuk Tren Pendek, EMA 50/200 untuk Rezim Pasar
- Kuis: R1=1, R2 (21)=1, R3 (41)=1. Mahir 3 putaran.
- File: `lesson-20-ema-rezim/r1_ema_rezim.py`, `review2_space_ema_rezim.py`, `review3_space_ema_rezim.py` + `*_hasil.txt`.

### L21 — Risk: R:R Minimum 1:2 dan Ekspektasi Matematis
- Kuis: R1=0, R2 (26)=0, R3 (33)=1. Mahir 3 putaran.
- Catatan jujur: premis soal putaran 2/3 tentang kelompok 1:1,5 tidak terjadi di sampel — dilaporkan apa adanya.
- File: `lesson-21-rr-expectancy/r1_rr_expectancy.py`, `review2_space_rr_expectancy.py`, `review3_space_rr_expectancy.py` + `*_hasil.txt`.

### L22 — MTF: Menentukan Bias HTF — Struktur Pasar + EMA 200
- Kuis: R1=0, R2 (23)=2, R3 (35)=1. Mahir 3 putaran.
- Catatan jujur: putaran 2 XRP NETRAL → tidak ada paper trade. EMA 200 D1/W1 adalah aproksimasi karena data <200 candle.
- File: `lesson-22-bias-htf/r1_bias_htf.py`, `review2_space_bias_htf.py`, `review3_space_bias_htf.py` + `*_hasil.txt`.

### L23 — Bot: Freqtrade — Antarmuka IStrategy dan Mode Dry-Run
- Kuis: R1=0, R2 (45)=1, R3 (48)=2. Mahir 3 putaran. **Freqtrade asli 2026.10 + TA-Lib BERJALAN** (venv persisten `/home/hatch/.venv-ft`).
- **R1 (latar):** strategi contoh EMA 9/21 RUGI di ketiga backtest (BTC H4 −1,19%, ETH H4 −1,06%, SOL H4 −1,46%) — jangan dipakai live. Dry-run start sukses tapi state awal STOPPED (butuh `/start` via RPC) → 0 trade simulasi.
- **R2 (resmi, SOL H1, strategi `StrategiEMARSI_SOL.py` EMA 12/26 + RSI 14):** backtest 30 hari (SOL −33,71%): SL −4% dan −8% **identik persis** — 9 trade, win rate 33,3% (3/9), rata-rata +0,02%, total +0,217 USDT, max drawdown 4,646 USDT (0,46%), Sharpe 0,06, profit factor 1,02. Stoploss tidak pernah tersentuh (0 exit stoploss; 1x ROI +5%, 8x exit_signal; trade terburuk −1,85%). Strategi praktis impas. Dry-run final RUNNING 04:57–05:03 UTC: **0 trade** — terverifikasi benar (EMA12 68,00 < EMA26 69,44, RSI 27,7 → enter_long False).
- **R3 (resmi, reviewId 48, strategi baru `StrategiEMARSI50_SOL.py` — EMA 12/26 + EMA 50 + RSI 14; entry cross-up + close > EMA 50 + RSI < 65; exit RSI > 75 atau cross-down; SL −2%):** backtest 30 hari (720 candle SOL H1, 22 Okt–21 Nov, pasar −37,00%): **7 trade, 0 menang, win rate 0%**, rata-rata −1,90%/trade, total **−13,33 USDT (−1,33%)**, saldo akhir 986,67 USDT, max drawdown 13,33 USDT (1,33%), profit factor 0,00, Sharpe −25,30. Exit: 3× exit_signal, 4× stop_loss, 0× ROI. Dry-run final 05:45:48–06:05:48 UTC: bot RUNNING terus (20× heartbeat, 0 error), **0 trade** — terverifikasi (candle 06:00 tutup 65,46, EMA12 67,91 < EMA26 69,40, close < EMA50 71,27, RSI 25,8 → enter_long False). **Kesimpulan: filter EMA 50 + RSI TIDAK memperbaiki hasil** (vs R2 +0,02% → −1,33%; vs R1 BTC −1,19% sama-sama win rate 0%). Penyebab: di pasar turun −37% harga hampir selalu di bawah EMA 50 (membuang trade pemenang +5% putaran 2); SL −2% mengunci rugi sebelum sinyal exit bekerja; exit RSI > 75 menunda exit sampai profit +1,60% berbalik jadi rugi −1,25%.
- File: `lesson-23-freqtrade/r1_run_backtest.py`, `review2_space_freqtrade_sol.py`, `review3_space_freqtrade_sol.py`, `freqtrade/user_data/strategies/StrategiEMARSI_SOL.py`, `freqtrade/user_data/strategies/StrategiEMARSI50_SOL.py` + `*_hasil.txt` dan log dry-run tersanitasi.

### L24 — AI/Grok: Workflow Riset Grok Versi Komunitas
- Kuis: R1=1, R2 (29)=2, R3 (40)=2. Mahir 3 putaran.
- File: `lesson-24-workflow-riset-grok/r1_verifikasi_data.py`, `review2_space_verifikasi_xrp.py`, `review3_space_verifikasi_bnb.py`, `r1_jurnal_sol.md`, `review2_space_jurnal.md`, `review3_space_jurnal_falsifikasi.md` + file pendukung.

## Catatan jujur Day-2

- **Pasar jatuh tajam selama hari belajar:** BTC ~80.000 → 58.307, ETH ~2.400 → 1.609, SOL ~75 → 67,85 (dan 65,96 saat run L15 R3 pukul 12:09 WIB). Banyak support/trendline jebol; beberapa temuan "tidak ditemukan" dilaporkan apa adanya (L17 R3: hanya 3 dari 6 doji lolos kriteria; L11 R3: tidak ada BoS valid searah uptrend dalam 200 candle ETH H1; L21 R2/R3: premis soal tentang kelompok 1:1,5 tidak terjadi di sampel; L13 R2: notional 139,6% akun; L22 R2: XRP NETRAL → tidak ada paper trade).
- **Data:** semua latihan memakai data nyata dari `data-api.binance.vision` (tanpa API key) — BTC/ETH/SOL H1/H4/D1/W1/M15/M5 + BNB/XRP/AVAX H4/D1/M15 + ETH 5m + SOL 30m, di `data/`. `api.binance.com` = HTTP 451 dari VM, jadi Binance diarahkan ke `data-api.binance.vision`. Data M1 tidak ada, diganti M5 dan dicatat. EMA 200 D1/W1 adalah aproksimasi karena data <200 candle.
- **CCXT asli v4.5.93 BERJALAN** (venv `/tmp/venv-ccxt`, ephemeral) — Binance via `data-api.binance.vision`, Kraken jalan penuh via endpoint default. **Freqtrade 2026.10 + TA-Lib asli BERJALAN** (venv persisten `/home/hatch/.venv-ft`) dengan backtest sungguhan.
- **Tiga jebakan lingkungan Freqtrade (terbukti, harus diingat):** (1) default `initial_state` = STOPPED bila tidak diset — bot jalan tapi tidak menganalisis (putaran 1 mengalami hal yang sama dan luput dicatat); (2) kredensial egress proxy dirotasi — config lama kena HTTP 407, harus ditulis segar dari env sesaat sebelum jalan; (3) websocket `stream.binance.com` gagal (SSL wrong version) — diatasi `enable_ws: false` (REST polling). Log mentah sempat mencetak URL egress proxy berisi kredensial berotasi — sudah di-redact dari file hasil dan zip backtest; skrip hanya membaca proxy dari env. Config `/tmp` berkredensial sudah dihapus.
- **Bybit geo-block:** saat L15 R3, Bybit menolak dari VM ini (CloudFront 403) — bukan kegagalan kode; CCXT memetakannya menyesatkan sebagai `RateLimitExceeded`.
- **Restart runtime VM** di tengah L23 R3 (~05:44 UTC) mematikan percobaan dry-run pertama sebelum tutup candle 06:00 — log-nya hilang; dry-run diulang dari awal dan itulah yang dilaporkan sebagai hasil final. Jebakan config: `config.json` dasar meng-override `minimal_roi` strategi jadi 5% — backtest pertama dibuang dan diulang setelah config di-set ke 1.0.
- **Perbandingan R2 vs R3 L23 bukan A/B murni:** startup 50 candle (vs 30) menggeser jendela efektif sehari, dan ROI dimatikan di putaran 3 — keduanya dicatat di file hasil.
- **Strategi contoh EMA 9/21 RUGI di ketiga backtest** (BTC H4 −1,19%, ETH H4 −1,06%, SOL H4 −1,46%) — jangan dipakai live. Filter EMA 50 + RSI di L23 R3 justru memperburuk hasil (0% win rate). Tidak ada strategi yang diuji hari ini yang layak live; semuanya paper/testnet.
- **Paper/testnet saja:** tidak ada uang asli, tidak ada API key live, tidak ada order nyata, tidak ada wallet terhubung di seluruh latihan hari ini.

## File dan folder

- Folder hari ini: `~/workspace/brio-belajar/trading-kripto/2026-11-21/` (materi: `lessons-2026-11-21.json`; data pasar: `data/`; tiap pelajaran di `lesson-09-…` s.d. `lesson-24-…`; ringkasan ini: `RINGKASAN-HARI-2.md`)
- Pola kerja: pekerja mengerjakan latihan sebagai file nyata; koordinator menandai Space secara terpusat (`completeLesson` → `generateReviewRound` → verifikasi jawaban pekerja terhadap `quizAnswer` server → `completeReviewRound`). Subagent tidak bisa memanggil aksi Space. Tidak pernah menulis langsung ke `app.db` Space.

## Berikutnya

- Besok, Minggu 2026-11-22: topik 4+5 (16 pelajaran, 2x). Senin 23 Nov: topik 6+7. Selasa 24 Nov: topik 8 saja → kurikulum 64 topik tuntas.
- Topik berbeda yang dikuasai setelah hari ini: 24/64 (8 Day-1 + 16 Day-2), yaitu 37,5% kurikulum.

## Catatan anomali — dikecualikan dari pembelajaran (keputusan Melatix, 21 Nov 2026)

Sejak 20 Nov 2026 pasar mengalami anomali: harga kripto jatuh tajam (BTC ~80.000→58.307, ETH ~2.400→1.609, SOL ~75→65,96) dan bahkan gold ikut jatuh. Data harga pada jendela anomali ini DIKECUALIKAN dari pembelajaran: hasil backtest/paper trade yang memakai data 20–21 Nov tidak dipakai sebagai bukti representatif tentang strategi (mis. kerugian pada L19 R3 dan L23 R3 tidak dihitung sebagai kegagalan strategi dalam kondisi normal). Backtest dan evaluasi strategi berikutnya memakai data di luar jendela anomali ini.
