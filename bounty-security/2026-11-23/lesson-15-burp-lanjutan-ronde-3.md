# L15 — Burp Lanjutan: Intruder, Decoder, Comparer (Ronde 3) — 23 Nov 2026

**Jalur:** Tools & Otomasi · **Topik #2** · **Lesson ID Space: 15**
**Sudut baru ronde 3:** (a) decode token mirip-JWT (base64url, 3 segmen);
(b) Comparer profil user vs admin — 8 kata berbeda yang menandai eskalasi;
(c) Logger++ — log lengkap 20 request + waktu.

## Lab

File yang sama: `lab-15/burp_substitute.py`. Output
(`lab-15/burp-output.txt`):

```
== RONDE 3: decode JWT-like + Comparer profil + Logger++ ==
  JWT-like decode: {'header': {'alg': 'HS256', 'typ': 'JWT'},
                    'payload': {'sub': 'alice', 'role': 'user', 'exp': 1796000000},
                    'signature': 'SIGNATURE-LAB'}
  Comparer profil user vs admin: 8 kata berbeda
    -"alice",
    +"carol",
    -"user",
    +"admin",
    -"[EMAIL-REDACTED]",
    +"[EMAIL-REDACTED]",
    -false}
    +true}
  Logger++: 20 request tercatat; total 28.2 ms; rata-rata 1.4 ms/req
    {'method': 'GET', 'path': '/search?q=test', 'status': 200, 'len': 63, 'ms': 4.8}
    {'method': 'GET', 'path': '/search?q=%3Cscript%3Ealert%281%29%3C/script%3E', 'status': 200, 'len': 85, 'ms': 1.9}
    ...
```

## Temuan

- **JWT-like terurai tanpa tool eksternal:** 3 segmen base64url —
  header (`HS256`), payload (`sub: alice, role: user, exp: 1796000000`),
  signature (`SIGNATURE-LAB`, tidak diverifikasi — token lab memang tidak
  ditandatangani). Decoder Burp melakukan hal yang sama: membaca struktur
  token sebelum memutuskan apakah `role` di dalamnya bisa diubah (bila
  signature tidak diverifikasi server, mengubah `role` → `admin` adalah
  eskalasi — pola yang sama dengan cookie `role` di L12 ronde 3).
- **Comparer profil: 8 kata berbeda, 4 di antaranya bermakna:** nama,
  peran (`user` → `admin`), email, dan `panel_admin: false → true`.
  Perbedaan `panel_admin` adalah penanda eskalasi yang dicari Comparer —
  tanpa Comparer, perbedaan satu boolean di tengah JSON mudah terlewat
  mata. Inilah guna Comparer di materi: "perbedaan kecil yang menandakan
  celah tidak terlewat".
- **Logger++ (20 request, 28,2 ms total, rata-rata 1,4 ms/req):** log lengkap
  dengan metode, path, status, panjang, dan waktu memungkinkan audit ulang
  SEMUA yang dikirim — termasuk membuktikan bahwa Intruder tidak mengirim
  request berlebih (Sniper 5, Pitchfork 3, Cluster 9, Ram 3 = 20). Di
  pengujian nyata, log seperti ini adalah bukti bahwa pengujian dilakukan
  dalam batas throttle dan scope.

## Kuis ronde 3 (buatan sendiri, segar)

**Soal:** Dua respons profil (user vs admin) dibandingkan dan ditemukan 8 kata
berbeda, termasuk `panel_admin: false` menjadi `true`. Alat Burp apa yang
menyorot perbedaan itu?
1. Intruder — karena ia mengirim banyak request
2. Decoder — karena ia membaca token
3. Comparer — karena ia membandingkan dua respons kata demi kata
4. Repeater — karena ia mengulang satu request

**Jawaban saya: opsi 3** — Comparer, terbukti di lab (8 kata berbeda,
termasuk `panel_admin`). Repeater hanya mengulang request; Intruder hanya
mengirim variasi; Decoder hanya mengubah format.

## Kejujuran & batasan

- Substitusi Python (Burp tidak terinstal) — lihat ronde 1. Token "JWT-like"
  adalah token lab (signature dummy, tidak diverifikasi) — bukan JWT
  produksi; tidak ada klaim memverifikasi signature.
- Target lab lokal; tidak ada pengujian ke target nyata.
