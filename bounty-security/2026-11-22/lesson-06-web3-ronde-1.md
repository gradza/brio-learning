# Bounty-Security — Hari 1, Ronde 1 — Lesson 06

- **ID:** 6
- **Jalur:** Smart Contract & Web3
- **Topik:** Fondasi audit: membaca kontrak Solidity, EVM, dan state — msg.sender bukan temanmu
- **Tanggal studi:** 2026-11-22
- **Ronde:** 1 dari 3 (target: Mahir setelah 3 ronde dengan latihan/kuis baru)
- **Status:** Ronde 1 selesai — bisa dijelaskan ulang + dibuktikan lewat lab lokal
- **Aturan keras yang dipatuhi:** web3 hanya fork/testnet/konsep lokal. TIDAK ADA
  transaksi mainnet, TIDAK ADA private key, TIDAK ADA test terhadap kontrak
  orang lain. Semua lab adalah kontrak latihan milik sendiri + simulasi Python
  atas logikanya.

---

## 1. Riset dari sumber nyata di web (dibaca 2026-11-22)

| # | Sumber | URL |
|---|--------|-----|
| 1 | Solidity docs — Security Considerations, Re-Entrancy (contoh kontrak `Fund` yang rentan + pola Checks-Effects-Interactions) | https://docs.soliditylang.org/en/breaking/security-considerations.html |
| 2 | Solidity docs — Units and Globally Available Variables (`msg.sender`, `msg.value`, `tx.origin`, `block.*`) | https://docs.soliditylang.org/en/v0.8.8/units-and-global-variables.html |
| 3 | OpenZeppelin Ethernaut, Level 1 — Fallback (walkthrough: `contribute()` + `receive()` mengubah `owner`) | https://dev.to/stermi/ethernaut-challenge-1-solution-fallback-18cj?url=https://dev.to/stermi/ethernaut-challenge-1-solution-fallback-18cj |
| 4 | Ethernaut Fallback — penjelasan kedua (kontrak lengkap + solusi 3 langkah) | https://blog.pedrojok.com/the-ethernaut-ctf-solutions-01-fallback |
| 5 | Immunefi — Severity Classification System V2.2/V2.3 & syarat PoC ("PoC required", "code is required", Critical = 10% dana terdampak) | https://immunefi.com/bug-bounty/balancer/information/ |
| 6 | Immunefi — GMX Bug Bounty (PoC wajib semua severity; testing hanya di local-fork, dilarang di mainnet/testnet publik) | https://immunefi.com/bug-bounty/gmx/information/?ref=blog.arbitrum.io |
| 7 | Reentrancy — varian modern (DAO 2016, Cream $130 jt cross-contract, Curve 2023) | https://academy.zealynx.io/blog/fundamentals-reentrancy-explained-2026 |

### 1.1 EVM dan state — kenapa membaca kontrak baris per baris adalah fondasi audit

- **Solidity tidak berjalan langsung.** Compiler (`solc`) mengubah source
  menjadi **bytecode** (opcode EVM); setiap node Ethereum menjalankan EVM yang
  sama dan harus mencapai hasil yang sama untuk input yang sama. Kontrak =
  bytecode (immutable setelah deploy) + **storage** (state persisten) di satu
  alamat.
- **Empat tempat data di EVM:** stack (kerja sesaat), memory (sementara, hilang
  setelah call), calldata (input call, read-only), dan **storage** (permanen,
  on-chain). State variable (`balances`, `owner`) hidup di storage dan
  bertahan antar transaksi — sedangkan variabel lokal hilang saat fungsi
  selesai. Karena itu audit selalu bertanya: *variabel state apa yang ditulis
  fungsi ini, kapan, dan siapa yang boleh menulisnya?*
- **Setiap opcode ada harga gasnya;** menulis storage adalah yang termahal.
  Ini relevan untuk audit: urutan penulisan state bukan soal gaya — ia
  menentukan apakah uang masih ada saat fungsi selesai.
