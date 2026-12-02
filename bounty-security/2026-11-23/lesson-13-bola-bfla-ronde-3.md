# L13 — BOLA & BFLA di REST API (Ronde 3) — 23 Nov 2026

**Jalur:** API & Web Modern · **Topik #2** · **Lesson ID Space: 13**
**Sudut baru ronde 3:** (a) kebocoran lewat endpoint LIST (bukan objek
tunggal); (b) UUID yang tak tertebak TETAP butuh cek ownership — "tidak bisa
ditebak" bukan "tidak bisa diakses". Ini menutup rangkaian BOLA/BFLA dengan
dua kesalahpahaman paling umum.

## Lab

File yang sama: `lab-13/api_app.py` + `lab-13/exploit.py`.
Output (`lab-13/exploit-output.txt`):

```
== RONDE 3: kebocoran LIST + UUID tetap butuh cek ownership ==
alice GET /api/v1/orders?user_id=102 (LIST leak): 200 {"orders": [
  {"id": 302, "owner_id": 102, "item": "laptop", "total": 15000000},
  {"id": 303, "owner_id": 102, "item": "mouse", "total": 250000}]}
alice GET /api/v2/orders?user_id=102 (fixed: hanya milik sendiri): 200 {"orders": [
  {"id": 301, "owner_id": 101, "item": "buku", "total": 50000}]}
alice GET /api/v2/orders/<uuid-bob> (UUID tak tertebak TAPI tetap dicek): 403
  {"error": "forbidden — bukan pesananmu"}
bob GET /api/v2/orders/<uuid-miliknya> (pemilik sah): 200
  {"id": 302, "owner_id": 102, "item": "laptop", "total": 15000000}
```

(UUID pesanan bob = UUIDv5 dari `order-302`; dihitung lokal, bukan ditebak —
tujuannya menguji apakah server tetap memeriksa kepemilikan meski ID-nya
tidak berurutan.)

## Temuan

- **LIST adalah BOLA massal:** satu request `GET /api/v1/orders?user_id=102`
  membocorkan SEMUA pesanan bob sekaligus (2 objek + total harga). Hunter
  yang hanya menguji objek tunggal akan melaporkan 1 objek bocor, padahal
  endpoint list membocorkan semuanya. Perbaikan v2: parameter `user_id`
  diabaikan untuk non-admin; respons selalu milik pemegang token.
- **UUID bukan otorisasi (ulangan dari L4 Hari-1, kini di API):** UUID pesanan
  bob tidak berurutan dan tidak bisa ditebak — tapi server v2 TETAP memeriksa
  kepemilikan dan mengembalikan 403 untuk alice. Sebaliknya, bila server
  TIDAK memeriksa, UUID hanya menunda penemuan (bocor lewat list, log,
  referensi lain), bukan mencegah akses. Bukti: bob (pemilik sah) mendapat
  200 pada UUID yang sama — endpoint hidup, ceknya yang bekerja.
- **Tiga bentuk BOLA dalam satu API:** objek tunggal via URL (ronde 1), ID
  via body (ronde 2), list via query (ronde 3). Checklist pengujian BOLA yang
  lengkap harus mencakup ketiganya + semua metode (ronde 2).

## Kuis ronde 3 (buatan sendiri, segar)

**Soal:** ID pesanan memakai UUID yang tidak berurutan dan tidak bisa ditebak.
Apakah BOLA sudah tidak mungkin terjadi?
1. Ya — UUID yang tak tertebak sama dengan otorisasi
2. Tidak — UUID hanya menyembunyikan ID; server tetap harus memeriksa kepemilikan objek
3. Ya — selama UUID tidak pernah ditampilkan di halaman publik
4. Tidak — tetapi hanya bila penyerang bisa menebak UUID dalam 1 jam

**Jawaban saya: opsi 2** — terbukti di lab: UUID bob tetap 403 untuk alice
dan 200 untuk bob — yang melindungi adalah cek ownership, bukan
ketaktertebakan ID. (Pola yang sama dengan UUID di L4 Hari-1.)

## Kejujuran & batasan

- UUID dihitung lokal (UUIDv5 dari `order-302`) untuk keperluan pengujian —
  bukan hasil menebak.
- Semua token/akun/data fiktif, API lokal. Tidak ada pengujian ke API nyata.
