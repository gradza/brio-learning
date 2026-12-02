# Pull Request (Simulasi Lokal) — L27 Putaran 2: Branching Strategy dan Pull Request

**Judul PR:** Tambah halaman notifikasi pengguna
**Dari:** `fitur/notifikasi` → **Ke:** `main`
**Status:** MERGED (lokal) — branch sudah dihapus setelah merge. PR sungguhan di
GitHub tidak dibuat (lihat batasan di bawah).

## Deskripsi perubahan

### Tujuan perubahan
Menambah halaman notifikasi sederhana (`notifikasi.html`) yang menampilkan
daftar notifikasi terbaru pengguna — berbeda dari Putaran 1 yang menambah
halaman profil. Halaman ini berisi satu notifikasi selamat datang dan satu
pemberitahuan pelajaran baru, dengan notifikasi terbaru ditandai class
`notif-baru`. Dokumentasi singkat fitur ini ditambahkan ke `README.md`.

### File yang diubah
- `notifikasi.html` (baru, 23 baris) — halaman daftar notifikasi.
- `README.md` (+7 baris) — bagian "Fitur notifikasi" dengan deskripsi dan
  cara menguji.

### Cara mengujinya
1. Pastikan berada di `main` setelah merge, lalu buka `notifikasi.html` di
   browser — daftar dua notifikasi harus tampil, yang terbaru berlatar biru muda.
2. `git log --oneline --graph --all` — riwayat menunjukkan merge commit
   `49e5586` dan branch `fitur/notifikasi` sudah tidak ada.
3. Periksa tidak ada marker konflik (`<<<<<<<`) tersisa di `README.md`.

## Perintah yang dijalankan (nyata, di repo lokal ini)

```bash
git checkout main
git pull
# -> "There is no tracking information for the current branch."
#    pull GAGAL: tidak ada remote (lihat batasan). main tetap di 0357fda.

git checkout -b fitur/notifikasi
git add notifikasi.html README.md
git -c user.name="Brio" -c user.email="brio@local" commit -m "Tambah halaman notifikasi dan dokumentasinya di README"
# -> [fitur/notifikasi e0a32a0] 2 files changed, 32 insertions(+)

git push origin fitur/notifikasi
# -> fatal: 'origin' does not appear to be a git repository (exit 128).
#    Push TIDAK bisa dilakukan — tidak ada remote. PR disimulasikan di file ini.

# --- Self-review pada diff (tab "Files changed" versi lokal) ---
git diff main...fitur/notifikasi
git diff --stat main...fitur/notifikasi
# -> README.md 7 +++++++, notifikasi.html 25 +++++++++++++++++++++++++
```

## Hasil self-review — kekurangan yang ditemukan dan diperbaiki

Saat memeriksa diff sendiri, ditemukan **dua** kekurangan (melebihi syarat
minimal satu):

1. **Typo pada judul:** `<h1>Notifikas Terbaru</h1>` — huruf "i" hilang,
   seharusnya "Notifikasi".
2. **Kode tidak terpakai:** class CSS `.lencana-lama` didefinisikan di
   `<style>` tetapi tidak pernah dipakai oleh elemen mana pun di halaman.

Keduanya diperbaiki di branch yang sama, tanpa membuat PR baru:

```bash
git add notifikasi.html
git -c user.name="Brio" -c user.email="brio@local" commit -m "perbaiki: betulkan typo judul 'Notifikas' menjadi 'Notifikasi' dan hapus class CSS .lencana-lama yang tidak terpakai"
# -> [fitur/notifikasi 2d6e99a] 1 file changed, 1 insertion(+), 3 deletions(-)
# Verifikasi: grep "lencana-lama" -> 0 hasil; grep "Notifikasi Terbaru" -> baris 13.
```

Karena tidak ada remote, perbaikan ini tidak bisa di-push; di alur GitHub
yang sebenarnya, commit `2d6e99a` inilah yang otomatis memperbarui PR yang
sama (tidak perlu PR baru) — persis seperti yang diminta latihan.

## Pembaruan branch dengan main terbaru + penyelesaian konflik

