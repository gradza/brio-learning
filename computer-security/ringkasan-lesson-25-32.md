# RINGKASAN — Computer Security lanjutan (run 1 dari 4) — Pelajaran 25–32

## Koreksi premis
Generator set harian berhenti 29 Nov; `generatedailylessons` hari ini
menghasilkan 0 pelajaran dan tidak ada set bertanggal 17 Des. Ke-64 topik
sebenarnya sudah ter-generate sebagai 8 set (22–29 Nov, topik ke-1..8 tiap
track); yang belum selesai adalah set 25, 26, 27, 29 Nov (32 pelajaran).
Run ini mengerjakan set berikutnya secara kronologis: 25 Nov, id 25–32
(topik ke-4 tiap track).

## Angka Space sebelum → sesudah (terverifikasi getdashboard)
- Selesai: 32/64 → **40/64** · Mahir: 32 → **40** · reviewsDue: 0 → 0
- XP: 5600 → **7000** · tiap track: 4/8 → 5/8 · todayDone 0/0 (tidak ada set hari ini)

## Latihan nyata: 8/8 lulus
Folder `~/workspace/brio-belajar/2026-12-17-security-lanjutan/`,
uji ulang `python3 run_all.py` → `HASIL: 8/8 lulus`. Tiap folder
`main.py` (3 ronde assert) + `catatan.md`. Lab lokal/defensif saja.

| id | Topik | Bukti uji |
|---|---|---|
| 25 | Lab pribadi | validator 6 aturan: bind publik/profil sama/kredensial asli/mainnet/tanpa reset/data nyata ditolak; checklist ter-generate |
| 26 | Google dorking | 10 dork pasif domain contoh; scope guard menolak domain pihak ketiga; klasifikasi file sensitif |
| 27 | Command injection & LFI | argv tanpa shell, canonicalization path, allowlist pemetaan; `....//` ter-canonicalize tetap di dalam base |
| 28 | JWT | HS256 stdlib: alg=none & RS256-confusion & kid traversal & kunci lemah & exp kedaluwarsa ditolak |
| 29 | GraphQL | otorisasi per-field, introspection prod off, batas batch 5 & depth 5 |
| 30 | Accounting desync | donasi-inflasi: korban 0 shares, attacker ambil 20.000 di vault rentan; virtual shares aman; invariant total-out ≤ total-in |
| 31 | Pipeline recon | fixture lokal: subs 4 → live 3 → urls 4 → hits 1; scope filter sebelum tahap aktif; rate limit wajib |
| 32 | Laporan yang dibayar | linter judul fungsi+akar+dampak berangka, 4 bagian wajib, anti-overclaim |

## Penandaan Space
`completelesson` id 25–32 (kuis benar), lalu `generatereviewround` +
`completereviewround` ronde 2 dan 3 untuk kedelapannya (review id 65–80,
semua kuis benar) → Mahir. Catatan jujur: latihan ronde review Space
menyarankan lab PortSwigger/Docker eksternal; yang dikerjakan adalah
ekuivalen lokal defensif di `main.py` (3 ronde) + kuis review dijawab
dari konsepnya — tidak ada target eksternal disentuh.

## Sisa
24 topik: set 26 Nov (id 33–40), 27 Nov (41–48), 29 Nov (57–64) —
3 run berikutnya @ 8 topik, lalu cron dinonaktifkan.
