# Oracle & Flash Loan (id 38)

Harga spot AMM = rasio reserve satu pool; satu transaksi besar (flash loan tanpa agunan, lunas atomik) menggesernya, protokol yang percaya spot memberi pinjaman/mint tak layak. Prasyarat: spot oracle tunggal, likuiditas tipis, eksekusi di transaksi sama. Cegah: TWAP, Chainlink/median multi-sumber, circuit breaker deviasi, pisahkan update harga dari eksekusi. PoC hanya fork/testnet.

Latihan: `main.py` 3 ronde assert, lab lokal/defensif, tanpa target eksternal.