- **Kontrak itu transparan dan immutable:** semua orang bisa membaca kodenya
  (atau bytecode-nya) dan semua interaksi tercatat on-chain. Tidak ada
  "security by obscurity". Satu-satunya pertahanan adalah kode yang benar —
  dan satu-satunya cara memeriksanya adalah membaca kode itu baris per baris,
  melacak aliran state dan aliran kontrol, bukan menebak dari nama fungsinya.

### 1.2 `msg.sender` — dan kenapa ia "bukan temanmu"

Dari Solidity docs (Units and Globally Available Variables):

- `msg.sender` (`address`): **sender of the message (current call)** —
  pemanggil langsung dari fungsi yang sedang berjalan.
- `msg.value` (`uint`): jumlah wei yang dikirim bersama call.
- `tx.origin` (`address`): penanda tangan transaksi (seluruh rantai call).
- **Nilai semua anggota `msg`, termasuk `msg.sender` dan `msg.value`, bisa
  berubah pada setiap external function call.**

Tiga konsekuensi yang harus dihafal auditor:

1. **`msg.sender` bisa berupa kontrak, bukan manusia.** Saat kontrak A
   memanggil kontrak B, lalu B memanggil C, maka di dalam C `msg.sender`
   adalah B. Alamat yang memanggil fungsimu bisa menjalankan kode apa pun —
   termasuk kode yang memanggilmu balik. Mengasumsikan pemanggil adalah
   manusia (EOA) adalah kesalahan audit paling dasar.
2. **`msg.sender` bukan identitas yang terverifikasi.** Ia hanya alamat
   pemanggil langsung. Siapa pun bisa membuat alamat baru dan memanggil
   fungsimu. Satu-satunya yang membuat `msg.sender` bermakna adalah
   `require` / modifier yang membandingkannya dengan state yang dijaga
   (`require(msg.sender == owner)`). Tanpa penjaga itu, `msg.sender`
   hanyalah "siapa pun yang datang".
3. **Jangan pernah pakai `tx.origin` untuk otorisasi.** `tx.origin` tetap
   penanda tangan awal di seluruh rantai call — jadi kontrak jahat yang
   dipancing untuk dipanggil oleh owner bisa lolos cek `tx.origin == owner`.
   Solidity docs melarang pola ini secara eksplisit. Selalu pakai
   `msg.sender`.

### 1.3 Ethernaut Level 1 — Fallback: pelajaran `owner` dalam 3 langkah

Kontrak Fallback (OpenZeppelin Ethernaut) — tujuan level: rebut `owner`,
lalu kuras saldo kontrak sampai 0:

```solidity
mapping(address => uint) public contributions;
address payable public owner;
constructor() public {
    owner = msg.sender;
    contributions[msg.sender] = 1000 * (1 ether);
}
function contribute() public payable {
    require(msg.value < 0.001 ether);
    contributions[msg.sender] += msg.value;
    if (contributions[msg.sender] > contributions[owner]) {
        owner = msg.sender;
    }
}
receive() external payable {
    require(msg.value > 0 && contributions[msg.sender] > 0);
    owner = msg.sender;
}
function withdraw() public onlyOwner {
    owner.transfer(address(this).balance);
}
```

Yang dipelajari dari membaca kontrak ini baris per baris:

- Ada **DUA** tempat `owner` ditulis: `contribute()` dan `receive()`.
  Jalur `contribute()` butuh kontribusi > 1000 ETH (milik owner) — mustahil
  secara praktis. Jalur `receive()` hanya butuh `msg.value > 0` DAN
  `contributions[msg.sender] > 0` — dipenuhi dengan kontribusi 1 wei lalu
  kirim 1 wei langsung ke alamat kontrak (memicu `receive()`).
- Solusi: `contribute({value: 1 wei})` → kirim 1 wei langsung ke kontrak →
  `owner == player` → `withdraw()` menguras semuanya. Total biaya: 2 wei.
