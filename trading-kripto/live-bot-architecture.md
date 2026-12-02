# Arsitektur Bot Trading Live — Daemon + WebSocket (TF15, TP fix 2R)

Per 24 Nov 2026 17:51 WIB. Status: **DESAIN SAJA — bukan keputusan live.**
Paper/testnet dulu; live trading tetap butuh persetujuan eksplisit Melatix +
gerbang testnet (API key trade-only, kill-switch, dst.). Dokumen ini menjawab
pertanyaan Melatix 24 Nov 16:37 WIB ("kalau bot trading live misal pakai TF15
dan fix 2R, apa gunakan cron 15m + watcher?") dan 16:51 WIB (biaya token
daemon+websocket).

Sumber: jawaban Brio di chat 24 Nov 16:37–16:51 WIB; rencana bot MK-method
(`mkbijaksana-method-bot-plan.md`, 23 Nov 21:03 WIB); temuan forward test
15-menit 24 Nov 2026; evaluasi forward test 26 Nov 22:00 WIB (varian B: 1 Des
22:00 WIB).

## 1. Kenapa cron 15 menit + watcher TIDAK cocok untuk eksekusi live

Cron cocok untuk paper test seperti sekarang, bukan untuk bot yang pegang uang
beneran:

- **Cron tidak tepat waktu.** Run :01 bisa dieksekusi :02–:03, dan run yang
  align per 15 menit sengaja bisa didispatch sampai 5 menit lebih awal. Untuk
  strategi close-candle 15M, meleset segitu artinya entry dievaluasi dari
  candle yang salah atau harga sudah bergerak.
- **Run bisa gagal/terlewat.** Scanner hanya mengevaluasi candle terakhir
  yang close per run — run yang terlewat berarti sinyal entry hilang begitu
  saja. Di paper tidak apa-apa; di live itu trade yang hilang atau exit yang
  terlewat.
- **Di live, harga exit = harga saat bot bertindak.** Tidak seperti paper test
  yang exit-nya terkunci di close candle. Setiap detik keterlambatan deteksi
  langsung jadi biaya.

## 2. Arsitektur yang tepat

```
Exchange websocket (kline stream 15M, public, gratis)
        │  sub-detik saat candle close
        ▼
Daemon persisten (Python, jalan terus)
  ├─ Evaluasi sinyal: aturan strategi di KODE (EMA 21 15M, screening,
  │   SL 0.5ATR / baseline, TP 2R) — bukan pemanggilan agen
  ├─ Order management: pasang OCO (TP 2R + SL) di exchange saat entry
  ├─ State di disk: ledger posisi + client order ID (idempotent)
  └─ Loop poll 1 detik sebagai cadangan bila websocket putus
        │
        ▼ (hanya untuk eksepsi / supervisi / laporan)
Agen AI (Brio) — dibangunkan bila: error, posisi tidak cocok, dana aneh,
keputusan butuh penilaian, ringkasan harian, rekonsiliasi berkala
```

- **Daemon + websocket = 0 token.** Stream harga publik gratis, tanpa API key.
  Token hanya terpakai saat agen AI dibangunkan.
- **Logika eksekusi harus berupa kode, bukan pemanggilan agen** — agen terlalu
  lambat untuk ini, dan jangan libatkan LLM per trade (keputusan di kode, LLM
  hanya pengawas).

## 3. Order & exit — per varian

