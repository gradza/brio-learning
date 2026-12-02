# Forward-Test Cron — MK-Method

Status: TERINSTAL 23 Nov 2026 (id `mk-method-forward-test`, interval 1 jam).
Durasi: 2-3 hari (23–26 Nov); evaluasi akhir + stop oleh cron
`mk-method-forward-test-eval` 26 Nov 22:00 WIB.
Space "Uji Metode Trading" (slug `uji-metode-trading`): metode mkbijaksana
terdaftar (method_slug `mkbijaksana-ema21-15m`, id 1).

## Cron yang direncanakan

- **id:** `mk-method-forward-test`
- **owner:** `goal:trading-kripto-space-and-curriculum`
- **schedule:** interval 1h (fase 1; naik ke 15 menit bila hasil bagus)
- **title:** MK-Method forward test — hourly paper scan
- **durasi:** 1–2 minggu, lalu evaluasi akurasi (win rate, avg R)

## Body cron (siap pakai, kecuali bagian [SPACE])

```
Tugas: jalankan forward test kertas metode trading mkbijaksana (MK-Method).

1. Jalankan scanner:
   cd ~/workspace/brio-belajar/trading-kripto/mk-method && python3 mk_method_scan.py --paper
   Script ini (tanpa API key, data publik OKX + CoinGecko):
   - screening top-200 CoinGecko (OKX USDT perps), volume 24j > $5M —
     top 15 gainers (long) + top 15 losers (short)
   - cek sinyal 15M EMA 21 (aturan di mk_rules.py: body >=60%, wick <=20%,
     volume >=1,5x candle sebelumnya, avoid-filter ON)
   - Konfigurasi ini = varian SCREENED dari backtest (BACKTEST-REPORT.md):
     satu-satunya varian yang punya edge terukur (+0,162R/trade, PF 1,264).
     Varian tanpa screening expectancy-nya ~0 — jangan dipakai.
   - update paper_ledger.json (pending fill 24j, TP1 2R / SL / timeout 48j)
   - tambah log harian paper-log-YYYY-MM-DD.md

2. Catat juga setiap paper trade ke Space "Uji Metode Trading"
   (slug: uji-metode-trading) via artifact.invoke_action:
   - Metode: method_slug "mkbijaksana-ema21-15m" (id 1).
   - Sinyal baru -> openposition (method_slug, symbol, direction,
     signal_time ISO UTC berakhiran Z, entry_price, sl_price, tp_price TP1).
     Simpan id posisi Space yang dikembalikan di space_position_ids.json,
     dipetakan dari id posisi ledger.
   - Posisi close -> closeposition (id dari mapping, exit_price, exit_time,
     exit_reason: "tp" / "sl" / "expired" untuk timeout 48j).
     Bila mapping hilang, cari dulu lewat listpositions sebelum membuat ganda.
   - Jangan mencatat trade yang sama dua kali; jangan membuat posisi tanpa
     sinyal scanner yang nyata.

3. Laporkan ke chat utama HANYA bila ada sinyal baru, fill, atau close:
   token, arah (long/short), entry, SL, TP1/TP2, hasil dalam R.
   Bila tidak ada event baru, cukup catat di log harian (jangan spam chat).

Aturan keras: rekomendasi + paper ledger saja. TIDAK ada real trading,
TIDAK ada API key, TIDAK ada order, TIDAK ada deposit.
```

## Logika paper ledger (sudah dibangun di mk_method_scan.py --paper)

- Sinyal baru -> posisi paper status `pending_fill` (limit = close candle sinyal).
- Fill: candle 15M berikutnya menyentuh entry (long: low <= entry;
  short: high >= entry) dalam 24 jam -> status `open`.
  Tidak ter-fill dalam 24 jam -> `expired`.
- Close: sentuhan pertama TP1 (2R) atau SL di candle berikutnya
  (bila keduanya dalam satu candle, SL menang — konservatif).
  Tidak kena keduanya dalam 48 jam -> close di harga pasar, catat R.
- Ledger: `paper_ledger.json`; log harian: `paper-log-YYYY-MM-DD.md`;
  statistik berjalan: total posisi, open, pending, closed, win rate,
  total R, avg R.