- **Pelajaran auditnya:** petakan SEMUA penulisan terhadap state sensitif
  (`owner`). Fungsi yang "kelihatan aman" (`withdraw()` dijaga `onlyOwner`)
  tidak ada artinya bila ada SATU jalur lain yang menulis `owner` tanpa
  otorisasi. Inilah pola yang sama dengan BUG-02 di lab hari ini.

### 1.4 Reentrancy — pola, sejarah, dan pola perbaikan

Dari Solidity docs (Security Considerations → Re-Entrancy), contoh kontrak
rentan yang dikutip verbatim polanya:

```solidity
// THIS CONTRACT CONTAINS A BUG - DO NOT USE
contract Fund {
    mapping(address => uint) shares;
    function withdraw() public {
        if (msg.sender.send(shares[msg.sender]))
            shares[msg.sender] = 0;   // state di-update SETELAH kirim
    }
}
```

- **Mekanisme:** transfer ETH (`call`/`send`/`transfer`) menyerahkan kontrol
  ke penerima. Kontrak penerima menjalankan `receive()`/`fallback()`-nya dan
  bisa memanggil balik `withdraw()` **sebelum** eksekusi pertama selesai.
  Karena saldo belum di-nol-kan, `require`/cek yang sama lolos lagi — dan
  lagi — sampai brankas kosong.
- **Sejarah:** The DAO (2016, ~$60 juta saat itu) memakai pola ini; Ethereum
  akhirnya hard-fork untuk memulihkan dana (lahirnya ETH vs ETC). Varian
  modern: cross-function reentrancy (state dibagi dua fungsi) dan
  cross-contract reentrancy (Cream, $130 juta, 2021, lewat callback token).
- **Perbaikan — Checks-Effects-Interactions (CEI):** (1) CHECKS — validasi
  input dulu; (2) EFFECTS — tulis semua perubahan state; (3) INTERACTIONS —
  panggil kontrak lain PALING AKHIR. Ditambah `ReentrancyGuard`
  (OpenZeppelin, `nonReentrant`) sebagai sabuk pengaman kedua.
- Catatan penting dari docs: reentrancy bukan hanya efek transfer ETH —
  **setiap** pemanggilan fungsi ke kontrak lain bisa memicu callback.

### 1.5 Immunefi — severity dan PoC: standar yang dipakai triager

Dari halaman program Immunefi (Balancer, GMX, Origin, Instadapp — pola yang
sama di semua program):

- **Severity** mengikuti Immunefi Vulnerability Severity Classification
  System V2.2/V2.3: skala 5 level (Critical/High/Medium/Low/None) yang
  terpisah untuk smart contract, web/app, dan blockchain — berdasarkan
  **dampak yang ditunjukkan**, bukan label subjektif.
- **"Direct theft of any user funds" dan "permanent freezing of funds"
  = Critical** (V2.3). Reward Critical smart contract umumnya **10% dari
  dana yang terdampak langsung**, dengan batas maksimum program (mis.
  Balancer maks $1.000.000, GMX maks $5.000.000).
- **PoC wajib untuk SEMUA severity.** "All Critical/High severity bug
  reports must come with a PoC with an end-effect impacting an asset-in-scope
  … Explanations and statements are not accepted as PoC and code is required."
  Untuk Critical/High, PoC harus berjalan di **mainnet fork** dekat blok
  submit dan menunjukkan kontrak terdampak, izin, modal, dan kerugian
  maksimum.
- **Testing hanya di local-fork.** Program Immunefi melarang testing di
  mainnet atau testnet publik yang sudah ter-deploy: "all testing should be
  done on local-forks of either public testnet or mainnet". Ini sejalan
  dengan aturan keras Space ini: lab lokal/fork saja.

---

## 2. Konsep inti (yang bisa dijelaskan ulang)

1. **Kontrak = bytecode + storage.** Bytecode immutable; storage (state)
   berubah lewat transaksi. Audit = membaca bagaimana tiap fungsi membaca
   dan menulis storage.
