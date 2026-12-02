# L9 — Membaca Scope Program (Ronde 2) — 23 Nov 2026

**Jalur:** Fondasi & Aturan Main · **Topik #2** · **Lesson ID Space: 9**
**Sudut baru ronde 2:** semantik wildcard — tiga rumusan scope yang tampak
mirip tapi memberi izin yang berbeda. Latihan Space ronde 1 (tabel + 3 skenario
tolak) sudah dikerjakan; ronde ini menguji hipotesis tentang wildcard dengan
matriks, bukan menghafal.

## Hipotesis pra-registrasi (ditulis SEBELUM run)

1. Apex hanya IN di rumusan B dan C, bukan A.
2. Subdomain multi-level selalu OUT di ketiga rumusan.
3. Nama mirip (lookalike) selalu OUT.
4. Pencocokan case-insensitive (`API.CONTOH-LAB.COM` IN di A dan C).

## Lab

File: `lab-09/scope_r2.py` — tiga rumusan scope atas 9 aset yang sama:
A: `*.contoh-lab.com` saja · B: `contoh-lab.com` saja (apex) ·
C: `*.contoh-lab.com + contoh-lab.com`.

Output (`lab-09/scope-r2-output.txt`, ringkas):

```
aset                        A: *.contoh-lab.com   B: apex saja   C: wildcard+apex
contoh-lab.com              out                   IN-SCOPE       IN-SCOPE
api.contoh-lab.com          IN-SCOPE              out            IN-SCOPE
app.contoh-lab.com          IN-SCOPE              out            IN-SCOPE
deep.app.contoh-lab.com     out                   out            out
a.b.c.contoh-lab.com        out                   out            out
contoh-lab.com.evil.com     out                   out            out
contohlab.com               out                   out            out
api-contoh-lab.com          out                   out            out
API.CONTOH-LAB.COM          IN-SCOPE              out            IN-SCOPE

[OK ] hipotesis: apex hanya B,C
[OK ] hipotesis: multi-level selalu out
[OK ] hipotesis: lookalike selalu out
[OK ] hipotesis: case-insensitive
4/4 hipotesis cocok
```

## Temuan

- **Rumusan A saja adalah jebakan klasik:** hunter yang mengira `*.contoh-lab.com`
  mencakup `contoh-lab.com` (apex) akan menguji aset out-of-scope tanpa sadar.
  Rumusan C (wildcard + apex eksplisit) adalah yang paling aman ditulis program.
- **Multi-level tidak pernah tercakup wildcard satu level**, di rumusan mana
  pun — `deep.app.contoh-lab.com` OUT bahkan di C. Ini penting saat recon
  menemukan subdomain berlapis: jangan asumsikan tercakup.
- **Lookalike selalu OUT** — termasuk suffix attack `contoh-lab.com.evil.com`.
  Pencocokan harus pada domain penuh, bukan substring.
- **Case-insensitive terverifikasi** — DNS tidak peka huruf besar/kecil; checker
  yang peka huruf akan salah menolak aset in-scope.

## Kuis ronde 2 (buatan sendiri, segar — bukan soal Space)

**Soal:** Program mencantumkan `*.contoh-lab.com` sebagai satu-satunya aset
in-scope. Manakah yang BOLEH diuji?
1. `contoh-lab.com` (apex)
2. `app.contoh-lab.com`
3. `deep.app.contoh-lab.com`
4. `blog.contoh.com`

**Jawaban saya: opsi 2** — satu-satunya yang dicakup wildcard satu level.
Apex tidak tercakup wildcard (butuh pencantuman eksplisit), multi-level di
luar satu level, `blog.contoh.com` domain berbeda. Terbukti di matriks di atas.

## Kejujuran & batasan

- Semua aset fiktif (`contoh-lab`); tidak ada pengujian ke domain nyata.
- Semantik "satu level" mengikuti konvensi wildcard DNS/TLS yang umum; bila
  suatu program mendefinisikan wildcard secara berbeda, definisi program itu
  yang berlaku — selalu baca teks scope-nya, jangan andalkan kebiasaan.
