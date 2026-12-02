# BS55 — Foundry: PoC yang Bisa Dijalankan Ulang

- `PoC.t.sol`: template test Foundry — `createSelectFork` dengan
  nomor blok di-pin, `vm.startPrank`, assert sebelum/sesudah.
- `sim_poc.py`: bukti determinisme — 2 run pada blok yang sama
  menghasilkan angka yang sama persis.
- Praktik yang benar: pin fork-block-number, cantumkan perintah
  `forge test` lengkap, assert perubahan state, tanpa kunci privat
  mainnet di dalam test.

Catatan: `forge` tidak tersedia di mesin ini (tidak bisa diinstal,
egress dibatasi); `forge test -vvv` belum dijalankan — template +
simulasi determinisme adalah pengganti lokalnya.

## Kuis
Q: Praktik mana yang membuat PoC Foundry bisa dijalankan ulang?
A: Mem-pin nomor blok fork, memakai perintah forge test yang lengkap,
   dan meng-assert perubahan state sebelum dan sesudah exploit.
   (opsi 3 — benar)
