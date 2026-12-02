# L13 — BOLA & BFLA di REST API (Ronde 1) — 23 Nov 2026

**Jalur:** API & Web Modern · **Topik #2** · **Lesson ID Space: 13**
**Materi Space:** BOLA = otorisasi per-OBJEK hilang (ganti ID di URL/body →
akses objek orang lain); BFLA = otorisasi per-FUNGSI hilang (user biasa
memanggil endpoint admin). Keduanya berakar pada "token = sudah berhak".
Token hanya membuktikan SIAPA pengguna, bukan APA yang boleh ia lakukan.
Pencegahan: otorisasi per-objek + per-fungsi di setiap endpoint, deny by
default, middleware terpusat.

## Lab

File: `lab-13/api_app.py` (API lokal port 18095; token lab
`token-alice`/`token-bob`/`token-admin`; v1 rentan, v2 diperbaiki) +
`lab-13/exploit.py`. Output (`lab-13/exploit-output.txt`):

```
== RONDE 1: BOLA + BFLA ==
alice GET /api/v1/users/102 (BOLA): 200 {"id": 102, "name": "bob", "email": "[EMAIL-REDACTED]", "role": "user"}
alice GET /api/v2/users/102 (fixed): 403 {"error": "forbidden — bukan objekmu"}
admin GET /api/v2/users/102 (admin sah): 200 {"id": 102, ...}
alice POST /api/v1/admin/users/101/promote (BFLA): 200 {"promoted": 101, "by": "alice", "catatan": "v1 BFLA: peran tidak dicek"}
alice POST /api/v2/admin/users/101/promote (fixed): 403 {"error": "forbidden — fungsi admin"}
tanpa token GET /api/v1/users/102: 401 {"error": "unauthorized — token tidak valid"}
```

## Temuan

- **BOLA terbukti dengan satu ganti ID:** alice (token valid, user biasa)
  membaca profil lengkap bob (`[EMAIL-REDACTED]`) lewat `GET /api/v1/users/102`.
  Autentikasi BERHASIL (401 hanya bila tanpa token) — yang hilang adalah
  otorisasi. Ini pembeda yang harus ditulis di laporan: "autentikasi OK,
  otorisasi tidak ada".
- **BFLA terbukti dengan satu POST:** alice mempromosikan DIRINYA SENDIRI
  menjadi admin (`promoted: 101, by: alice`) — fungsi admin dieksekusi oleh
  token user biasa. Dampaknya permanen di state lab (peran alice di `USERS`
  berubah; tokennya sendiri tidak berubah — peran token tetap `user`, yang
  menegaskan token ≠ otorisasi).
- **Kontrol negatif lengkap:** v2 menolak alice (403) tapi mengizinkan admin
  (200); tanpa token = 401 (bukan 403) — membuktikan lapisan autentikasi dan
  otorisasi bekerja terpisah dan keduanya diuji.

## Kuis Space (ronde 1)

**Soal:** Apa perbedaan utama antara BOLA dan BFLA di REST API?
**Jawaban saya: opsi 1 (indeks 0)** — "BOLA menyerang objek tertentu, BFLA
menyerang fungsi yang seharusnya dibatasi perannya". Cocok dengan kunci
Space (quizAnswer=0). Opsi lain salah: BOLA/BFLA tidak terbatas pada
GraphQL/SOAP, tidak sama persis, dan tidak menyerang password/token.

## Kejujuran & batasan

- Semua token/akun/data fiktif, API lokal (127.0.0.1:18095). Tidak ada
  pengujian ke API nyata.
- Catatan urutan: exploit DELETE di ronde 2 menghapus user 102 dari state —
  karena itu dijalankan TERAKHIR (lihat ronde 2).
