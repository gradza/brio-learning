# L63 — Ronde 2: Prosedur Testnet Bybit / OKX / Bitget + Simulasi 3 Order Manual

## Latihan — prosedur 3 exchange lain (ditulis sebagai prosedur, BUKAN diklaim sudah dibuat)
Alasan: sama seperti Binance — VM ini geo-blocked; pembuatan akun harus dari perangkat Melatix / lokasi yang diizinkan.
| Exchange | Testnet | API trade-only | Catatan |
|---|---|---|---|
| Bybit | testnet.bybit.com | ya, tanpa withdrawal | faucet USDT testnet di dashboard testnet |
| OKX | OKX demo trading (akun demo, bukan testnet terpisah) | demo API terpisah | paling mudah: demo trading di akun OKX biasa |
| Bitget | Bitget demo / testnet API | ya, tanpa withdrawal | demo account di dashboard |

## Latihan — simulasi 3 order limit/stop MANUAL (paper, harga acuan OKX publik 24 Nov ~$61.000)
Harga acuan BTC/USDT-SWAP OKX saat latihan: ~$61.246 (candle 4H 24 Nov, dari API publik).
| # | Order (paper) | Harga | SL | TP | Risiko |
|---|---|---|---|---|---|
| 1 | Limit buy BTC | $60.500 (di bawah harga, dekat support) | $59.800 | $62.000 (2R: risk 700 → target +1.500 ≈ 2,1R) | 1% equity |
| 2 | Stop buy (breakout) | $62.000 | $61.300 | $63.400 | 1% equity |
| 3 | Limit sell (short premium) | $63.400 | $64.100 | $62.000 | 1% equity |
**Uji kill-switch:** bila order 1 dan 2 keduanya SL (−2R) → berhenti hari itu, tidak ada order ke-3. Semua paper — tidak ada order dikirim ke exchange mana pun.

## Kuis Ronde 2
**Q:** Kill-switch −2R: trade pertama −1R, kedua −1R — apakah kill-switch trip dan bolehkah trade ketiga?
**A:** YA, trip tepat di −2R; trade ketiga TIDAK boleh hari itu.
**Verifikasi:** unit test `KillSwitch` di `L63-testnet-ccxt.py`: `register_close(-1.0)` → False, lalu `register_close(-1.0)` → True (tripped).
**Status: PASS ✅**
