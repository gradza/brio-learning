# L12 — Privilege Escalation (Ronde 1) — 23 Nov 2026

**Jalur:** Web — Akses, Auth & Logika · **Topik #2** · **Lesson ID Space: 12**
**Materi Space:** eskalasi vertikal (user biasa → admin: panel admin,
endpoint admin, ubah `role`) vs horizontal (user A → data user B setingkat:
ganti identifier). Penyebab: cek otorisasi hilang atau hanya di UI.
Prasyarat pengujian: dua akun lab dengan peran berbeda / dua akun biasa.
Pencegahan: otorisasi server-side di setiap permintaan, deny by default.

## Lab

File: `lab-12/privesc_app.py` (server lokal port 18094; pengguna lab alice,
bob, carol-admin; sesi via cookie `user=` — BUKAN mekanisme produksi) +
`lab-12/exploit.py`. Output (`lab-12/exploit-output.txt`):

```
== RONDE 1: vertikal + horizontal ==
alice GET /vuln/admin (vertikal): 200 {"panel": "admin", "secret": "FLAG-LAB-VERTIKAL", "viewer": "alice"}
alice GET /vuln/profile?id=2 (horizontal, bob): 200 {"id": 2, "name": "bob", "role": "user", "email": "[EMAIL-REDACTED]", "saldo": 250}
alice GET /fixed/admin (kontrol): 403 {"error": "forbidden — butuh peran admin (server-side)"}
carol GET /fixed/admin (kontrol admin sah): 200 {"panel": "admin", "viewer": "carol"}
alice GET /fixed/profile?id=2 (kontrol): 403 {"error": "forbidden — bukan profilmu"}
alice GET /fixed/profile?id=1 (milik sendiri): 200 {"id": 1, ..., "saldo": 100}
```

## Temuan

- **Vertikal terbukti:** alice (user biasa) membaca panel admin + secret
  (`FLAG-LAB-VERTIKAL`) hanya dengan membuka URL — tanpa kredensial admin,
  tanpa trik. Endpoint tidak memeriksa peran sama sekali.
- **Horizontal terbukti:** alice membaca profil lengkap bob (email + saldo)
  hanya dengan mengganti `id=1` → `id=2`. Satu parameter, tanpa autentikasi
  tambahan.
- **Kontrol negatif membuktikan perbaikan bekerja, bukan lab mati:**
  `/fixed/*` menolak alice (403) TAPI tetap mengizinkan carol (200) dan
  alice untuk profilnya sendiri (200). Tanpa kontrol ini, 403 bisa berarti
  "endpoint rusak", bukan "otorisasi bekerja".
- **Dampak realistis:** vertikal = kendali penuh atas fungsi admin;
  horizontal = kebocoran data pengguna lain. Keduanya berasal dari SATU akar:
  tidak ada cek otorisasi server-side.

## Kuis Space (ronde 1)

**Soal:** Manakah contoh privilege escalation horizontal?
**Jawaban saya: opsi 2 (indeks 1)** — "User A membaca dan mengubah profil
User B yang setingkat dengannya". Cocok dengan kunci Space (quizAnswer=1).
Opsi 1 (user biasa menjadi admin) adalah VERTIKAL — justru pembeda yang
diuji soal ini.

## Kejujuran & batasan

- Semua akun lab milik sendiri; sesi cookie `user=` hanya untuk lab (tidak
  pernah dipakai sebagai pola produksi).
- Tidak ada pengujian ke situs nyata.
