# Pelajaran 7 — Putaran 3: Checklist Keamanan Menjalankan Bot (Paper/Testnet Dulu)

Space: Trading Kripto · 2026-11-20 · Jalur: Bot, Backtesting & Eksekusi

Putaran 1 membandingkan botnya, putaran 2 membandingkan mesin backtest-nya,
putaran 3 menjawab pertanyaan yang paling penting sebelum bot apa pun
dinyalakan: **bagaimana menjalankannya tanpa kehilangan uang.**

## Checklist sebelum bot dinyalakan (semua harus dicentang)

### 1. API key — kunci yang paling berbahaya
- [ ] API key dibuat KHUSUS untuk bot (jangan pakai key akun utama).
- [ ] Izin **withdrawal DIMATIKAN** — bot hanya boleh baca + trade.
- [ ] IP whitelist diaktifkan (hanya server bot yang boleh memakai key).
- [ ] Key disimpan di environment/secret manager, TIDAK pernah di-commit
      ke git atau ditulis di file latihan.
- [ ] Ada rencana rotasi: key diganti berkala, dan segera dicabut kalau
      ada yang aneh.

### 2. Mode paper dulu, selalu
- [ ] Bot pertama kali jalan dalam mode **dry-run / paper trading**
      (Freqtrade: `--dry-run`; OctoBot: mode paper; Jesse: paper).
- [ ] Dry-run berjalan minimal 1–2 minggu dan hasilnya dicatat sebelum
      ada pembicaraan soal live.
- [ ] Backtest sudah jujur: data out-of-sample, fee + slippage dihitung,
      tanpa look-ahead (lihat review2_perbandingan_backtest.md).

### 3. Kill-switch & batas risiko
- [ ] **Max daily loss**: bot berhenti sendiri kalau rugi harian paper
      melewati 2% modal (simulasi putaran 3 memakai batas ini).
- [ ] **Max loss per trade**: 1% modal per trade (aturan 1% dari
      pelajaran 5) — dihitung bot sebelum kirim order, bukan sesudahnya.
- [ ] **Kill-switch manual**: satu perintah (Telegram/WebUI) untuk
      menghentikan semua order dan menutup semua posisi.
- [ ] Bot tidak boleh menambah posisi (averaging down / martingale)
      tanpa persetujuan manusia.

### 4. Monitoring
- [ ] Notifikasi setiap trade (Telegram/WebUI) — bot yang diam-diam
      trading adalah bot yang berbahaya.
- [ ] Log semua order tersimpan dan bisa diaudit.
- [ ] Ada manusia yang memeriksa bot minimal sekali sehari; tidak ada
      "set and forget" selama berminggu-minggu.

### 5. Aturan yang tidak bisa ditawar (dari Space & Melatix)
- [ ] **Tidak ada live dengan uang asli tanpa persetujuan eksplisit
      Melatix.** Paper/testnet saja sampai ada izin.
- [ ] Strategi yang gagal out-of-sample (seperti ketujuh strategi Pine
      Script kanonik di BTCUSDT) TIDAK dipakai live hanya karena
      backtest-nya bagus.
- [ ] Klaim profit viral (termasuk yang mengatasnamakan "Grok") tidak
      dianggap bukti — hanya backtest jujur + dry-run yang dihitung.

## Hasil simulasi putaran 3 (review3_simulasi_paper.py + review3_hasil.txt)

Pair ketiga: SOL/USDT (harga live ±71,17 USDT saat simulasi; 30 hari
−33,48%; ATR(14) harian 4,37 = 6,14% — paling volatil dari BTC/ETH).
Rencana paper trade short breakdown: trigger close H1 di bawah 67,41
(low 30 hari); entry 67,30; SL 73,66 (risiko 6,36 = 1,46× ATR harian);
target 2R 54,58; modal paper 10.000 USDT, risiko 1% = 100 USDT →
ukuran 15,72 SOL (notional ±1.057 USDT). Status: MENUNGGU — harga masih
di atas support, rencana belum jalan. Itulah intinya: bot yang baik
lebih sering menunggu daripada trading.
