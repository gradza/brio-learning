# RINGKASAN — Computer Security lanjutan (run 3 dari 4) — Pelajaran 41–48

Set kronologis berikutnya: 27 Nov, id 41–48 (topik ke-7 tiap track).
Tidak ada set bertanggal 19 Des (generator berhenti 29 Nov, sama seperti run 1–2).

## Angka Space sebelum → sesudah (terverifikasi getdashboard)
- Selesai: 48/64 → **56/64** · Mahir: 48 → **56** · reviewsDue: 0 → 0
- XP: 8400 → **9800** · tiap track: 6/8 → 7/8 · level: Mahir

## Latihan nyata: 8/8 lulus
Folder `~/workspace/brio-belajar/2026-12-19-security-lanjutan/`,
uji ulang `python3 run_all.py` → `HASIL: 8/8 lulus` (percobaan pertama).
Tiap folder `main.py` (3 ronde assert) + `catatan.md`. Lab lokal/defensif saja,
tidak ada target eksternal disentuh.

| id | Topik | Bukti uji |
|---|---|---|
| 41 | Threat modeling | peta 9 entry point + trust boundary, prioritas dampak, out-of-scope tersingkir |
| 42 | Wayback & arsip | parse fixture CDX pasif, klasifikasi, ranking endpoint lama/cadangan |
| 43 | XXE | expand entitas internal/eksternal di simulasi dict lab; parser aman menolak DTD |
| 44 | CSRF & session | token per-sesi, SameSite, rotasi anti-fixation, invalidasi logout |
| 45 | File upload | 6 bypass ditolak; allowlist+magic bytes+nama acak luar webroot |
| 46 | Replay/ERC4626 | nonce+chain+kontrak+deadline; virtual shares anti-inflation; batas nol |
| 47 | Analisis statis | grep pola berbahaya, komentar dibuang, triase TP/FP/informasional |
| 48 | Cek duplikat | duplikat/varian/novel dari fixture disclosure + kueri spesifik |

## Penandaan Space
`completelesson` id 41–48 (kuis benar), lalu `generatereviewround` +
`completereviewround` ronde 2 dan 3 untuk kedelapannya (review id 97–112,
semua kuis benar) → Mahir. Catatan jujur sama seperti run 1–2: latihan ronde
review Space menyarankan lab PortSwigger/Docker/Foundry eksternal; yang
dikerjakan ekuivalen lokal defensif di `main.py` (3 ronde) + kuis review dari
konsepnya — Slither/Aderyn/Foundry tidak dijalankan, tidak ada target
eksternal disentuh.

## Sisa
8 topik: set 29 Nov (id 57–64) — 1 run berikutnya, lalu cron dinonaktifkan.
