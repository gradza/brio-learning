# RINGKASAN — Computer Security — Pelajaran 49–56 (review)

## Koreksi premis "0/8 hari ini"
Tidak ada set pelajaran bertanggal 16 Des 2026. Kurikulum 64 topik tuntas
diajarkan 29 Nov 2026; `todayDone=0, todayTotal=0`, ring UI menampilkan 0/8
karena fallback `total=8`. Delapan kartu yang tampil adalah antrean
"Waktunya Mengulang — Belum Mahir" (set 28 Nov 2026, id 49–56), semuanya
sudah selesai putaran 1/3 (kuis benar) tetapi belum mahir. Kewajiban nyata
hari ini = ronde pengulangan 2 dan 3 untuk kedelapannya sampai Mahir.
(Manager #105 membaca ring 0/8 sebagai kewajiban harian — itu salah baca UI.)

## Angka Space sebelum (terverifikasi artifact.inspect, read-only)
todayDone 0 / todayTotal 0 (ring tampil 0/8) · total selesai 32/64 ·
mahir 24 · reviewsDue 8 · XP 4800 · streak 0 · level Lanjut.

## Latihan nyata ronde 2+3: 8/8 lulus uji
Folder: `~/workspace/brio-belajar/2026-12-16-security/` —
uji ulang: `python3 run_all.py` → `HASIL: 8/8 lulus`.
Tiap folder: `main.py` (ronde 2 + ronde 3, assert) + `catatan.md`.

| id | Topik | Berkas | Bukti uji |
|---|---|---|---|
| 49 | CWE, CVE, CVSS | 49-cwe-cve-cvss/main.py | CVSS v3.1: 9.8 (S:U), 10.0 (S:C), 0.0, 7.8 cocok acuan; klasifikasi CWE; validasi CVE ID |
| 50 | Scoring Target | 50-scoring-target/main.py | filter keras mencoret skor 10.0 tanpa safe harbor & respons 45 hari; sensitivitas bobot membalik peringkat |
| 51 | NoSQL & LDAP Injection | 51-nosql-ldap-injection/main.py | `{"$ne":""}`/`$regex` bypass versi rentan, ditolak versi aman; LDAP escape RFC 4515 |
| 52 | SSRF | 52-ssrf/main.py | metadata 169.254.169.254, loopback, userinfo-trick, file/gopher ditolak; anti-rebinding pin IP; redirect divalidasi ulang |
| 53 | HTTP Request Smuggling | 53-request-smuggling/main.py | CL.TE, TE.CL, CL ganda, spasi-colon, TE \x0b, obs-fold ditolak; 2 request sah lolos |
| 54 | Proxy & Upgrade | 54-proxy-upgrade/main.py | collision slot 0 proxy naif vs EIP-1967 utuh; initializer tanpa guard diambil alih, dengan guard revert |
| 55 | Foundry | 55-foundry/main.py + Exploit.t.sol | simulasi reentrancy 1→11 ETH rentan, 1 ETH aman (CEI); .t.sol validasi struktur saja — forge/cast/solc TIDAK terinstal, tidak diklaim dikompilasi |
| 56 | Valid vs Invalid | 56-valid-vs-invalid/main.py | 1 VALID, 3 INVALID (self-XSS/missing-header/scope), 1 NEEDS-INFO; duplikat Jaccard ≥0.6 |

Semua lab lokal/defensif; tidak ada target eksternal disentuh.

## Angka Space sesudah: BELUM berubah — penandaan menunggu parent
`artifact.invoke_action` tidak tersedia di sesi subagen ini (sama seperti
sesi Coder pagi ini; hanya `list_actions`/`inspect`). app.db tidak disentuh.
Jangan klaim mahir sebelum action dijalankan + dashboard dicek ulang.

### Langkah parent untuk menuntaskan (per id 49–56, dua kali)
1. `generatereviewround {lessonId: <id>}` → ambil `reviewId` dari hasilnya.
2. `completereviewround {reviewId, quizCorrect: <sesuai kuis ronde itu>}`
   (jawaban konsep ada di tiap `catatan.md`).
3. Ulangi langkah 1–2 sekali lagi (ronde 3) → roundsDone=3 / Mahir.
4. Verifikasi `getdashboard`: harapan mahir 24→32, reviewsDue 8→0,
   XP 4800→5600 bila 16 kuis benar (16 × (25+25)), total selesai tetap 32/64,
   todayDone tetap 0/0 (tidak ada set hari ini). Laporkan angka hasil
   verifikasi itu, bukan harapan ini.

## Yang masih tertunggak sesudah ini
- Penandaan 16 ronde review di atas (parent).
- Sesudah mahir 32/32 selesai: 32 topik kurikulum belum pernah diajarkan
  sebagai set harian (64−32) — generator berhenti 29 Nov; perlu keputusan
  Melatix apakah kurikulum dilanjutkan/dibangun ulang, bukan diam-diam.
- Ring UI 0/8 saat kurikulum tuntas menyesatkan Manager; perbaikan tampilan
  butuh izin edit Space tersendiri.