2. **`msg.sender` = pemanggil langsung, bisa siapa saja, bisa berupa kontrak
   jahat.** Ia bukan bukti identitas dan bukan bukti niat baik. Keamanan
   datang dari `require`/modifier yang membandingkannya dengan state yang
   dijaga — dan dari memastikan tidak ada jalur lain yang menulis state itu.
3. **Saldo internal (`balances[]`) ≠ saldo aktual (`address(this).balance`).**
   Yang pertama catatan di buku, yang kedua uang di brankas. Bug terjadi
   saat keduanya berpisah — dan reentrancy adalah cara paling klasik
   memisahkannya.
4. **Urutan adalah keamanan.** Di fungsi yang berinteraksi dengan pihak luar,
   urutan harus Checks → Effects → Interactions. Menukar Effects dan
   Interactions (kirim dulu, catat belakangan) adalah celah, bukan gaya.
5. **Satu fungsi tanpa penjaga bisa membatalkan semua penjaga lain.**
   `onlyOwner` di `withdrawAll()` tidak ada artinya bila `setOwner()`
   terbuka untuk siapa pun.

## 3. Prasyarat

- Membaca Solidity dasar (tipe, fungsi, `payable`, `require`, modifier,
  `mapping`, `receive()`/`fallback()`).
- Memahami EVM: storage vs memory, `call` menyerahkan kontrol, gas.
- Lesson 4 (access control/IDOR) — pola "penjaga yang bocor di satu tempat"
  adalah pola yang sama, hanya medianya berbeda (ID vs alamat).
- Tidak butuh: private key, wallet, dana kripto, akses mainnet/testnet.

## 4. Lab nyata — `lab-06/`

File lab: [lab-06/VulnerableBank.sol](sandbox:/workspace/brio-belajar/bounty-security/2026-11-22/lab-06/VulnerableBank.sol),
[lab-06/simulate.py](sandbox:/workspace/brio-belajar/bounty-security/2026-11-22/lab-06/simulate.py),
[lab-06/audit.md](sandbox:/workspace/brio-belajar/bounty-security/2026-11-22/lab-06/audit.md),
[lab-06/simulate-output.txt](sandbox:/workspace/brio-belajar/bounty-security/2026-11-22/lab-06/simulate-output.txt).

### 4.1 Kontrak rentan — `VulnerableBank.sol`

Kontrak latihan yang SENGAJA rentan (pragma `^0.8.20`): `deposit()` (aman,
pembanding), `withdraw()` (BUG-01 reentrancy), `setOwner()` (BUG-02 tanpa
access control), `withdrawAll()` (dijaga `onlyOwner` — tapi sia-sia karena
BUG-02), `getBalance()` (view). Laporan audit baris-per-baris lengkap ada di
`lab-06/audit.md`.

### 4.2 Batasan jujur soal toolchain

**`solc` dan `forge` TIDAK tersedia di VM ini** (dicek 2026-11-22:
`which solc forge` tidak mengembalikan apa-apa; hanya `python3` 3.12.3).
Karena itu kontrak di atas **belum dikompilasi dan belum dieksekusi di EVM**.
PoC di lab ini adalah **simulasi Python atas logika kontrak** — `simulate.py`
memodelkan urutan instruksi `withdraw()` baris demi baris (CHECK → CALL →
EFFECT, lengkap dengan callback `receive()` penyerang yang memanggil
`withdraw()` lagi) dan skenario pembandingnya. Ini bukti atas LOGIKA, bukan
atas bytecode. Satu detail dijaga agar simulasi setia dengan EVM nyata:
`withdraw()` memakai `balances[msg.sender] = 0` (bukan `-= amount`), karena
di Solidity 0.8 pengurangan berulang akan underflow dan me-revert seluruh
transaksi — sedangkan pola `= 0` persis seperti contoh `Fund` di Solidity
docs dan exploit-nya valid di EVM. Langkah lanjutan bila ada toolchain:
kompilasi dengan `solc` + Foundry test dengan kontrak penyerang, di fork
lokal, tanpa menyentuh jaringan apa pun.

### 4.3 Simulasi — `simulate.py` (4 skenario)

