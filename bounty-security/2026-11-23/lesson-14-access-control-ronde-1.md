# L14 — Access Control & Incomplete Path (Ronde 1) — 23 Nov 2026

**Jalur:** Smart Contract & Web3 · **Topik #2** · **Lesson ID Space: 14**
**Materi Space:** incomplete path — satu fungsi sensitif dilindungi modifier
(`onlyOwner`), fungsi SAUDARA yang efeknya serupa lupa dilindungi
(`emergencyWithdraw`, `setOwner`, `mint`, `updateConfig`). Penyebab: fungsi
baru ditambahkan belakangan tanpa menyalin modifier; fungsi turunan /
delegatecall / proxy terlewat. Deteksi: matriks akses semua fungsi publik +
uji dari alamat bukan-owner di fork/testnet. Pencegahan: OpenZeppelin
AccessControl/Ownable + tes revert untuk setiap fungsi sensitif.

## Lab: simulasi Python (forge/solc TIDAK tersedia)

File: `lab-14/simulate.py` — model: alamat = string, `msg.sender` dicatat
per panggilan, modifier = pemeriksaan `msg.sender == owner`, revert =
exception. Dana fiktif (angka di dict, bukan chain nyata). Kontrak Vault
persis dari codeExample L14 (ditambah saldo agar bisa diuji).
Output (`lab-14/simulate-output.txt`):

```
== RONDE 1: Vault lesson ==
  withdraw oleh attacker: REVERT (bukan owner) — benar
  emergencyWithdraw oleh attacker: OK — vault terkuras 40, sisa 60, attacker 40
  matriks Vault.withdraw oleh 0xOwner: OK
  matriks Vault.withdraw oleh 0xAttacker: REVERT (bukan owner)
  matriks Vault.emergencyWithdraw oleh 0xOwner: OK
  matriks Vault.emergencyWithdraw oleh 0xAttacker: OK
  FIXED emergencyWithdraw oleh attacker: REVERT — perbaikan bekerja
```

## Temuan

- **Satu fungsi yang lupa = seluruh vault terkuras.** `withdraw()` aman
  (revert untuk attacker), tapi `emergencyWithdraw()` — fungsi yang efeknya
  IDENTIK (memindahkan dana keluar) — terbuka untuk siapa pun. Attacker
  menguras 40 dari 100 tanpa pernah menjadi owner. Inilah "incomplete path":
  jalurnya tidak lengkap, bukan modifiernya yang rusak.
- **Matriks akses adalah alat deteksi yang diajarkan materi — dan bekerja:**
  2 fungsi × 2 pemanggil langsung menunjukkan baris yang janggal
  (`emergencyWithdraw` + attacker = OK). Tanpa matriks, reviewer membaca
  `withdraw` yang aman dan merasa kontrak sudah aman.
- **Perbaikan satu baris, dampak total:** menambahkan `onlyOwner` ke
  `emergencyWithdraw` membuat serangan yang sama revert. Tes regresi:
  owner tetap bisa menarik (OK), attacker revert.

## Kuis Space (ronde 1)

**Soal:** Apa yang dimaksud incomplete path dalam access control smart contract?
**Jawaban saya: opsi 2 (indeks 1)** — "Sebagian fungsi sensitif dilindungi
modifier, tetapi fungsi saudara yang melakukan hal serupa tidak dilindungi".
Cocok dengan kunci Space (quizAnswer=1). Opsi lain salah (tidak punya fungsi
withdraw / modifier kebanyakan / tidak bisa di-upgrade bukan definisinya).

## Kejujuran & batasan

- **Substitusi jujur:** forge/solc tidak tersedia → simulasi Python atas
  LOGIKA kontrak (modifier, revert, saldo). Bukan klaim menjalankan Foundry
  atau men-deploy kontrak. Pola kerentanan dan perbaikannya sama; yang tidak
  diuji adalah bytecode/EVM nyata.
- Tidak ada transaksi mainnet; semua angka fiktif di memori lokal.
