# L13 — BOLA & BFLA di REST API (Ronde 2) — 23 Nov 2026

**Jalur:** API & Web Modern · **Topik #2** · **Lesson ID Space: 13**
**Sudut baru ronde 2:** (a) asimetri METODE — GET sudah aman belum tentu
DELETE aman; (b) BOLA via ID di BODY, bukan di URL. Ronde 1 membuktikan
BOLA/BFLA dasar; ronde ini membuktikan bahwa satu endpoint yang aman tidak
menjamin endpoint lain aman.

## Lab

File yang sama: `lab-13/api_app.py` + `lab-13/exploit.py`.
Output (`lab-13/exploit-output.txt`):

```
== RONDE 2: asimetri metode + BOLA via body ==
alice GET /api/v2/users/102 (aman): 403 {"error": "forbidden — bukan objekmu"}
alice POST /api/v1/orders {"user_id": 102} (BOLA body): 200 {"orders": [
  {"id": 302, "owner_id": 102, "item": "laptop", "total": 15000000},
  {"id": 303, "owner_id": 102, "item": "mouse", "total": 250000}],
  "catatan": "v1: user_id body dipercaya"}
alice POST /api/v2/orders {"user_id": 102} (fixed): 200 {"orders": [
  {"id": 301, "owner_id": 101, "item": "buku", "total": 50000}],
  "catatan": "v2: user_id body DIABAIKAN"}
alice DELETE /api/v1/users/102 (asimetri: GET v2 aman, DELETE v1 rentan): 200
  {"deleted": 102, "catatan": "v1 DELETE tanpa cek ownership"}
alice GET /api/v1/users/102 pasca-delete (404): 404 {"error": "not found"}
```

## Temuan

- **Asimetri metode adalah celah nyata:** `GET /api/v2/users/102` sudah 403
  untuk alice — tapi `DELETE /api/v1/users/102` (varian yang lupa diperbaiki)
  tetap 200 dan MENGHAPUS bob dari state. Pelajaran materi terbukti:
  "endpoint GET yang aman belum tentu aman untuk metode tulis". Pengujian
  otorisasi harus mengulang SETIAP metode (GET/PUT/POST/DELETE) di SETIAP
  endpoint — bukan sekali per resource.
- **BOLA tidak hanya di URL:** `POST /api/v1/orders {"user_id": 102}`
  membocorkan pesanan bob (laptop Rp15.000.000 + mouse) lewat ID di body.
  Hunter yang hanya menguji ID di URL akan melewatkan ini. Perbaikan v2:
  `user_id` dari body DIABAIKAN dan selalu dipakai ID dari token.
- **DELETE adalah destruktif dan permanen di state lab** — karena itu
  dijalankan terakhir dalam urutan exploit dan didokumentasikan. Di program
  nyata, pengujian DELETE hanya pada objek lab milik sendiri (sesuai aturan:
  buktikan perubahan pada akun lab kedua yang dibuat sendiri).

## Kuis ronde 2 (buatan sendiri, segar)

**Soal:** `GET /api/v2/users/102` sudah mengembalikan 403 untuk alice, tetapi
`DELETE /api/v1/users/102` masih mengembalikan 200 dan menghapus bob. Apa
kesimpulannya?
1. API sudah aman — GET adalah satu-satunya metode yang penting
2. Otorisasi harus dicek per metode; satu endpoint/metode yang aman tidak menjamin metode lain aman
3. DELETE tidak perlu dicek karena jarang dipakai penyerang
4. Masalahnya hanya di versi API (v1 vs v2), bukan di metode

**Jawaban saya: opsi 2** — terbukti di lab: GET 403 + DELETE 200 pada objek
yang sama. Opsi 4 keliru: v1 vs v2 di sini hanya penanda varian rentan vs
diperbaiki; intinya adalah cek otorisasi yang tertinggal di satu metode.

## Kejujuran & batasan

- DELETE dijalankan terakhir dan menghapus user 102 dari state server lab
  (efek lokal, disengaja, didokumentasikan). Server direstart untuk run
  berikutnya.
- Semua token/akun/data fiktif, API lokal. Tidak ada pengujian ke API nyata.