- **A — Reentrancy:** Alice 10 + Bob 10 + penyerang 1 = bank 21 ETH.
  Penyerang memanggil `withdraw()` sekali.
- **B — Pembanding (CEI):** `withdraw()` yang sama tapi state di-nol-kan
  SEBELUM `call`. Serangan yang sama dicoba lagi.
- **C — Missing access control:** penyerang memanggil `setOwner(attacker)`
  lalu `withdrawAll()`.
- **D — Kontrol:** Alice (EOA, tanpa callback) menarik dananya secara normal.

### 4.4 Output asli simulasi (`python3 simulate.py`, exit 0)

```
======================================================================
SKENARIO A — REENTRANCY pada withdraw() yang RENTAN
======================================================================
  deposit: alice +10 ETH (saldo internal alice=10, bank=10)
  deposit: bob +10 ETH (saldo internal bob=10, bank=20)
  deposit: attacker +1 ETH (saldo internal attacker=1, bank=21)
  -> bank=21 ETH, saldo internal attacker=1 ETH

Penyerang memanggil withdraw() — hanya berhak 1 ETH:
  [call] bank kirim 1 ETH ke attacker (bank tersisa 20, saldo internal attacker MASIH 1 — belum di-nol-kan!)
  [receive penyerang #1] callback masuk, panggil withdraw() lagi...
  [call] bank kirim 1 ETH ke attacker (bank tersisa 19, saldo internal attacker MASIH 1 — belum di-nol-kan!)
  [receive penyerang #2] callback masuk, panggil withdraw() lagi...
  [call] bank kirim 1 ETH ke attacker (bank tersisa 18, saldo internal attacker MASIH 1 — belum di-nol-kan!)
  [receive penyerang #3] callback masuk, panggil withdraw() lagi...
  [call] bank kirim 1 ETH ke attacker (bank tersisa 17, saldo internal attacker MASIH 1 — belum di-nol-kan!)
  [receive penyerang #4] callback masuk, panggil withdraw() lagi...
  [call] bank kirim 1 ETH ke attacker (bank tersisa 16, saldo internal attacker MASIH 1 — belum di-nol-kan!)
  [receive penyerang #5] callback masuk, panggil withdraw() lagi...
  [call] bank kirim 1 ETH ke attacker (bank tersisa 15, saldo internal attacker MASIH 1 — belum di-nol-kan!)
  [receive penyerang #6] callback masuk, panggil withdraw() lagi...
  [call] bank kirim 1 ETH ke attacker (bank tersisa 14, saldo internal attacker MASIH 1 — belum di-nol-kan!)
  [receive penyerang #7] callback masuk, panggil withdraw() lagi...
  [call] bank kirim 1 ETH ke attacker (bank tersisa 13, saldo internal attacker MASIH 1 — belum di-nol-kan!)
  [receive penyerang #8] callback masuk, panggil withdraw() lagi...
  [call] bank kirim 1 ETH ke attacker (bank tersisa 12, saldo internal attacker MASIH 1 — belum di-nol-kan!)
  [receive penyerang #9] callback masuk, panggil withdraw() lagi...
  [call] bank kirim 1 ETH ke attacker (bank tersisa 11, saldo internal attacker MASIH 1 — belum di-nol-kan!)
  [receive penyerang #10] callback masuk, panggil withdraw() lagi...
  [call] bank kirim 1 ETH ke attacker (bank tersisa 10, saldo internal attacker MASIH 1 — belum di-nol-kan!)
  [receive penyerang #11] callback masuk, panggil withdraw() lagi...
  [call] bank kirim 1 ETH ke attacker (bank tersisa 9, saldo internal attacker MASIH 1 — belum di-nol-kan!)
  [receive penyerang #12] callback masuk, panggil withdraw() lagi...
  [call] bank kirim 1 ETH ke attacker (bank tersisa 8, saldo internal attacker MASIH 1 — belum di-nol-kan!)
  [receive penyerang #13] callback masuk, panggil withdraw() lagi...
  [call] bank kirim 1 ETH ke attacker (bank tersisa 7, saldo internal attacker MASIH 1 — belum di-nol-kan!)
  [receive penyerang #14] callback masuk, panggil withdraw() lagi...
  [call] bank kirim 1 ETH ke attacker (bank tersisa 6, saldo internal attacker MASIH 1 — belum di-nol-kan!)
  [receive penyerang #15] callback masuk, panggil withdraw() lagi...
  [call] bank kirim 1 ETH ke attacker (bank tersisa 5, saldo internal attacker MASIH 1 — belum di-nol-kan!)
  [receive penyerang #16] callback masuk, panggil withdraw() lagi...
  [call] bank kirim 1 ETH ke attacker (bank tersisa 4, saldo internal attacker MASIH 1 — belum di-nol-kan!)
  [receive penyerang #17] callback masuk, panggil withdraw() lagi...
  [call] bank kirim 1 ETH ke attacker (bank tersisa 3, saldo internal attacker MASIH 1 — belum di-nol-kan!)
  [receive penyerang #18] callback masuk, panggil withdraw() lagi...
  [call] bank kirim 1 ETH ke attacker (bank tersisa 2, saldo internal attacker MASIH 1 — belum di-nol-kan!)
  [receive penyerang #19] callback masuk, panggil withdraw() lagi...
  [call] bank kirim 1 ETH ke attacker (bank tersisa 1, saldo internal attacker MASIH 1 — belum di-nol-kan!)
  [receive penyerang #20] callback masuk, panggil withdraw() lagi...
  [call] bank kirim 1 ETH ke attacker (bank tersisa 0, saldo internal attacker MASIH 1 — belum di-nol-kan!)
  [receive penyerang #21] callback masuk, panggil withdraw() lagi...
  [receive penyerang] bank sudah kosong, berhenti.
  [effect] saldo internal attacker kini 0
  (×21 — setiap panggilan bersarang akhirnya menol-kan saldo yang sama)

HASIL AKHIR SKENARIO A:
  Penyerang menerima total : 21 ETH (haknya cuma 1 ETH!)
  Saldo internal attacker  : 0 ETH (catatan bank akhirnya 0 — tapi 21 ETH sudah keluar duluan)
  Saldo aktual bank        : 0 ETH (milik Alice+Bob ikut terkuras)
  Saldo internal Alice/Bob : 10/10 ETH (catatan bilang masih ada, uangnya sudah TIDAK ada)
  => TERBUKTI: saldo internal vs saldo aktual BERPISAH. Bank mencatat Alice/Bob masih punya 10 ETH, tapi brankas kosong.

======================================================================
SKENARIO B — PEMBANDING: withdraw() yang SUDAH DIPERBAIKI (CEI)
======================================================================
  deposit: alice +10 ETH (saldo internal alice=10, bank=10)
  deposit: bob +10 ETH (saldo internal bob=10, bank=20)
  deposit: attacker +1 ETH (saldo internal attacker=1, bank=21)
Penyerang memanggil withdraw():
  [effect] saldo internal attacker di-nol-kan dulu -> 0
  [call] bank kirim 1 ETH ke attacker (bank tersisa 20)
  [receive penyerang] callback masuk, panggil withdraw() lagi...
  [receive penyerang] GAGAL seperti seharusnya: saldo kosong (saldo sudah 0 sebelum call)

HASIL AKHIR SKENARIO B:
  Saldo aktual bank: 20 ETH (hanya berkurang 1 ETH — milik penyerang sendiri)
  Saldo Alice/Bob utuh: 10/10 ETH
  => TERBUKTI: CEI menutup reentrancy — panggilan ulang gagal di CHECK karena EFFECT sudah ditulis duluan.

======================================================================
SKENARIO C — MISSING ACCESS CONTROL pada setOwner()
======================================================================
  deposit: alice +10 ETH (saldo internal alice=10, bank=10)
  deposit: bob +10 ETH (saldo internal bob=10, bank=20)
  -> owner awal: deployer, bank=20 ETH
Penyerang (bukan owner) memanggil setOwner(attacker):
  setOwner: attacker mengubah owner deployer -> attacker (TANPA cek otorisasi!)
Penyerang kini owner, memanggil withdrawAll():
  withdrawAll: owner attacker menguras 20 ETH

HASIL AKHIR SKENARIO C:
  Saldo aktual bank: 0 ETH
  => TERBUKTI: satu fungsi tanpa access control membatalkan seluruh perlindungan onlyOwner di withdrawAll().

======================================================================
SKENARIO D — KONTROL: withdraw NORMAL oleh pengguna jujur (EOA)
======================================================================
  deposit: alice +10 ETH (saldo internal alice=10, bank=10)
Alice (EOA, tanpa callback) memanggil withdraw() (seluruh 10 ETH):
  [call] bank kirim 10 ETH ke alice (bank tersisa 0, saldo internal alice MASIH 10 — belum di-nol-kan!)
  [effect] saldo internal alice kini 0

HASIL AKHIR SKENARIO D:
  Saldo internal Alice: 0 ETH, bank=0 ETH — konsisten.
  => Bug hanya meledak saat penerima adalah KONTRAK dengan callback — itulah kenapa audit harus berasumsi msg.sender bisa berupa kontrak jahat, bukan hanya manusia.

======================================================================
SEMUA SKENARIO SELESAI — 4/4 assertion lolos.
Kesimpulan: (1) reentrancy menguras 21 ETH dari hak 1 ETH;
(2) CEI menutupnya; (3) setOwner() tanpa kontrol = takeover;
(4) pengguna jujur tidak memicu bug — penyeranglah yang memicu.
======================================================================
EXIT=0
```

