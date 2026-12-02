# L12 — Privilege Escalation (Ronde 3) — 23 Nov 2026

**Jalur:** Web — Akses, Auth & Logika · **Topik #2** · **Lesson ID Space: 12**
**Sudut baru ronde 3:** peran yang disimpan di COOKIE vs peran di SESI
server-side — varian paling licik dari "client dipercaya". Ronde 1–2
membuktikan endpoint tanpa cek dan mass assignment; ronde ini membuktikan
bahwa sumber kebenaran peran HARUS di server.

## Lab

File yang sama: `lab-12/privesc_app.py` + `lab-12/exploit.py`.
Output (`lab-12/exploit-output.txt`):

```
== RONDE 3: cookie role vs server-side session ==
alice + cookie role=admin -> /cookie/admin-panel: 200 {"panel": "admin", "via": "cookie role=admin (TIDAK AMAN)"}
alice + cookie role=admin -> /session/admin-panel (fixed): 403 {"error": "forbidden — peran server-side kamu: user"}
carol -> /session/admin-panel (admin sah): 200 {"panel": "admin", "via": "server-side session"}
== selesai: semua klaim di atas terverifikasi via HTTP nyata ==
```

**Langkah reproduksi persis:** alice (user biasa) menambahkan cookie
`role=admin` ke requestnya sendiri — tanpa login ulang, tanpa kredensial
admin. Varian `/cookie/admin-panel` (percaya cookie) memberi 200 + panel
admin. Varian `/session/admin-panel` (peran dari `SESSION_ROLE` server-side,
cookie `role` diabaikan) memberi 403 dengan pesan yang menyebut peran
server-side alice: `user`. Carol (admin sah) tetap 200 di varian fixed.

## Temuan

- **Eskalasi vertikal dengan NOL kredensial dan NOL akun admin.** Prasyarat
  serangan turun dari "butuh akun" (ronde 1) menjadi "butuh kemampuan
  mengubah satu cookie" — ini pola yang sama dengan temuan L1 Hari-1 ronde 3
  (login yang tidak pernah diperiksa), tapi di sumbu peran.
- **Perbaikan yang benar bukan "enkripsi cookie":** cookie `role` yang
  dienkripsi/ditandatangani pun tetap pola yang rapuh bila server tidak
  memverifikasi terhadap sesi. Perbaikan di lab: peran diambil dari sesi
  server-side (`SESSION_ROLE`), cookie `role` diabaikan total.
- **Pesan error yang menyebut peran server-side membantu debugging TAPI**
  memberi informasi ke penyerang (mengonfirmasi peran saat ini) — di produksi,
  pesan 403 sebaiknya generik. Dicatat sebagai catatan, bukan celah lab.

## Kuis ronde 3 (buatan sendiri, segar)

**Soal:** Server menentukan peran pengguna dari cookie `role=admin` yang
dikirim browser. Apa risiko dan perbaikannya?
1. Tidak ada risiko — cookie hanya bisa diubah oleh server
2. Pengguna bisa mengubah cookie sendiri menjadi admin; peran harus diambil dari sesi server-side
3. Risikonya kecil — cookie tidak terlihat pengguna biasa
4. Perbaikannya adalah menyembunyikan nama cookie agar tidak ditebak

**Jawaban saya: opsi 2** — terbukti di lab: alice + `role=admin` = 200 di
panel admin; varian fixed yang memakai sesi server-side = 403. Opsi 4
adalah security by obscurity (sama gagalnya dengan menyembunyikan link di
ronde 2).

## Kejujuran & batasan

- Cookie `user=`/`role=` adalah mekanisme lab yang disengaja rapuh; tidak
  pernah disarankan sebagai pola produksi.
- Semua akun/data fiktif; tidak ada pengujian ke situs nyata.
