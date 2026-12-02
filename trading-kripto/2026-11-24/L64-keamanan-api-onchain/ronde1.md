# L64 — Keamanan API Key & On-chain Dasar — Ronde 1

## Materi (inti)
API key bot: trade-only, TANPA withdrawal, whitelist IP, sub-akun terpisah, rotasi berkala.
On-chain: inflow exchange besar = koin SIAP dijual (potensi tekanan jual), TAPI bisa juga OTC/collateral/transfer internal — butuh konteks harga + data lain.

## Latihan 1 — audit API key bot (JUJUR: tidak ada key live yang bisa diaudit)
- Bot MK method + forward-test memakai endpoint PUBLIK OKX (tanpa key) — tidak ada API key live yang dipegang Brio. ✅ (sesuai aturan: Brio tidak memegang private key/seed; API key exchange hanya via Secure Vault di gerbang testnet, L63.)
- Checklist audit yang diterapkan pada prosedur testnet L63: trade-only ✅ (dirancang), tanpa withdrawal ✅, whitelist IP ✅ (prosedur), sub-akun terpisah ✅ (prosedur), key TIDAK di chat/file ✅.
- Temuan: tidak ada key live untuk diaudit — ini KEADAAN YANG BENAR, bukan kekurangan audit.

## Latihan 2 — exchange netflow BTC 7 hari (sumber publik terverifikasi)
- Netflow 23 Nov 2026: **+2.241 BTC** (net inflow harian). 7 hari s.d. 23 Nov: **−16.377 BTC** (net outflow). 30 hari: **−42.147 BTC**. Reserve terlacak: 2.847.339 BTC.
- Sumber: axeladlerjr.com (data CryptoQuant), diakses 24 Nov 2026.
- **CAVEAT (jujur):** window 7 hari ini mencakup 20–21 Nov (crash window yang DIKECUALIKAN dari pembelajaran/backtest). Jadi angka 7 hari ini dibaca sebagai OBSERVASI berjalan, bukan bukti strategi. Jangkar pra-crash: minggu berakhir 16 Nov −390 BTC; minggu berakhir 9 Nov +6.928 BTC.
- **Interpretasi skeptis (2 kalimat):** Data menunjukkan lebih banyak BTC keluar dari exchange daripada masuk selama 7–30 hari terakhir, yang konsisten dengan berkurangnya koin siap jual. Namun satu hari inflow +2.241 BTC tidak membuktikan tekanan jual akan datang, karena inflow bisa berasal dari OTC, collateral, atau transfer internal — bukan perintah jual.

## Latihan 3 — 1 alert whale Lookonchain (pre-crash, 18 Nov 2026)
- Whale bc1q7s deposit **1.040 BTC (~$67,17 juta)** ke Binance dalam 24 jam (transfer 301+299+40+220+180 BTC, via bc1qcy ke deposit wallet 1KE38). Sumber: Lookonchain via cryptonewsdesk/finwire, 18 Nov 2026.
- Alert 20 Nov (4.069 BTC / $239 juta ke Binance) DICATAT tapi DIKECUALIKAN dari kesimpulan — masuk crash window 20–21 Nov; dan analisis AInvest menunjukkan deposit itu nyata tapi "bukan bukti penjualan" (koin hanya berpindah ke wallet exchange, belum tentu dijual).
- **Interpretasi skeptis (2 kalimat):** Data menunjukkan satu whale memindahkan 1.040 BTC ke Binance pada 18 Nov, sehingga koin itu siap dijual. Namun transfer ke exchange tidak membuktikan penjualan — pemiliknya bisa memakai OTC, collateral, atau sekadar memindahkan kustodi — jadi ini sinyal waspada, bukan sinyal jual.

## Kuis Ronde 1
**Q:** Interpretasi paling jujur dari inflow exchange besar whale?
**A:** "Potensi tekanan jual meningkat karena koin siap dijual, tetapi bisa juga untuk OTC, collateral, atau transfer internal sehingga butuh konteks harga dan data lain."
**Verifikasi:** jawaban Space; persis kerangka interpretasi 2 kalimat di atas.
**Status: PASS ✅**