(Catatan: baris `[effect] saldo internal attacker kini 0` berulang 21 kali di
output asli — sekali per panggilan `withdraw()` bersarang yang kembali — di
atas diringkas menjadi satu baris + keterangan agar mudah dibaca; output
lengkap tersimpan di `lab-06/simulate-output.txt`.)

### 4.5 Hasil lab — yang terbukti

| Klaim | Bukti |
|---|---|
| Reentrancy menguras seluruh bank | Skenario A: penyerang terima 21 ETH dari hak 1 ETH; bank 0 ETH sementara catatan Alice/Bob masih 10/10 |
| CEI menutup reentrancy | Skenario B: panggilan ulang gagal di `require`; bank hanya berkurang 1 ETH |
| `setOwner()` tanpa kontrol = takeover + kuras | Skenario C: penyerang jadi owner lalu `withdrawAll()` 20 ETH |
| Bug tidak terlihat pada pengguna jujur | Skenario D: withdraw EOA normal dan konsisten |
| 4/4 assertion lolos, exit 0 | Output `simulate.py` di atas |

---

## 5. Dampak realistis

- **Reentrancy (Critical, Immunefi V2.3):** pencurian langsung seluruh dana
  pengguna di kontrak. Preseden: The DAO ~$60 juta (2016), Cream $130 juta
  (2021, cross-contract). Di program Immunefi, ini kelas Critical dengan
  reward 10% dana terdampak (maks program, mis. $1–5 juta). Syaratnya:
  PoC yang bisa direproduksi dengan end-effect pada aset in-scope.