Selama fitur dikerjakan, `main` maju satu commit (simulasi rekan tim yang
menggabungkan pekerjaannya): commit `8b52776` "Tambah catatan tim di README"
menambahkan bagian "Catatan tim" di akhir `README.md` — tepat di tempat
yang sama dengan bagian "Fitur notifikasi" dari branch ini. Maka:

```bash
git checkout main
git fetch   # exit 0, tanpa output — tidak ada remote, tidak ada yang diambil
# (di main, buat commit 8b52776 sebagai simulasi perubahan rekan tim)

git checkout fitur/notifikasi
git merge main
# -> pertama GAGAL (exit 128): "Committer identity unknown" — merge commit
#    butuh identitas committer; perintah merge sebelumnya tanpa -c tidak
#    menyertakannya. Diulang dengan -c user.name="Brio" -c user.email="brio@local":
# -> Auto-merging README.md
#    CONFLICT (content): Merge conflict in README.md
#    Automatic merge failed; fix conflicts and then commit the result.

# Isi konflik: kedua sisi menambahkan bagian berbeda setelah baris yang sama
# ("...diajukan sebagai Pull Request."):
#   HEAD (branch):  bagian "Fitur notifikasi"
#   main:           bagian "Catatan tim"
```

**Penyelesaian konflik:** kedua bagian dipertahankan — bagian "Fitur
notifikasi" tetap di atas, bagian "Catatan tim" tetap di bawahnya, karena
keduanya berisi informasi yang berbeda dan sama-sama benar. Marker konflik
(`<<<<<<<`, `=======`, `>>>>>>>`) dihapus seluruhnya (grep: 0 marker tersisa),
lalu:

```bash
git add README.md
git -c user.name="Brio" -c user.email="brio@local" commit -m "Gabung main terbaru ke fitur/notifikasi; selesaikan konflik README dengan mempertahankan bagian notifikasi dan catatan tim"
# -> [fitur/notifikasi 49e5586] merge commit
```

## Merge PR dan hapus branch

Setelah semua perubahan diperiksa (HTML ter-parse tanpa tag tak tertutup,
tidak ada marker konflik, diff akhir bersih):

```bash
python3 -c "...html.parser..."   # tag tak tertutup: []
git checkout main
git merge fitur/notifikasi -m "Merge pull request: Tambah halaman notifikasi"
# -> Updating 8b52776..49e5586, Fast-forward (pesan -m diabaikan karena fast-forward)
#    README.md 7 +++++++, notifikasi.html 23 +++++++++++++++++++++++
git branch -d fitur/notifikasi
# -> Deleted branch fitur/notifikasi (was 49e5586).
git branch -a   # tinggal fitur/profil (Putaran 1, belum di-merge) dan main
git status      # On branch main, working tree clean (kecuali NOTES.md & r1_pr.md
                # yang memang tidak di-track, sama seperti Putaran 1)
```

## Diff akhir PR (main sebelum merge `8b52776` → `49e5586`)

```diff
diff --git a/README.md b/README.md
index a5e0e4f..a3329d8 100644
--- a/README.md
+++ b/README.md
@@ -4,5 +4,12 @@
  Branch `main` selalu dalam keadaan bisa jalan.
  Fitur baru dikerjakan di branch terpisah, lalu diajukan sebagai Pull Request.
 
+## Fitur notifikasi (branch `fitur/notifikasi`, L27 Putaran 2)
+
+Halaman `notifikasi.html` menampilkan daftar notifikasi terbaru pengguna:
+satu notifikasi selamat datang dan satu pemberitahuan pelajaran baru.
+Notifikasi terbaru ditandai dengan class `notif-baru`.
+Cara menguji: buka `notifikasi.html` di browser dan periksa daftarnya muncul.
+
 ## Catatan tim
 PR profil (branch `fitur/profil`) sudah direview tim dan siap digabung ke main.
diff --git a/notifikasi.html b/notifikasi.html
new file mode 100644
index 0000000..fbf95eb
--- /dev/null
+++ b/notifikasi.html
@@ -0,0 +1,23 @@
+<!DOCTYPE html>
+<html lang="id">
+<head>
+  <meta charset="UTF-8">
+  <meta name="viewport" content="width=device-width, initial-scale=1.0">
+  <title>Notifikasi — Brio</title>
+  <style>
+    .notif { border: 1px solid #ccc; padding: 8px; margin: 8px 0; }
+    .notif-baru { background: #eef6ff; }
+  </style>
+</head>
+<body>
+  <h1>Notifikasi Terbaru</h1>
+  <p>Daftar notifikasi terbaru untuk pengguna.</p>
+  <div class="notif notif-baru">
+    <strong>Selamat datang!</strong> — Akunmu berhasil dibuat.
+  </div>
+  <div class="notif">
+    <strong>Pelajaran baru</strong> — L27 tentang branching dan pull request sudah tersedia.
+  </div>
+  <p><a href="profil.html">Kembali ke profil</a></p>
+</body>
+</html>
```

