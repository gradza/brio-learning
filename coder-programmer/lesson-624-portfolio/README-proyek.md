# Warlock Adopted — Paper Desk DLMM
Demo: laporan paper harian (equity, posisi, scan) dari engine lokal.
Arsitektur: scanner Meteora Data API -> filter anti-rug RugCheck -> simulasi posisi bin -> ledger JSONL.
Cara menjalankan: `python3 engine.py` (poll 5 menit via cron).
Pengujian: assert filter + simulasi konversi bin; scan pertama 200 pool 0 lolos tercatat.
Trade-off: fee share aproksimasi posisi/(TVL+posisi), bukan fee bin-per-bin on-chain.
