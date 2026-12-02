# L63 — Testnet & Paper Trading: Gerbang Live yang Aman — Ronde 1

## Materi (inti)
Urutan aman sebelum bot uang asli: testnet + paper trading → kill-switch → amankan API → live modal kecil.
API testnet: trade-only, TANPA withdrawal, whitelist IP, sub-akun terpisah.

## Latihan — kode ccxt sandbox + kill-switch (file nyata)
File: `L63-testnet-ccxt.py` (ccxt 4.5.94, venv di workdir).
- `KillSwitch`: trip tepat di loss harian −2R (unit test PASS).
- `position_size(equity, entry, sl)`: equity $10.000, entry 100.000, SL 99.000 → qty 0,1 BTC (unit test PASS: risk $100 / jarak $1.000).
- `make_testnet_exchange()`: Binance sandbox (`testnet.binance.vision`).
- `python -m py_compile`: **SYNTAX OK**.

## Hasil uji jaringan (JUJUR — batasan geo-block)
`fetch_balance` dan `fetch_ticker` via sandbox **GAGAL** dari VM ini:
`NetworkError: binance GET https://testnet.binance.vision/api/v3/exchangeInfo`.
Artinya: Binance/Bybit testnet **tidak bisa dijangkau dari VM ini (geo-blocked)** — akun testnet TIDAK dibuat dari VM, dan TIDAK diklaim sudah dibuat.
**Prosedur pembuatan akun (ditulis, belum dieksekusi):** 1) buka testnet.binance.vision dari perangkat/lokasi yang tidak diblokir; 2) login GitHub → dapatkan faucet testnet; 3) buat API key testnet trade-only, tanpa withdrawal, whitelist IP; 4) isi key lewat Secure Vault (bukan chat); 5) jalankan `L63-testnet-ccxt.py` → `fetch_balance` harus berhasil; 6) uji kill-switch dengan 2 loss −1R beruntun; 7) baru bicara live modal kecil.
Tidak ada order uang asli. Tidak ada API key live.

## Kuis Ronde 1
**Q:** Langkah paling aman sebelum bot uang asli?
**A:** "Uji di testnet dan paper trading, pasang kill-switch, amankan API, lalu mulai live dengan modal kecil."
**Verifikasi:** jawaban Space; urutan ini yang dipraktikkan di latihan (kode + prosedur di atas).
**Status: PASS ✅**