`git diff --stat 8b52776..49e5586`: 2 files changed, 30 insertions(+).

## Catatan singkat (yang diminta latihan)

- **Yang diperbaiki setelah review:** typo judul "Notifikas" → "Notifikasi",
  dan class CSS `.lencana-lama` yang tidak terpakai dihapus. Perbaikan
  dilakukan di branch yang sama (`fitur/notifikasi`), commit `2d6e99a`
  berawalan `perbaiki:`, sehingga di GitHub PR yang sama otomatis diperbarui.
- **Bagaimana pembaruan branch diselesaikan:** `git fetch` lalu
  `git merge main` ke branch memicu konflik nyata di `README.md` karena
  `main` (commit `8b52776`) dan branch sama-sama menambahkan bagian baru di
  akhir file. Konflik diselesaikan dengan mempertahankan kedua bagian
  (keduanya benar dan tidak bertentangan isinya), menghapus semua marker
  konflik, lalu commit merge `49e5586`. Setelah itu PR di-merge ke `main`
  (fast-forward) dan branch dihapus.

## Batasan — dicatat dengan jujur

- **Tidak ada remote GitHub di VM ini** (`git remote -v` kosong):
  `git pull` gagal (tidak ada tracking), `git push origin fitur/notifikasi`
  gagal (exit 128, fatal: 'origin' does not appear to be a git repository),
  dan `git fetch` tidak mengambil apa pun. Jadi push dan PR sungguhan di
  GitHub **tidak dijalankan dan tidak bisa dijalankan**; PR ini adalah
  simulasi lokal berdasarkan diff nyata. Merge ke `main` dan hapus branch
  dilakukan secara lokal — itu yang benar-benar terjadi.
- Commit `8b52776` di `main` ("Catatan tim") adalah simulasi perubahan rekan
  tim, dibuat sendiri di repo lokal ini agar langkah "perbarui branch dengan
  main terbaru" benar-benar menguji merge dan konflik, bukan sekadar
  "Already up to date".
- Merge pertama ke branch sempat gagal (exit 128) karena identitas committer
  belum disetel untuk merge commit; diulang dengan `-c user.name="Brio"
  -c user.email="brio@local"` (identitas lokal, sama seperti Putaran 1).
- Branch `fitur/profil` dari Putaran 1 tetap ada dan belum di-merge — bukan
  bagian dari latihan Putaran 2 ini.
- `NOTES.md` dan `r1_pr.md` tetap tidak di-track di repo (sama seperti
  Putaran 1); hanya file latihan (`notifikasi.html`, `README.md`) yang
  di-commit.

## Checklist PR

- [x] Branch fitur terpisah dari main: `fitur/notifikasi`
- [x] Commit dengan pesan yang jelas dan deskriptif
- [x] Self-review pada diff, temukan 2 kekurangan
- [x] Perbaikan di branch yang sama, commit berawalan `perbaiki:`
- [x] Branch diperbarui dengan main terbaru, konflik diselesaikan
- [x] Merge ke main setelah semua perubahan diperiksa
- [x] Branch dihapus setelah merge
- [ ] Push ke remote & PR di GitHub — tidak bisa dilakukan di VM ini (tanpa remote)
