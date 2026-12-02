# Bounty-Security Day-3 — L22 — Reentrancy: Single-Function, Cross-Function & Read-Only — Ronde 3 — 24 Nov 2026

**Status: PASS (Mahir)** — latihan dieksekusi sebagai file nyata di localhost/lab lokal, output di log yang dikutip. Substitusi dicatat jujur di bawah.

## Latihan BARU — fixed membuktikan serangan gagal
- `simulate_r3.py`, output `sim-r3.log`: `VaultFixed` (CEI: `balances=0` dulu + `locked=True`) → re-enter DITOLAK (`ReentrancyGuard: reentrant call`); attacker hanya dapat **10** (= deposit), eth vault 110→100 (hanya deposit attacker yang keluar), 1 re-enter attempt.
- Perbandingan: vuln 60 dicuri vs fixed 10 (tidak ada kelebihan). CEI saja sudah cukup di sini (state nol sebelum call); guard adalah lapisan kedua bila ada beberapa fungsi yang berbagi state.

## Kuis BARU (buatan sendiri)
**Soal:** Urutan yang benar menurut checks-effects-interactions (CEI) adalah…
1. Panggil eksternal → cek saldo → update state
2. **Cek saldo → update state → panggil eksternal** ✅
3. Update state → panggil eksternal → cek saldo
4. Panggil eksternal → update state → cek saldo
**Jawaban: 2 — BENAR.** Alasan: terbukti Ronde 3 — state nol SEBELUM call membuat re-enter melihat saldo 0; urutan terbalik (Ronde 1) memungkinkan 6× penarikan.
