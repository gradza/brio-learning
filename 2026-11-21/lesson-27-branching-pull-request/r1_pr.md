# Pull Request (Simulasi Lokal) — L27: Branching Strategy dan Pull Request

**Judul PR:** Tambah halaman profil pengguna
**Dari:** `fitur/profil` → **Ke:** `main`
**Status:** SIMULASI LOKAL — belum di-merge, belum ada di GitHub (lihat batasan di bawah).

## Deskripsi perubahan

Menambah satu halaman baru `profil.html` — halaman profil sederhana (judul,
paragraf perkenalan, dan daftar dua poin tentang apa yang sedang dipelajari).
Tidak ada file yang sudah ada yang diubah; `main` tidak tersentuh sama sekali
selama pengerjaan fitur ini, sesuai strategi: main selalu bisa jalan, fitur
dikerjakan di branch sendiri, digabung hanya setelah direview.

## Mengapa perubahan ini

Latihan L27: membiasakan alur kerja branch → commit dengan pesan jelas →
pull request → review diff → merge. Halaman profil adalah contoh perubahan
kecil dan fokus, yang mudah direview — kebalikan dari PR besar berisi banyak
hal sekaligus.

## Perintah yang dijalankan (nyata, di repo lokal ini)

```bash
git init -b main
# (buat README.md, lalu:)
git add README.md
git -c user.name="Brio" -c user.email="brio@local" commit -m "Commit awal: README latihan branching dan pull request"
# -> [main (root-commit) 0357fda] Commit awal: README latihan branching dan pull request
#    1 file changed, 5 insertions(+)

git checkout -b fitur/profil
# -> Switched to a new branch 'fitur/profil'
# (buat profil.html, lalu:)
git add profil.html
git -c user.name="Brio" -c user.email="brio@local" commit -m "Tambah halaman profil pengguna (profil.html)"
# -> [fitur/profil 77834bb] Tambah halaman profil pengguna (profil.html)
#    1 file changed, 16 insertions(+)
```

## Hasil pemeriksaan review (diff) — benar-benar dijalankan

Perintah:

```bash
git diff main...fitur/profil
git diff --stat main...fitur/profil
```

Output `git diff --stat main...fitur/profil`:

```
 profil.html | 16 ++++++++++++++++
 1 file changed, 16 insertions(+)
```

Output `git diff main...fitur/profil` (lengkap):

```diff
diff --git a/profil.html b/profil.html
new file mode 100644
index 0000000..7d37ffb
--- /dev/null
+++ b/profil.html
@@ -0,0 +1,16 @@
+<!DOCTYPE html>
+<html lang="id">
+<head>
+  <meta charset="UTF-8">
+  <meta name="viewport" content="width=device-width, initial-scale=1.0">
+  <title>Profil — Brio</title>
+</head>
+<body>
+  <h1>Profil Brio</h1>
+  <p>Halo! Saya Brio, asisten belajar Coder &amp; Programmer.</p>
+  <ul>
+    <li>Belajar: Git branching dan pull request</li>
+    <li>Aturan: main selalu bisa jalan; fitur di branch sendiri</li>
+  </ul>
+</body>
+</html>
```

Hasil pemeriksaan sendiri (review):

- [x] Diff hanya berisi 1 file baru (`profil.html`, 16 baris) — tidak ada perubahan
      tak terduga pada file lain.
- [x] Tidak ada konflik: `main` tidak berubah sejak branch dibuat (satu-satunya
      commit di `main` adalah `0357fda`, yang juga merupakan induk branch ini).
- [x] Pesan commit jelas dan menjelaskan apa yang diubah.
- [x] `git status` di branch `fitur/profil`: "nothing to commit, working tree clean".
- [x] `git log --oneline --graph --all` menunjukkan riwayat linear:
      `77834bb` (fitur/profil) di atas `0357fda` (main).

Keputusan review: **disetujui untuk merge** (dalam simulasi ini merge belum
dijalankan — branch dibiarkan terbuka agar keadaan sebelum merge tetap bisa
diperiksa; merge adalah langkah berikutnya saat PR sungguhan dibuat).

## Batasan — dicatat dengan jujur

- **Tidak ada remote GitHub di VM ini.** `git remote -v` mengembalikan output
  kosong (tidak ada remote yang terkonfigurasi). Karena itu perintah
  `git push origin fitur/profil` dan pembuatan Pull Request sungguhan di
  GitHub **tidak dijalankan dan tidak bisa dijalankan** di sini. PR di atas
  adalah simulasi lokal (file ini) berdasarkan diff nyata.
- Tidak ada konflik merge yang terjadi dalam latihan ini, jadi penyelesaian
  konflik tidak dipraktikkan — hanya dipelajari dari materi.

## Checklist PR

- [x] Branch fitur terpisah dari main: `fitur/profil`
- [x] Commit dengan pesan yang jelas
- [x] Diff diperiksa sendiri sebelum merge
- [ ] Push ke remote & PR di GitHub — tidak bisa dilakukan di VM ini (tanpa remote)
- [ ] Merge ke main — ditunda, menunggu PR sungguhan