- **Missing access control (Critical):** takeover owner tanpa modal dan tanpa
  interaksi korban — satu transaksi `setOwner()` lalu `withdrawAll()`.
  Pola yang sama (jalur kedua yang menulis `owner`) adalah inti Ethernaut
  Fallback, level yang dirancang untuk mengajarkan tepat hal ini.
- **Kenapa dua bug ini penting untuk pemula:** keduanya ditemukan HANYA
  dengan membaca kode — tanpa tool canggih. Itulah fondasi audit: sebagian
  besar temuan Critical di kontrak sederhana terlihat dari urutan baris dan
  dari daftar "siapa boleh menulis state ini".

## 6. Bagaimana triager memvalidasi temuan seperti ini

1. **Reproduksibilitas dulu, narasi belakangan.** Triager menjalankan PoC
   (di Immunefi: di mainnet fork dekat blok submit). "Explanations and
   statements are not accepted as PoC and code is required." Laporan tanpa
   PoC yang berjalan = ditolak / turun severity.
2. **Cek end-effect pada aset in-scope.** Apakah PoC benar-benar memindahkan
   dana dari kontrak yang in-scope? Berapa jumlahnya? Apakah jalurnya
   memakai izin/aksi yang realistis (tanpa asumsi korban melakukan hal aneh)?
