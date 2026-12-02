# L11 — XSS Reflected & Stored (Ronde 2) — 23 Nov 2026

**Jalur:** Web — Injeksi & XSS · **Topik #2** · **Lesson ID Space: 11**
**Sudut baru ronde 2:** stored XSS — payload tidak lagi butuh korban mengklik
tautan; cukup korban (atau admin) membuka halaman yang menampilkan data
tersimpan. Ronde 1 membuktikan reflected 3 konteks; ronde ini membuktikan
mengapa stored berdampak lebih besar.

## Lab

File yang sama: `lab-11/xss_app.py` (`POST /board` menyimpan komentar,
`GET /board?as=<viewer>` menampilkannya) + `lab-11/verify_xss.js`.

Output (`lab-11/verify-output.txt`):

```
== RONDE 2: stored — komentar dieksekusi di tampilan admin ==
[EXECUTED] STORED di /board?as=admin -> __x=9
[EXECUTED] STORED di /board?as=alice (korban kedua juga kena) -> __x=9
```

**Langkah reproduksi persis:**
1. POST komentar `<script>window.__x=9</script>` ke `/board` (sebagai penyerang).
2. POST komentar biasa `komentar biasa dari alice` (kontrol: konten normal
   tetap tampil).
3. Buka `/board?as=admin` di jsdom → `__x=9` (payload dieksekusi di konteks
   admin — pengambilalihan sesi admin adalah dampak realistisnya).
4. Buka `/board?as=alice` → `__x=9` juga (SETIAP pengunjung halaman kena,
   bukan hanya admin).

## Temuan

- **Stored menghilangkan prasyarat "korban harus klik tautan".** Reflected
  butuh social engineering (tautan berbahaya); stored hanya butuh korban
  membuka halaman biasa. Inilah alasan triager menilai stored lebih tinggi
  (lihat juga L16: stored XSS 8.6–9.3 vs reflected yang butuh klik).
- **Satu payload, banyak korban:** komentar yang sama dieksekusi di dua
  tampilan berbeda (admin + pengguna biasa). Bukti dampak untuk laporan:
  tunjukkan eksekusi di akun KEDUA yang berbeda peran — bukan hanya di akun
  penyerang sendiri (itu self-XSS, lihat L8 Hari-1 dan L16 ronde 3).
- **Kontrol penting:** komentar biasa tetap tampil normal — membuktikan
  papan berfungsi dan yang dieksekusi memang payloadnya, bukan kerusakan
  halaman.

## Kuis ronde 2 (buatan sendiri, segar)

**Soal:** Komentar berisi `<script>` tersimpan di server dan dieksekusi saat
admin membuka halaman. Jenis XSS-nya dan mengapa dampaknya besar?
1. Reflected XSS — karena butuh admin mengklik tautan khusus
2. Stored XSS — karena dieksekusi otomatis untuk setiap pengunjung, termasuk admin, tanpa tautan khusus
3. DOM XSS — karena payload tidak pernah menyentuh server
4. Self-XSS — karena hanya penyerang sendiri yang terkena

**Jawaban saya: opsi 2** — payload tersimpan di server dan dieksekusi di
konteks korban yang berbeda (admin + alice), terbukti di lab. Opsi 4 salah
total: self-XSS justru TIDAK menyerang orang lain.

## Kejujuran & batasan

- Lab lokal + jsdom (lihat batasan jsdom di ronde 1). Pencegahan untuk
  stored: encoding saat MENAMPILKAN (bukan hanya saat menyimpan) — data
  tersimpan yang sama bisa ditampilkan di banyak konteks berbeda.
- Tidak ada pengujian ke situs nyata.
