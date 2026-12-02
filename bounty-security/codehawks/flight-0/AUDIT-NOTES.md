# Flight 0 — Audit Notes (Puppy Raffle #2 + PasswordStore #1)

**Tanggal:** 1 Des 2026 · **Mode:** praktik offline, BUKAN submission · **Toolchain:** forge 1.10.1, solc 0.7.6 (Puppy) / 0.8.18 (PasswordStore)
**Baseline hijau sebelum audit:** Puppy Raffle `forge test` 18/18 lolos; PasswordStore 2/2 lolos.

## 1. Puppy Raffle — scope & aliran dana

- In scope: `src/PuppyRaffle.sol` (143 nSLOC). README: raffle NFT anjing, entrance fee per pemain, refund, undian tiap `raffleDuration`, 80% hadiah ke pemenang, 20% fee ke `feeAddress`.
- Fungsi eksternal/publik: `enterRaffle(address[]) payable`, `refund(uint256)`, `getActivePlayerIndex(address) view`, `selectWinner()`, `withdrawFees()`, `changeFeeAddress(address) onlyOwner`.
- Aliran dana: masuk via `enterRaffle` (fee × jumlah pemain) → disimpan di kontrak → keluar via `refund` (1× fee per pemain), `selectWinner` (80% ke pemenang), `withdrawFees` (20% akumulasi ke feeAddress).

### Invarian (yang harus selalu benar)
1. Saldo kontrak == pemain aktif × entranceFee + totalFees.
2. `refund(i)` membayar tepat 1× entranceFee, tepat sekali per pemain, dan pemain itu tidak aktif lagi.
3. `selectWinner` hanya setelah durasi + ≥4 pemain; pemenang acak & tidak dapat dipilih penyerang; 80/20 tepat.
4. `withdrawFees` hanya berhasil bila tidak ada pemain aktif dan saldo == totalFees.
5. Hanya owner yang bisa mengubah feeAddress; tidak ada duplikat di `players`.

### Hipotesis → hasil
| # | Hipotesis (1 kalimat) | Pola | Hasil |
|---|---|---|---|
| H1 | `refund` mengirim ETH sebelum menghapus pemain → reentrancy menguras kontrak | Reentrancy | **TERBUKTI** — PoC kuras 5/5 ETH (lihat FINDINGS.md F-PR-01) |
| H2 | RNG `selectWinner` dari `msg.sender + timestamp + difficulty` sepenuhnya publik → penyerang hanya memanggil saat ia menang | Oracle/harga/waktu (RNG) | **TERBUKTI** — PoC menang deterministik (F-PR-02) |
| H3 | `withdrawFees` menuntut `balance == totalFees` persis → 1 wei paksa via selfdestruct mengunci fee selamanya | DoS/griefing | **TERBUKTI** — PoC fee 0,8 ETH terkunci permanen (F-PR-03) |
| H4 | Cek duplikat `enterRaffle` O(n²) atas seluruh array → biaya gas naik kuadratik, entri akhirnya mustahil | DoS/gas | **DIBUANG sebagai finding** — pengukuran gas menunjukkan kenaikan, tapi membuktikan "brick" butuh ratusan pemain × 1 ETH; biaya griefing ke penyerang sendiri terlalu besar untuk klaim Medium yang jujur. Dicatat sebagai observasi Low/QA. |
| H5 | `selectWinner` bisa memilih slot `address(0)` hasil refund → `_safeMint(0)` revert | Edge case | **DIBUANG** — revert membatalkan seluruh tx termasuk perubahan state, ronde bisa diulang pemanggil lain; tidak ada kerugian persisten. |
| H6 | `enterRaffle([])` saat array kosong → `players.length - 1` underflow (0.7.6 unchecked) → loop tak berujung, OOG | Aritmetika | **DIBUANG** — hanya merugikan pemanggil sendiri (self-grief, bayar gas sendiri); bukan kerugian protokol. |

## 2. PasswordStore — scope & aliran dana

- In scope: `src/PasswordStore.sol` (20 nSLOC). README: "Users should be able to store a password and then retrieve it later. Others should not be able to access the password." Owner satu-satunya yang boleh set & baca.
- Fungsi eksternal: `setPassword(string)`, `getPassword() view` (cek `msg.sender == s_owner`, revert `PasswordStore__NotOwner` bila bukan).
- Tidak ada aliran dana. Asetnya: kerahasiaan + integritas satu string password.

### Invarian
1. Hanya owner yang dapat mengubah `s_password` (sesuai docstring `setPassword` + README).
2. Selain owner, tidak ada yang dapat membaca `s_password` (sesuai README).

### Hipotesis → hasil
| # | Hipotesis (1 kalimat) | Pola | Hasil |
|---|---|---|---|
| P1 | `setPassword` tidak punya cek owner → siapa saja bisa menimpa password owner | Access control hilang | **TERBUKTI** — PoC non-owner menimpa, owner membaca nilai penyerang (F-PS-01) |
| P2 | `private` bukan rahasia: storage on-chain publik → password terbaca lewat slot 1 tanpa memanggil `getPassword` | Data privat | **TERBUKTI** — PoC `vm.load` (model `eth_getStorageAt`) membaca password utuh (F-PS-02) |

## 3. Ringkasan
- Finding ber-PoC: **5** (Puppy 3, PasswordStore 2) — target 2/repo tercapai.
- Hipotesis dibuang: 3 (H4, H5, H6) — dicatat alasannya di atas, bukan disembunyikan.
- Semua PoC ada di `puppy-raffle/test/PoC.t.sol` dan `passwordstore/test/PoC.t.sol`, ditulis dari nol dari pembacaan kode di atas.
