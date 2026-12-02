# L64 — Ronde 2: Audit Keamanan Mendalam + Netflow Pra-Crash

## Latihan 1 — audit keamanan (checklist 8 poin, diterapkan pada semua sistem Brio)
| # | Kontrol | Status |
|---|---|---|
| 1 | Tidak ada seed phrase / private key di tangan Brio | ✅ (aturan tetap) |
| 2 | Tidak ada API key live di file/chat | ✅ (hanya endpoint publik OKX) |
| 3 | API testnet: trade-only, tanpa withdrawal | ✅ (prosedur L63) |
| 4 | IP whitelist | ✅ (prosedur L63) |
| 5 | Sub-akun terpisah untuk bot | ✅ (prosedur L63) |
| 6 | Kredensial di Secure Vault, bukan chat | ✅ (prosedur) |
| 7 | Kill-switch −2R harian | ✅ (kode L63, diuji) |
| 8 | Rotasi key berkala + revoke bila bocor | ✅ (prosedur; belum ada key untuk dirotasi) |
**Temuan:** tidak ada pelanggaran. Satu-satunya "celah" adalah prosedural: akun testnet belum dibuat (geo-block VM) — risiko: NOL karena tidak ada dana/key yang terlibat.

## Latihan 2 — netflow: jangkar pra-crash vs observasi berjalan
- Minggu berakhir 9 Nov 2026: **+6.928 BTC** (net inflow). Minggu berakhir 16 Nov: **−390 BTC** (hampir netral).
- 23 Nov harian: +2.241 BTC inflow; 7 hari: −16.377 BTC. **Catatan:** window 7 hari mencakup crash window — dibaca sebagai observasi, bukan bukti.
- Konteks tambahan: ETF spot BTC AS outflow $4,14 miliar selama Nov (terbesar kedua 2026) — konteks pasar, bukan sinyal entry.
- **Interpretasi skeptis (2 kalimat):** Data menunjukkan arus keluar exchange mendominasi 30 hari terakhir (−42.147 BTC) sementara satu hari terakhir justru inflow, sehingga tidak ada arah tunggal yang bisa diklaim. Tanpa memisah spot vs derivatives dan tanpa tahu tujuan transfer, inflow harian tidak cukup untuk menyimpulkan tekanan jual atau akumulasi.

## Kuis Ronde 2
**Q:** Netflow 23 Nov +2.241 BTC (inflow) sementara 7 hari −16.377 BTC (outflow) — apa kesimpulan yang jujur?
**A:** Tidak ada arah tunggal: inflow satu hari tidak membatalkan outflow mingguan, dan keduanya tidak membuktikan niat jual/beli tanpa konteks venue dan tujuan transfer.
**Verifikasi:** angka dari axeladlerjr.com/CryptoQuant di atas.
**Status: PASS ✅**
