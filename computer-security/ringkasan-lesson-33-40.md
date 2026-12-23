# RINGKASAN — Computer Security lanjutan (run 2 dari 4) — Pelajaran 33–40

Set kronologis berikutnya: 26 Nov, id 33–40 (topik ke-5 tiap track).
Tidak ada set bertanggal 18 Des (generator berhenti 29 Nov, sama seperti run 1).

## Angka Space sebelum → sesudah (terverifikasi getdashboard)
- Selesai: 40/64 → **48/64** · Mahir: 40 → **48** · reviewsDue: 0 → 0
- XP: 7000 → **8400** · tiap track: 5/8 → 6/8 · level: Lanjut → Mahir

## Latihan nyata: 8/8 lulus
Folder `~/workspace/brio-belajar/2026-12-18-security-lanjutan/`,
uji ulang `python3 run_all.py` → `HASIL: 8/8 lulus` (percobaan pertama 7/8:
redaksi id 34 masih membocorkan awalan secret, diperbaiki lalu 8/8).
Tiap folder `main.py` (3 ronde assert) + `catatan.md`. Lab lokal/defensif saja.

| id | Topik | Bukti uji |
|---|---|---|
| 33 | HTTP untuk hunter | parser request/response mentah; audit Set-Cookie 4 kekurangan; rotasi anti-fixation + invalidasi logout server-side |
| 34 | OSINT kode | scanner secret lokal (placeholder disaring, riwayat lama tetap temuan), redaksi penuh, 5 dork ter-scope org; kredensial tidak pernah dipakai |
| 35 | SSTI | {{7*7}}→49, {{7*'7'}} bedakan Jinja2/Twig, template statis+escape menetralkan payload |
| 36 | OAuth/OIDC | redirect_uri allowlist eksak (4 variasi jahat lolos validator prefix, ditolak eksak), state anti-CSRF, PKCE, code sekali pakai |
| 37 | CORS & cache | refleksi Origin+credentials berbahaya, cache poisoning X-Forwarded-Host, deception /profil/x.css, perbaikan private/no-store |
| 38 | Oracle & flash loan | spot AMM 1.0→<0.02 oleh swap besar, pinjaman palsu 10x, TWAP/median/circuit breaker menahan |
| 39 | ffuf & wordlist | fixture lokal: filter status/ukuran, rem rate≤20/thread≤10/wordlist kecil ditegakkan sebelum request |
| 40 | PoC berkualitas | linter dampak/prasyarat/langkah eksak/diharapkan-vs-aktual, token asli tertangkap sampai diredaksi |

## Penandaan Space
`completelesson` id 33–40 (kuis benar), lalu `generatereviewround` +
`completereviewround` ronde 2 dan 3 untuk kedelapannya (review id 81–96,
semua kuis benar) → Mahir. Catatan jujur sama seperti run 1: latihan ronde
review Space menyarankan lab PortSwigger/Docker eksternal; yang dikerjakan
ekuivalen lokal defensif di `main.py` (3 ronde) + kuis review dari konsepnya
— tidak ada target eksternal disentuh.

## Sisa
16 topik: set 27 Nov (id 41–48), 29 Nov (id 57–64) — 2 run berikutnya
@ 8 topik, lalu cron dinonaktifkan.