- **Varian TP fix 2R (baseline MK #1, MTF #2, SL 0.5ATR #3/#4):** saat entry,
  langsung pasang **OCO (TP 2R + SL)** di exchange. Exit dijaga exchange
  sendiri — bot tidak perlu bangun untuk menutup posisi. Bot hanya perlu
  bangun untuk sinyal entry baru.
- **Varian B (#5, tanpa TP, exit sinyal berlawanan):** TIDAK bisa mengandalkan
  OCO — wajib dipantau aktif tiap close candle 15M. Daemon harus mengevaluasi
  ulang tiap candle setelah fill (sama seperti scanner paper sekarang, yang
  exit-nya resilient terhadap run yang telat karena exit dieksekusi di harga
  close candle reversal, bukan harga saat scanner jalan — tapi di live,
  keterlambatan tetap jadi biaya, jadi butuh loop/streaming yang cepat).
- **Entry:** limit order di harga close candle sinyal; fill window 1 jam
  (aturan Melatix 24 Nov 14:30 WIB — pending yang tidak terisi dalam 1 jam /
  4 candle hangus, 0R). Harga tidak kembali ke situ → tidak ada trade.
- **Aturan sinyal:** sama seperti scanner paper — screening top
  gainers/losers + volume 24j > $5jt, EMA 21 15M, candle solid, volume relatif
  besar (detail ambang di `mkbijaksana-method-bot-plan.md` §3.3).

## 4. Peran cron + watcher setelah live (tetap ada, perannya beda)

- **Cron:** health check + rekonsiliasi berkala (posisi bot vs posisi
  exchange, sinyal yang terlewat, restart daemon kalau mati) + laporan harian.
- **Watcher:** alert (posisi tidak cocok, error, dana) — bukan trigger eksekusi.

## 5. Biaya token (terukur 24 jam terakhir, 24 Nov 2026)

- **Daemon + websocket: 0 token.** Biaya server juga marginal ~0 (VM ini
  sudah jalan 24/7; VPS terpisah = biaya sewa server, bukan token).
- Yang mahal adalah bungkus agen di sekeliling scanner paper sekarang:
  setup paper membangunkan agen **480×/hari** (5 test × 96 run).
  Total sistem ~513 juta token/hari; subagent rata-rata ~1,37 juta
  token/pesan; agen utama rata-rata ~365 ribu token/pesan.
- Gambaran daemon live (eksekusi oleh kode, 0 token/trade; agen hanya bangun
  untuk eksepsi, ringkasan harian, rekonsiliasi):
  - Asumsi ~30 wake/hari konteks kecil: **~2,5–11 juta token/hari**
    (~100–450 ribu/jam; ~75–330 juta/bulan) — sekitar **0,5–2%** dari total
    pemakaian sistem sekarang.
  - Kuncinya: jumlah wake + ukuran konteks per wake, bukan daemon-nya.
  - Angka ini estimasi kasar; ukur ulang setelah daemon jalan di testnet.

## 6. Kontrol risiko & keamanan (gerbang testnet, wajib sebelum live)

- **API key exchange saja — bukan wallet/seed phrase.** Trade-only, tanpa
  izin withdrawal, IP-limited bila bisa. Diberikan nanti di gerbang testnet
  via channel aman, tidak pernah ditempel di chat. Brio tidak pernah memegang
  seed phrase / private key.
- **Kill-switch:** satu perintah mematikan semua sinyal baru + membatalkan
  order terbuka (posisi yang sudah ada tetap dijaga OCO-nya).
- **Sizing:** risiko maks **0,25% modal per trade** (dari backtest MK:
  max drawdown ~96R, jadi 1% terlalu besar untuk metode ini). Batas loss
  harian + batas posisi bersamaan diputuskan sebelum testnet.
- **Aturan tanpa posisi telanjang:** order entry tidak pernah dikirim tanpa
  OCO TP/SL terpasang (atau, untuk varian B, tanpa monitor aktif yang jalan).
  Gagal pasang OCO → alert keras + jangan entry ulang diam-diam.
- **Rekonsiliasi:** tiap jam cocokkan ledger bot vs posisi exchange; selisih
  apa pun → alert + jangan trade baru sampai jelas.
- **Data crash 20–21 Nov 2026 dikecualikan** dari evaluasi strategi (aturan
  Melatix — anomali, bukan bukti representatif).

## 7. Failure mode & penanganannya

| Kejadian | Penanganan |
|---|---|
| Websocket putus | Reconnect + resync; loop poll 1 detik ambil alih sementara |
| Candle close terlewat | Evaluasi candle terakhir yang close, sekali saja (dedup token+arah <4 jam, seperti paper) |
| Daemon crash | Supervisor restart otomatis; state posisi di disk, bukan memori |
| Exchange downtime | Jangan entry baru; OCO yang sudah terpasang tetap menjaga exit |
| Partial fill | Ledger mencatat fill parsial; OCO dipasang pada qty yang terisi |
| Gagal pasang OCO | Alert + blokir entry baru sampai diperbaiki |
| Harga meleset dari limit | Limit tidak terisi dalam 1 jam → hangus (aturan fill window) |

## 8. Tahapan (masing-masing butuh go-ahead Melatix)

1. **Fase 0 — paper daemon (shadow mode).** Daemon jalan paralel dengan
   scanner cron 15-menit, tanpa order. Bandingkan sinyalnya apel lawan apel;
   target: 0 selisih sinyal selama ≥3 hari.
2. **Fase 1 — testnet.** API key testnet trade-only, ukuran kecil, kill-switch
   diuji (matikan daemon tengah posisi terbuka → OCO tetap jalan).
3. **Fase 2 — gerbang live.** Keputusan setelah evaluasi 26 Nov (dan 1 Des
   untuk varian B): varian mana yang layak, sizing final, exchange live.
   Exchange live belum diputuskan — scanner paper sekarang memakai OKX USDT
   perps (API Binance/Bybit geo-blocked); pilihan live (OKX vs Binance vs
   Bybit) diputuskan di gerbang ini.

## 9. Keputusan yang masih terbuka (untuk Melatix)

1. Exchange live: OKX / Binance / Bybit (atau tetap OKX seperti paper)?
2. Varian mana yang naik ke testnet dulu — menunggu evaluasi 26 Nov 22:00
   WIB (baseline vs MTF vs SL 0.5ATR) dan 1 Des untuk varian B?
3. Sizing final (usulan 0,25%/trade) + batas loss harian + maks posisi
   bersamaan?
4. Daemon jalan di VM ini atau VPS terpisah?

## 10. Yang dokumen ini TIDAK lakukan

- Bukan kode, bukan order, bukan API key. Tidak ada uang yang bergerak.
- Tidak mengubah forward test paper yang sedang jalan (5 test, evaluasi
  26 Nov / 1 Des tetap jalan; baseline tetap jadi control group sesuai
  keputusan Melatix 24 Nov).
