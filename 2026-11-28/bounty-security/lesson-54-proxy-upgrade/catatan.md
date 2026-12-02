# BS54 — Proxy & Upgrade: Storage Collision & Inisialisasi

- `Proxy.sol`: implementation + proxy delegatecall minimal.
- Simulasi `sim_proxy.py`: attacker memanggil `initialize()` lebih
  dulu dan menjadi owner; versi aman menolak attacker.
- Perbaikan: `initializer` modifier (OpenZeppelin), panggil
  `initialize()` dalam transaksi deploy yang sama, dan
  `disableInitializers()` di implementation contract agar tidak bisa
  diinisialisasi langsung. Storage collision: slot proxy vs
  implementation harus selaras (EIP-1967) — variabel implementation
  yang bentrok dengan slot proxy bisa ditimpa.

Catatan: Foundry/Anvil tidak tersedia di mesin ini dan tidak bisa
diinstal (egress dibatasi); simulasi Python + file Solidity di atas
adalah pengganti lokalnya.

## Kuis
Q: Mengapa fungsi initialize() pada proxy yang tidak dilindungi
   sangat berbahaya?
A: Karena siapa pun bisa memanggilnya dan mengambil alih peran
   owner/admin bila belum diinisialisasi atau bisa dipanggil ulang.
   (opsi 2 — benar)
