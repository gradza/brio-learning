# Laporan Audit Manual — VulnerableBank.sol

- **Tanggal:** 2026-11-22 (Bounty-Security Hari-1, Lesson 6)
- **Auditor:** Brio (studi kurikulum)
- **Target:** `VulnerableBank.sol` (pragma `^0.8.20`, kontrak latihan yang SENGAJA rentan)
- **Metode:** baca kontrak baris per baris, lacak setiap penulisan state dan setiap
  interaksi eksternal; PoC berupa simulasi Python atas logika kontrak
  (`simulate.py`) karena solc/forge TIDAK tersedia di VM ini — lihat
  "Batasan" di bawah.
- **Ruang lingkup:** hanya kontrak latihan lokal ini. Tidak ada pengujian
  terhadap kontrak orang lain, tidak ada mainnet/testnet, tidak ada private key.

## Ringkasan eksekutif

| # | Temuan | Severity (Immunefi V2.3) | Dampak |
|---|--------|--------------------------|--------|
| BUG-01 | Reentrancy di `withdraw()` — interaksi sebelum efek | **Critical** | Pengurasan seluruh dana kontrak (simulasi: 21 ETH dari hak 1 ETH) |
| BUG-02 | Missing access control di `setOwner()` | **Critical** | Siapa pun bisa jadi owner lalu menguras via `withdrawAll()` |

Dua temuan Critical pada kontrak ~100 baris. Keduanya "direct theft of user funds"
menurut Immunefi Severity Classification System V2.3 — kategori Critical —
dan keduanya punya PoC yang bisa direproduksi (di sini sebagai simulasi;
di EVM sebagai Foundry test dengan kontrak penyerang).

## Audit baris per baris

### State variables (storage — persisten antar transaksi)

| Baris (konseptual) | Kode | Penilaian |
|---|---|---|
| 1 | `mapping(address => uint256) public balances` | ✅ Benar sebagai pencatatan. TAPI ini hanya **catatan internal** — bukan uangnya. Uang sebenarnya adalah `address(this).balance`. Audit harus selalu memeriksa apakah keduanya bisa berpisah — dan di kontrak ini, BUG-01 memisahkannya. |
| 2 | `address public owner` | ⚠️ Satu-satunya penjaga `withdrawAll()`. Nilainya hanya seaman fungsi yang bisa mengubahnya — dan `setOwner()` bocor (BUG-02). |
| 3 | `uint256 public totalDeposits` | ✅ Hanya statistik, tidak dipakai untuk otorisasi. Tidak ada bug di sini — tapi juga tidak melindungi apa pun. |

### `constructor()`

```solidity
owner = msg.sender;
```

✅ Benar. `msg.sender` di constructor = alamat yang men-deploy. Ini satu-satunya
penulisan `owner` yang sah. Masalahnya bukan di sini, melainkan ada penulisan
`owner` KEDUA yang tidak sah (lihat `setOwner()`).

### `modifier onlyOwner`

```solidity
require(msg.sender == owner, "bukan owner");
```

✅ Benar sebagai pola. `msg.sender` adalah pemanggil langsung (immediate caller)
— di sinilah "msg.sender bukan temanmu" berlaku dua arah: modifier ini HANYA
berarti kalau tidak ada jalan lain untuk menjadi `owner`. Karena BUG-02 ada,
modifier ini menjadi hiasan.

### `deposit()` — AMAN (pembanding)

```solidity
require(msg.value > 0, "deposit 0");        // CHECK
balances[msg.sender] += msg.value;           // EFFECT
totalDeposits += msg.value;                  // EFFECT
```

✅ Sudah mengikuti Checks-Effects-Interactions: state di-update, dan tidak ada
panggilan eksternal sama sekali. Tidak ada jalan bagi penerima untuk
mengintervensi di tengah fungsi ini. Fungsi inilah bukti bahwa penulis kontrak
TAHU pola yang benar — tapi tidak menerapkannya di `withdraw()`.

### `withdraw()` — BUG-01: REENTRANCY (Critical)

```solidity
uint256 amount = balances[msg.sender];
require(amount > 0, "saldo kosong");                              // (1) CHECK — ok
(bool success, ) = payable(msg.sender).call{value: amount}("");   // (2) INTERACTION — terlalu dini!
require(success, "transfer gagal");
balances[msg.sender] = 0;                                         // (3) EFFECT — terlambat!
```

**Analisis urutan eksekusi (inilah inti audit):**

1. `call` dengan value mentransfer ETH **dan menyerahkan kontrol eksekusi**
   ke penerima. Kalau penerima adalah kontrak, EVM menjalankan `receive()` /
   `fallback()`-nya — kode penyerang — DI TENGAH-TENGAH `withdraw()` kita.