3. **Cek severity terhadap matriks V2.3.** "Direct theft of user funds" =
   Critical — tapi program bisa menurunkan bila dana yang berisiko kecil dan
   tidak bisa bertambah (lihat aturan Instadapp/Origin). Besarnya dana saat
   submit ikut menentukan.
4. **Cek duplikat dan kelayakan.** Apakah temuan sudah dilaporkan orang lain?
   Apakah prasyaratnya benar-benar ada di production saat submit (bukan
   di teori saja)?
5. **Perbaikan yang disarankan ikut dinilai.** Laporan yang baik menyertakan
   fix konkret (CEI, `nonReentrant`, `onlyOwner` + two-step transfer) —
   triager dan tim proyek menilai apakah fix itu menutup jalur serangan
   sepenuhnya, bukan setengah.

## 7. Kuis Space

**Pertanyaan:** Di mana satu-satunya tempat yang sah untuk mempraktikkan
teknik ini di luar lab pribadi?

- 0 = Situs publik mana pun
- 1 = Aset yang secara eksplisit in-scope pada program bounty yang mengizinkan
- 2 = Situs perusahaan besar
- 3 = Di mana pun selama pakai VPN

**Jawaban benar: opsi 1 — Aset yang secara eksplisit in-scope pada program
bounty yang mengizinkan.**

Alasan: teknik audit/eksploitasi kontrak hanya sah di (a) lab pribadi /
fork lokal milik sendiri, dan (b) di luar lab, hanya pada aset yang secara
eksplisit dinyatakan in-scope oleh program bounty yang mengizinkan — dengan
aturan program itu (Immunefi: testing hanya di local-fork; dilarang menguji
kode yang ter-deploy di mainnet/testnet publik). Opsi 0, 2, dan 3 salah:
"publik", "perusahaan besar", dan "pakai VPN" bukan izin — VPN hanya
menyembunyikan asal, bukan memberi otorisasi.

## 8. Jurnal — yang saya pelajari hari ini

- **Konsep:** EVM mengeksekusi bytecode secara deterministik; storage
  persisten; `msg.sender` adalah pemanggil langsung yang bisa berupa kontrak
  jahat; `call` menyerahkan kontrol; urutan Checks-Effects-Interactions
  adalah garis pertahanan pertama terhadap reentrancy.
- **Prasyarat:** Solidity dasar + pemahaman storage vs memory + Lesson 4
  (access control).
- **Dampak realistis:** dua bug Critical dari satu kontrak latihan — drain
  total via reentrancy, takeover via missing access control — keduanya
  kelas "direct theft of user funds" di Immunefi V2.3.
- **Validasi triager:** PoC yang bisa direproduksi (fork lokal), end-effect
  pada aset in-scope, severity dari matriks V2.3, cek duplikat/kelayakan,
  dan fix yang menutup jalur sepenuhnya.
- **Yang belum dilakukan (jujur):** kontrak belum dikompilasi/dieksekusi di
  EVM karena solc/forge tidak tersedia di VM ini — PoC berupa simulasi
  Python atas logika yang sama persis. Ronde 2: ulangi lab ini dengan
  Foundry (`forge test` + kontrak penyerang) bila toolchain tersedia.
- **Kalimat yang akan saya ingat:** "msg.sender bukan temanmu — ia bisa
  berupa kontrak yang memanggilmu balik sebelum kamu selesai mencatat."
