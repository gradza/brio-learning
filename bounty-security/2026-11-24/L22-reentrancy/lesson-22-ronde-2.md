# Bounty-Security Day-3 — L22 — Reentrancy: Single-Function, Cross-Function & Read-Only — Ronde 2 — 24 Nov 2026

**Status: PASS (Mahir)** — latihan dieksekusi sebagai file nyata di localhost/lab lokal, output di log yang dikutip. Substitusi dicatat jujur di bawah.

## Latihan BARU — cross-function + read-only
- `simulate_r2.py`, output `sim-r2.log` (setelah perbaikan draf):
  - `borrow(attacker,10)` LOLOS 2× karena `balances[attacker]` masih 10 (basi) selama `withdraw` berjalan.
  - Read-only view `get_balance_view` di tengah withdraw mengembalikan 10 (basi, seharusnya 0 setelah selesai).
  - Total dampak: `paid=30, borrowed=20` → 50; eth vault 110→80.
- **Koreksi draf:** versi pertama memakai `transfer()` yang mengurangi saldo di tengah reentrancy sehingga assert "saldo kurang" gagal di iterasi ke-2. Diganti model `borrow()` (cek saldo tanpa mengurangi) yang mereproduksi pola cross-function dengan benar; rerun PASS.

## Kuis BARU (buatan sendiri)
**Soal:** Kontrak A memanggil kontrak B, lalu B membaca `balances` A sebelum A selesai. B memakai nilai itu untuk memberi pinjaman. Ini jenis apa?
1. Single-function reentrancy
2. **Read-only reentrancy (state basi dibaca kontrak lain)** ✅
3. Bukan reentrancy, karena B tidak menarik dana
4. Integer overflow
**Jawaban: 2 — BENAR.** Alasan: read-only reentrancy = pembacaan state basi oleh pihak lain di tengah eksekusi (terbukti di `simulate_r2.py`: view mengembalikan 10 yang basi).
