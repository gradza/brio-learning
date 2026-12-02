# L12 — Privilege Escalation (Ronde 2) — 23 Nov 2026

**Jalur:** Web — Akses, Auth & Logika · **Topik #2** · **Lesson ID Space: 12**
**Sudut baru ronde 2:** (a) mass assignment — peran diubah lewat field `role`
di body request; (b) horizontal lewat pesanan, bukan profil; (c) UI yang
menyembunyikan menu admin TAPI endpoint tetap terbuka — bukti paling jelas
bahwa UI bukan pengamanan.

## Lab

File yang sama: `lab-12/privesc_app.py` + `lab-12/exploit.py`.
Output (`lab-12/exploit-output.txt`):

```
== RONDE 2: mass assignment + order horizontal + UI vs server ==
alice menu UI (link admin disembunyikan?): 200 {"menu": ["beranda", "profil"],
  "catatan": "link admin disembunyikan di UI untuk non-admin"}
...tapi /vuln/admin tetap 200 (UI bukan pengamanan): 200 {"panel": "admin", "secret": "FLAG-LAB-VERTIKAL", ...}
alice GET /vuln/orders?id=202 (pesanan bob): 200 {"id": 202, "owner": "bob", "item": "laptop"}
alice GET /fixed/orders?id=202: 403 {"error": "forbidden — bukan pesananmu"}
alice POST /vuln/api/profile {"role": "admin"}: 200 {"updated": {"id": 1, "name": "alice", "role": "admin", ...},
  "catatan": "role diambil dari body request"}
  -> peran alice di lab kini 'admin' (mass assignment). Reset manual: restart server.
bob POST /fixed/api/profile {"role": "admin"} (harus diabaikan): 200 {"updated": {"id": 2, "name": "bob", "role": "user", ...},
  "catatan": "role dari body DIABAIKAN"}
```

## Temuan

- **UI menyembunyikan, server tidak memeriksa.** Menu alice TIDAK menampilkan
  link admin — dari sudut pandang pengguna biasa, "admin tidak ada". Tapi
  endpoint `/vuln/admin` menjawab 200 untuk alice yang sama. Ini pola yang
  sama dengan L7 Hari-1 (cookie `role` mengubah tampilan tapi bukan hak) —
  bedanya di sini endpointnya memang terbuka, jadi ini eskalasi NYATA, bukan
  sekadar perubahan tampilan.
- **Mass assignment = vertikal tanpa perlu tahu endpoint admin.** Cukup
  mengirim field `role` di body update profil; server mempercayai body dari
  client. Peran alice berubah permanen di state lab (sampai restart) —
  dampaknya menetap, bukan sekali baca.
- **Horizontal tidak terbatas pada profil:** pesanan bob (`laptop`) bocor
  lewat `/vuln/orders?id=202` dengan pola yang sama persis seperti profil
  ronde 1. Satu pola celah, banyak endpoint — triager memeriksa SEMUA
  endpoint berparameter ID, bukan hanya yang pertama ditemukan.
- **Perbaikan bekerja di kedua sumbu:** `/fixed/*` mengabaikan `role` dari
  body (allowlist field `email` saja) dan memeriksa kepemilikan pesanan.

## Kuis ronde 2 (buatan sendiri, segar)

**Soal:** Aplikasi menyembunyikan link admin dari menu pengguna biasa, tetapi
endpoint `/admin` tidak memeriksa peran di server. Apakah aplikasi itu aman
dari privilege escalation vertikal?
1. Ya — pengguna biasa tidak bisa menemukan panel admin tanpa linknya
2. Tidak — menyembunyikan link hanya UI; siapa pun bisa memanggil endpoint langsung
3. Ya — selama URL admin tidak dibagikan ke siapa pun
4. Tidak — tetapi hanya bila penyerang tahu password admin

**Jawaban saya: opsi 2** — terbukti di lab: menu alice tanpa link admin,
tapi `GET /vuln/admin` = 200. Keamanan lewat kerahasiaan URL (security by
obscurity) bukan otorisasi.

## Kejujuran & batasan

- Mass assignment mengubah state lab (peran alice menjadi admin sampai
  server direstart) — dicatat sebagai efek yang disengaja dan lokal.
- Semua akun dan data fiktif; tidak ada pengujian ke situs nyata.
