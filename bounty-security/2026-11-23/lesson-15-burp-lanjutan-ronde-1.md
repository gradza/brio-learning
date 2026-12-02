# L15 — Burp Lanjutan: Intruder, Decoder, Comparer (Ronde 1) — 23 Nov 2026

**Jalur:** Tools & Otomasi · **Topik #2** · **Lesson ID Space: 15**
**Materi Space:** Intruder (Sniper 1 posisi/1 daftar, Battering ram 1 daftar
di banyak posisi, Pitchfork daftar berpasangan, Cluster bomb semua kombinasi),
Decoder (Base64, URL, hex, hash, rantai transformasi), Comparer (bandingkan
dua request/respons kata demi kata), ekstensi (Logger++, Autorize, Param
Miner, Turbo Intruder). Hanya di lab / program yang mengizinkan; throttle
agar tidak menyerupai DoS.

## Lab: substitusi Python (Burp Suite TIDAK terinstal)

File: `lab-15/burp_substitute.py` — target lab lokal port 18096
(`/search`, `/login`, `/token`, `/jwt`, `/profile`, `/admin`) + kelas
`Intruder` (Sniper/Battering ram/Pitchfork/Cluster bomb) + Decoder rantai +
Comparer + log ala Logger++. Output (`lab-15/burp-output.txt`):

```
== RONDE 1: Sniper + Decoder + Comparer login ==
  Sniper: 5 payload -> 5 request; status: [200, 200, 200, 200, 200]
  panjang respons bervariasi dengan payload: [63, 85, 71, 66, 82]
  Decoder token: {'hex->b64': 'dXNlcj1hbGljZSUzQnJvbGUlM0R1c2VyJTNCZXhwPTIwMjYtMTItMDE=',
                  'b64->urlenc': 'user%3Dalice%3Brole%3Duser%3Bexp%3D2026-12-01',
                  'url->teks': 'user=alice;role=user;exp=2026-12-01'}
  Comparer login gagal vs berhasil: 9 kata berbeda
    -"Login
    -gagal.
    -Periksa
    -kembali
    -username
    -dan
    -password
    -Anda.
    -Sesi
    ...
```

## Temuan

- **Sniper terbukti mengirim tepat 5 request untuk 5 payload** (bukan
  tebakan): `test`, `<script>alert(1)</script>`, `' OR '1'='1`, `{{7*7}}`,
  `../../../../etc/passwd`. Panjang respons mengikuti panjang payload
  (63–85) — respons yang merefleksikan input adalah sinyal untuk pengujian
  lanjutan (bandingkan dengan L11: refleksi adalah prasyarat XSS).
- **Decoder rantai 3 langkah berhasil diurai penuh:** token hex → Base64 →
  URL-encoded → teks `user=alice;role=user;exp=2026-12-01`. Satu langkah
  yang salah urutan (mis. URL-decode sebelum Base64-decode) menghasilkan
  sampah — urutan transformasi adalah isi pelajarannya, bukan hasil akhirnya.
- **Comparer menemukan 9 kata berbeda antara login gagal vs berhasil** —
  termasuk frasa "Sesi Anda aktif" (berhasil) vs "Sesi Anda tidak dibuat"
  (gagal). Perbedaan kecil seperti ini adalah oracle: di pengujian nyata,
  perbedaan respons gagal vs berhasil adalah cara membedakan "password salah"
  dari "username tidak ada" (user enumeration) dan cara mendeteksi blind SQLi
  (bandingkan dengan L3/L7 Hari-1).

## Kuis Space (ronde 1)

**Soal:** Attack type Intruder mana yang memasangkan dua daftar payload
secara berurutan satu-satu?
**Jawaban saya: opsi 3 (indeks 2)** — "Pitchfork". Cocok dengan kunci Space
(quizAnswer=2). Sniper = 1 posisi/1 daftar; Battering ram = 1 daftar di
banyak posisi; Cluster bomb = semua kombinasi (dibuktikan jumlah requestnya
di ronde 2).

## Kejujuran & batasan

- **Burp Suite tidak terinstal** — semua fitur dibangun ulang di Python
  (Intruder/Decoder/Comparer/Logger++/Autorize-like) dengan perilaku yang
  setara untuk kasus lab, dicatat jujur sebagai substitusi. Bukan klaim
  memakai Burp.
- Target lab lokal (127.0.0.1:18096); 20 request total, throttle tidak
  relevan di localhost tapi dicatat sebagai praktik wajib di target nyata.