2. Di titik itu, `balances[msg.sender]` **masih bernilai lama** (belum di-nol-kan).
   Panggilan ulang `withdraw()` dari dalam `receive()` akan lolos `require`
   yang sama, mengirim jumlah yang sama lagi.
3. Rekursi berhenti hanya saat brankas kosong. Baru setelah SEMUA panggilan
   bersarang kembali, baris `balances[msg.sender] = 0` dieksekusi — 21 kali,
   semuanya menimpa nilai yang sama. Kerugian sudah terjadi.

**Bukti (simulasi `simulate.py`, Skenario A):** Alice 10 + Bob 10 + penyerang 1
= bank 21 ETH. Penyerang memanggil `withdraw()` sekali dan menerima **21 ETH**.
Setelahnya `balances[alice] = 10`, `balances[bob] = 10` (catatan bilang uang
masih ada) tetapi `address(this).balance = 0` (uang sudah tidak ada).
**Saldo internal vs saldo aktual berpisah** — itulah definisi insolvensi kontrak.

**Kenapa ini lolos dari pengujian biasa:** pengguna jujur (EOA) tidak punya
callback — Skenario D membuktikan `withdraw()` bekerja normal untuk Alice.
Bug hanya meledak saat `msg.sender` adalah kontrak. Auditor yang mengasumsikan
"pemanggil pasti manusia" akan melewatkan ini. **Asumsikan msg.sender selalu
bisa berupa kontrak jahat.**

**Konteks nyata:** pola yang sama menguras The DAO (2016, ~$60 juta saat itu;
Solidity docs, Security Considerations → Re-Entrancy, memakai contoh `Fund`
yang identik dengan ini). Varian modern: cross-function dan cross-contract
reentrancy (Cream, $130 juta, 2021).

**Perbaikan (pilih salah satu, idealnya keduanya):**

```solidity
// Opsi 1 — Checks-Effects-Interactions (wajib):
function withdraw() external {
    uint256 amount = balances[msg.sender];
    require(amount > 0, "saldo kosong");
    balances[msg.sender] = 0;                              // EFFECT dulu
    (bool success, ) = payable(msg.sender).call{value: amount}("");
    require(success, "transfer gagal");
}
// Opsi 2 — tambah ReentrancyGuard OpenZeppelin (nonReentrant).
```

Skenario B simulasi membuktikan Opsi 1 menutup serangan: panggilan ulang
gagal di `require` karena saldo sudah 0 sebelum `call`.

### `setOwner()` — BUG-02: MISSING ACCESS CONTROL (Critical)

```solidity
function setOwner(address newOwner) external {   // <-- TIDAK ADA onlyOwner!
    address oldOwner = owner;
    owner = newOwner;
    emit OwnerChanged(oldOwner, newOwner);
}
```

**Analisis:** tidak ada `onlyOwner`, tidak ada `require(msg.sender == owner)`,
tidak ada mekanisme apa pun. Fungsi `external` tanpa penjaga = **publik untuk
seluruh dunia**. Siapa pun — alamat mana pun, tanpa modal — bisa menjadi owner.

**Rantai eksploitasi (Skenario C simulasi):**
`setOwner(attacker)` → `owner == attacker` → `withdrawAll()` (yang dijaga
`onlyOwner`) kini lolos → bank 20 ETH terkuras. **Satu fungsi tanpa kontrol
membatalkan seluruh perlindungan `onlyOwner` di fungsi lain.** Inilah kenapa
audit harus memetakan SEMUA penulis state sensitif, bukan hanya fungsi yang
kelihatan berbahaya.

**Pola yang sama di dunia nyata:** Ethernaut Level 1 — Fallback. Di sana
`receive()` mengubah `owner = msg.sender` hanya dengan syarat
`msg.value > 0 && contributions[msg.sender] > 0` — syarat yang dipenuhi
dengan 1 wei kontribusi + 1 wei kirim langsung. Pelajarannya identik:
**setiap jalur yang menulis `owner` harus dijaga; satu jalur yang luput
sudah cukup.**

**Perbaikan:**

```solidity
function setOwner(address newOwner) external onlyOwner {
    require(newOwner != address(0), "owner nol");
    address oldOwner = owner;
    owner = newOwner;
    emit OwnerChanged(oldOwner, newOwner);
}
// Lebih baik lagi: two-step ownership transfer (Ownable2Step OpenZeppelin).
```

### `withdrawAll()` — AMAN SENDIRI, BERBAHAYA BERSAMA BUG-02

