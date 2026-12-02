# Bounty-Security Day-3 — L22 — Reentrancy: Single-Function, Cross-Function & Read-Only — Ronde 1 — 24 Nov 2026

**Status: PASS (Mahir)** — latihan dieksekusi sebagai file nyata di localhost/lab lokal, output di log yang dikutip. Substitusi dicatat jujur di bawah.

## Materi (Space)
- Reentrancy: kontrak memanggil eksternal (`call`) SEBELUM memperbarui state → penyerang memanggil balik (`receive()`) dan menarik berulang atas saldo yang belum dikurangi.
- Perbaikan: checks-effects-interactions (update state DULU, baru panggil eksternal) + `ReentrancyGuard` (nonReentrant).
- Cross-function: fungsi LAIN memanfaatkan state basi. Read-only: kontrak lain MEMBACA state basi di tengah eksekusi.

## Latihan Space (40 mnt) — kontrak + simulasi Python (tidak di-deploy)
- `Vault.sol`: `VaultVuln.withdraw` (call dulu, `balances=0` belakangan) vs `VaultFixed` (CEI + `nonReentrant`, state dulu).
- `simulate.py`, output `sim-r1.log`: attacker deposit 10 → total dibayar vault **60** (6×10), eth vault 110→50, `calls=6`. Vault korban (100) ikut terkuras 50. **PASS: curi > deposit.**

## Kuis Space (Ronde 1)
**Soal:** Ciri utama reentrancy cross-function?
**Jawaban benar:** "Fungsi lain memanfaatkan state yang belum diperbarui setelah pemanggilan eksternal." ✅
**Alasan:** persis yang disimulasikan Ronde 2 (`borrow()` memakai `balances` basi).

## Substitusi & koreksi (jujur)
- **Ethernaut/Foundry TIDAK dipakai** (`forge`/`solc` tidak terinstal; `which` kosong) → kontrak ditulis sebagai file Solidity + logika disimulasikan di Python. TIDAK ada deploy mainnet/testnet, TIDAK ada klaim menjalankan Foundry.
- **Koreksi:** draf pertama `simulate.py` menghitung curian dari return berantai dan menghasilkan angka salah (10, padahal eth vault berkurang 60). Diperbaiki: `total_paid_to_attacker` dilacak vault secara eksplisit; rerun PASS (60, 6 calls, eth 50).
