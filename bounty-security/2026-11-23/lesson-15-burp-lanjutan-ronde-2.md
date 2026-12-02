# L15 — Burp Lanjutan: Intruder, Decoder, Comparer (Ronde 2) — 23 Nov 2026

**Jalur:** Tools & Otomasi · **Topik #2** · **Lesson ID Space: 15**
**Sudut baru ronde 2:** membuktikan PERBEDAAN attack type lewat jumlah
request (bukan menghafal definisi) + Autorize-like: replay request admin
dengan sesi user biasa.

## Lab

File yang sama: `lab-15/burp_substitute.py`. Output
(`lab-15/burp-output.txt`):

```
== RONDE 2: Pitchfork vs Cluster bomb vs Battering ram + Autorize-like ==
  Pitchfork 3x3 -> 3 request (berpasangan); Cluster bomb 3x3 -> 9 (semua kombinasi); Battering ram -> 3
  Autorize-like: replay /admin sebagai alice (user) vs carol (admin)
    /admin?as=alice: 403
    /admin?as=carol: 200
```

**Daftar yang dipakai:** `["alice", "bob", "carol"]` ×
`["alice123", "salah", "carol123"]`.
- Pitchfork memasangkan berurutan: (alice, alice123), (bob, salah),
  (carol, carol123) → **3 request**. Cocok untuk credential stuffing
  (username+password yang berpasangan).
- Cluster bomb mengombinasikan semua: 3×3 = **9 request**. Cocok untuk
  mencari kombinasi yang tidak diketahui pasangannya — tapi biayanya
  kuadratik (10×10 = 100 request; 100×100 = 10.000 — mudah menjadi DoS
  bila tidak di-throttle).
- Battering ram memakai satu daftar di dua posisi sekaligus → **3 request**
  (satu nilai yang sama di kedua posisi, mis. token yang sama di header dan
  body).

**Autorize-like:** request `/admin` yang sama di-replay sebagai alice
(user) dan carol (admin). Hasil: alice 403, carol 200 — otorisasi BEKERJA.
Bila alice mendapat 200, itu temuan BFLA (bandingkan L13 ronde 1, di mana
replay yang sama memberi 200 untuk user biasa).

## Temuan

- **"Pemilihan attack type yang salah membuat hasil tidak valid" (materi) —
  terbukti dengan angka:** memakai Cluster bomb untuk pasangan kredensial
  yang sudah berpasangan membuang 6 request sia-sia (9 vs 3); memakai
  Pitchfork untuk kombinasi yang tidak berpasangan akan MELEWATKAN kombinasi
  yang benar. Jenis serangan dipilih dari STRUKTUR data, bukan dari kebiasaan.
- **Autorize-like adalah Intruder untuk otorisasi:** pola yang sama (replay
  request yang sama dengan sesi berbeda, bandingkan status) adalah cara
  sistematis menguji BOLA/BFLA di banyak endpoint — menggantikan pengujian
  manual satu-per-satu (L12/L13) dengan pengujian massal.

## Kuis ronde 2 (buatan sendiri, segar)

**Soal:** Dua daftar payload masing-masing 3 item. Berapa request yang
dikirim Pitchfork vs Cluster bomb?
1. Pitchfork 9, Cluster bomb 3
2. Pitchfork 3, Cluster bomb 9
3. Keduanya 6
4. Keduanya 3

**Jawaban saya: opsi 2** — terbukti di lab: Pitchfork 3 (berpasangan),
Cluster bomb 9 (semua kombinasi). Opsi 1 tertukar; opsi 3/4 salah hitung.

## Kejujuran & batasan

- Substitusi Python (Burp tidak terinstal) — lihat ronde 1. Autorize yang
  asli adalah ekstensi Burp; di sini perilakunya ditiru (replay + bandingkan
  status) dan dicatat sebagai "-like".
- Target lab lokal; total 20 request. Tidak ada pengujian ke target nyata.