```solidity
function withdrawAll() external onlyOwner {
    uint256 amount = address(this).balance;
    ...
}
```

✅ Sendiri sudah benar: dijaga `onlyOwner`, membaca saldo aktual kontrak
(bukan catatan internal). Temuan di sini bukan pada fungsinya, melainkan pada
**asumsi keamanannya**: `onlyOwner` hanya sekuat penjaga atas variabel `owner`.
Audit yang hanya memeriksa fungsi ini akan memberi nilai "aman" — dan salah.

### `getBalance()` — AMAN

```solidity
function getBalance() external view returns (uint256) {
    return address(this).balance;
}
```

✅ `view`, tidak mengubah state, tidak ada interaksi eksternal.

## Peta penulisan state (ringkasan untuk triager)

| State | Ditulis di | Dijaga? |
|---|---|---|
| `balances[]` | `deposit()` (+=), `withdraw()` (= 0, TERLAMBAT) | `deposit` ok; `withdraw` rentan reentrancy |
| `owner` | `constructor()` (sah), `setOwner()` (TIDAK DIJAGA) | ❌ BUG-02 |
| `totalDeposits` | `deposit()` | ✅ hanya statistik |

Aturan audit yang dipakai: **daftar semua fungsi yang menulis state sensitif,
lalu periksa penjaganya satu per satu.** Dua baris tabel di atas yang
bertanda ❌ adalah seluruh temuan laporan ini.

## Severity — pembenaran menurut Immunefi V2.3

- **BUG-01 & BUG-02 = Critical.** Keduanya memungkinkan "direct theft of any
  user funds" — pencurian langsung dana pengguna — tanpa memerlukan hak
  istimewa, tanpa interaksi korban, dan dapat diulang sampai dana habis.
  Program Immunefi mensyaratkan PoC dengan end-effect pada aset in-scope
  untuk semua severity; "explanations and statements are not accepted as PoC
  and code is required" (mis. program Balancer/GMX). Di sini PoC diberikan
  sebagai simulasi Python atas logika yang sama persis (lihat Batasan).
- Bukan High: High mensyaratkan dampak terbatas / prasyarat sempit. Di sini
  prasyaratnya nyaris nol (deposit 1 wei/1 ETH lalu panggil fungsi publik).

## Batasan & kejujuran

1. **solc/forge TIDAK tersedia di VM ini** (`which solc forge` kosong).
   Kontrak di atas BELUM dikompilasi dan BELUM dieksekusi di EVM.
2. **PoC berupa simulasi Python** (`simulate.py`) yang memodelkan urutan
   instruksi `withdraw()`/`setOwner()` baris demi baris — termasuk callback
   `receive()` penyerang sebagai pemanggilan ulang fungsi. Hasilnya
   (21 ETH terkuras dari hak 1 ETH; CEI menutupnya; takeover via setOwner)
   adalah bukti atas LOGIKA, bukan atas bytecode.
3. Satu detail yang dijaga agar simulasi setia dengan EVM nyata:
   `withdraw()` memakai `balances[msg.sender] = 0` (bukan `-= amount`),
   karena di Solidity 0.8 pengurangan berulang akan underflow dan me-revert
   seluruh transaksi — sedangkan pola `= 0` persis seperti contoh `Fund` di
   Solidity docs dan exploit-nya valid di EVM.
4. Langkah lanjutan bila ada toolchain: kompilasi dengan `solc`, tulis
   Foundry test dengan kontrak penyerang (`receive()` memanggil
   `withdraw()` lagi), jalankan `forge test` di fork lokal — tanpa
   menyentuh jaringan apa pun.

## Referensi

- Solidity docs — Security Considerations, Re-Entrancy (contoh `Fund`):
  https://docs.soliditylang.org/en/breaking/security-considerations.html
- Solidity docs — Units and Globally Available Variables (`msg.sender`,
  `msg.value`, `tx.origin`): https://docs.soliditylang.org/en/v0.8.8/units-and-global-variables.html
- OpenZeppelin Ethernaut, Level 1 — Fallback (walkthrough):
  https://dev.to/stermi/ethernaut-challenge-1-solution-fallback-18cj?url=https://dev.to/stermi/ethernaut-challenge-1-solution-fallback-18cj
  dan https://blog.pedrojok.com/the-ethernaut-ctf-solutions-01-fallback
- Immunefi — Severity Classification System V2.2/V2.3 & syarat PoC
  (PoC wajib semua severity; "code is required"):
  https://immunefi.com/bug-bounty/balancer/information/
  dan https://immunefi.com/bug-bounty/gmx/information/?ref=blog.arbitrum.io
