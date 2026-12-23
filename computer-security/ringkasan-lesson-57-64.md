# RINGKASAN — Computer Security lanjutan (run 4 dari 4, TERAKHIR) — Pelajaran 57–64

Set kronologis terakhir: 29 Nov, id 57–64 (topik ke-8 tiap track).
Tidak ada set bertanggal 20 Des (generator berhenti 29 Nov, sama seperti run 1–3).

## Angka Space sebelum → sesudah (terverifikasi getdashboard)
- Selesai: 56/64 → **64/64** · Mahir: 56 → **64** · reviewsDue: 0 → 0
- XP: 9800 → **11200** · tiap track: 7/8 → **8/8** · level: Mahir → **Expert (100%)**
- Riwayat 8 set (22–29 Nov): semua 8/8. Kurikulum Computer Security TUNTAS.

## Latihan nyata: 8/8 lulus
Folder `~/workspace/brio-belajar/2026-12-20-security-lanjutan/`,
uji ulang `python3 run_all.py` → `HASIL: 8/8 lulus` (percobaan pertama).
Tiap folder `main.py` (3 ronde assert) + `catatan.md`. Lab lokal/defensif saja,
tidak ada target eksternal disentuh.

| id | Topik | Bukti uji |
|---|---|---|
| 57 | Etika disclosure | state machine lapor→izin→publikasi, eskalasi platform bertenggat, linter anti-pemerasan |
| 58 | Recon → peta serangan | skor paparan+data×2+logika 5 aset in-scope, 2 out-of-scope tersingkir total |
| 59 | Insecure deserialization | simulasi gadget chain dict; JSON+skema+HMAC menolak utak-atik role & field kelas |
| 60 | Business logic & race | kupon diskon ganda di check-then-act; klaim atomik+idempotency+validasi server menahan |
| 61 | WebSocket/CSWSH | Origin+token menolak CSWSH, otorisasi per pesan menolak channel orang lain |
| 62 | Aturan Immunefi | severity=dampak, mainnet terlarang mutlak, PoC fork/testnet in-scope saja |
| 63 | Otomasi bertanggung jawab | scope checker eksak+wildcard menolak pihak ketiga, token bucket+jeda pipeline |
| 64 | Rasio validitas | 7/10=70% sehat, diagnosis per jenis penolakan, linter follow-up sopan berjeda |

## Penandaan Space
`completelesson` id 57–64 (kuis benar), lalu `generatereviewround` +
`completereviewround` ronde 2 dan 3 untuk kedelapannya (review id 113–128,
semua kuis benar) → Mahir. Catatan jujur sama seperti run 1–3: latihan ronde
review Space menyarankan lab PortSwigger/DVWS/Foundry eksternal; yang
dikerjakan ekuivalen lokal defensif di `main.py` (3 ronde) + kuis review dari
konsepnya — tidak ada lab eksternal/target nyata disentuh.

## Selesai
32 topik lanjutan (run 17–20 Des) tuntas: 32/64 → 64/64 selesai+mahir.
Cron `security-curriculum-continue-daily` dinonaktifkan sesuai instruksi.
Topik pendalaman opsional tersedia di dashboard Space (2–3 per track) bila
Melatix ingin lanjut di luar kurikulum inti.
