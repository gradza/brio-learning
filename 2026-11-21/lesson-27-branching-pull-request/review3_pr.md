# Pull Request (Simulasi Lokal) — L27 Putaran 3: Branching Strategy dan Pull Request

**Judul PR:** Tambah logika notifikasi (notifikasi.js) + perbaikan tampilan dan validasi
**Dari:** `fitur/notifikasi-v2` → **Ke:** `main`
**Status:** MERGED (lokal) — branch sudah dihapus setelah merge. PR sungguhan di
GitHub tidak dibuat (lihat batasan di bawah).

**Pilihan nama branch:** Putaran 2 sudah memakai `fitur/notifikasi` dan branch
itu sudah di-merge + dihapus, jadi Putaran 3 memakai nama yang BERBEDA,
`fitur/notifikasi-v2`, agar tidak bentrok dengan riwayat Putaran 2.

## Deskripsi perubahan

### Apa yang diubah
1. **Commit `0034f61`** — "Tambah notifikasi.js: fungsi daftar, tandai dibaca,
   dan hitung notifikasi baru; hubungkan ke notifikasi.html": file baru
   `notifikasi.js` (27 baris) berisi `daftarNotifikasi`,
   `tandaiDibaca(id)`, dan `hitungNotifikasiBaru()`; `notifikasi.html`
   memuatnya lewat `<script src="notifikasi.js">`.
2. **Commit `379e45a`** — "Perbaiki tampilan notifikasi: lencana jumlah di
   judul, tombol tandai sudah dibaca, dan validasi sederhana
   `validasiNotifikasi`": lencana jumlah (`1 baru`) di `<h1>`, class CSS
   `.lencana-jumlah`, tombol "Tandai semua sudah dibaca", dan fungsi
   `validasiNotifikasi()` yang menolak judul/isi kosong (spasi saja tidak
   dihitung).

### Cara mengujinya
1. Pastikan berada di `main` setelah merge, lalu buka `notifikasi.html` di
   browser — judul menampilkan "Notifikasi Terbaru — dari Tim" dengan
   lencana biru "1 baru", daftar dua notifikasi tampil, dan ada tombol
   "Tandai semua sudah dibaca".
2. `node -e "const m=require('./notifikasi.js'); ..."` — `hitungNotifikasiBaru()`
   mengembalikan 1; `tandaiDibaca(1)` mengembalikan `true` lalu sisanya 0;
   `validasiNotifikasi({judul:'Hai',isi:'Isi'})` mengembalikan `true`,
   sedangkan judul `'   '` atau isi `''` mengembalikan `false`.
3. `git log --oneline --graph` — riwayat menunjukkan merge commit `977d839`
   dan branch `fitur/notifikasi-v2` sudah tidak ada (`git branch -a` hanya
   `fitur/profil` dan `main`).
4. Periksa tidak ada marker konflik (`<<<<<<<`) tersisa di `notifikasi.html`
   maupun `notifikasi.js`.

### Checklist (sudah diperiksa sendiri)
- [x] Kode berjalan: `node --check notifikasi.js` lolos; fungsi diuji langsung
  (lihat "Hasil pengujian" di bawah).
- [x] HTML valid (ter-parse tanpa error) setelah penyelesaian konflik.
- [x] Tidak ada marker konflik tersisa (grep: 0 hasil).
- [x] Pesan commit jelas dan memisahkan dua perubahan yang logis.
- [x] Perubahan reviewer sudah masuk di branch yang sama (commit `79ca97e`),
  tanpa PR baru.

## Perintah yang dijalankan (nyata, di repo lokal ini)

```bash
git checkout main
git pull
# -> "There is no tracking information for the current branch." (exit 1)
#    pull GAGAL: tidak ada remote (lihat batasan). main tetap di 49e5586.

git checkout -b fitur/notifikasi-v2
# -> Switched to a new branch 'fitur/notifikasi-v2'

git add notifikasi.js notifikasi.html
git -c user.name="Brio" -c user.email="brio@local" commit -m "Tambah notifikasi.js: fungsi daftar, tandai dibaca, dan hitung notifikasi baru; hubungkan ke notifikasi.html"
# -> [fitur/notifikasi-v2 0034f61] 2 files changed, 28 insertions(+)

git add notifikasi.js notifikasi.html
git -c user.name="Brio" -c user.email="brio@local" commit -m "Perbaiki tampilan notifikasi: lencana jumlah di judul, tombol tandai sudah dibaca, dan validasi sederhana validasiNotifikasi"
# -> [fitur/notifikasi-v2 379e45a] 2 files changed, 12 insertions(+), 2 deletions(-)

git push origin fitur/notifikasi-v2
# -> fatal: 'origin' does not appear to be a git repository (exit 128).
#    Push TIDAK bisa dilakukan — tidak ada remote. PR disimulasikan di file ini.
```

## Simulasi konflik: rekan tim merge duluan ke main

```bash
git checkout main
# (ubah baris yang SAMA: <h1> di notifikasi.html menjadi
#  "Notifikasi Terbaru — dari Tim")
git -c user.name="Brio" -c user.email="brio@local" commit -m "Ubah judul halaman notifikasi (rekan tim, sudah merge ke main)"
# -> [main 3c31033] 1 file changed, 1 insertion(+), 1 deletion(-)

git checkout fitur/notifikasi-v2
git -c user.name="Brio" -c user.email="brio@local" merge main
# -> Auto-merging notifikasi.html
#    CONFLICT (content): Merge conflict in notifikasi.html
#    Automatic merge failed; fix conflicts and then commit the result.
```

**Penyelesaian konflik (manual):** kedua perubahan dipertahankan dalam satu
baris — tambahan tim ("— dari Tim") digabung dengan lencana jumlah dari
branch ini:

```html
<h1>Notifikasi Terbaru — dari Tim <span class="lencana-jumlah" id="jumlah-notif">1 baru</span></h1>
```

Semua marker konflik dihapus (grep: 0 marker tersisa), lalu commit merge
`977d839` "Gabung main terbaru ke fitur/notifikasi-v2; selesaikan konflik
h1 dengan mempertahankan tambahan tim dan lencana jumlah".

## Permintaan reviewer dan perbaikan (tanpa PR baru)

Reviewer meminta: jangan menulis logika di atribut `onclick` halaman —
pindahkan ke fungsi bernama agar mudah diuji dan dipakai ulang.

```bash
git add notifikasi.js notifikasi.html
git -c user.name="Brio" -c user.email="brio@local" commit -m "perbaiki: pindahkan logika tandai semua dibaca ke fungsi tandaiSemuaDibaca (permintaan reviewer)"
# -> [fitur/notifikasi-v2 79ca97e] 2 files changed, 10 insertions(+), 2 deletions(-)

git push origin fitur/notifikasi-v2
# -> fatal: 'origin' does not appear to be a git repository (exit 128).
#    Push tetap tidak bisa (tidak ada remote); di GitHub, push ini akan
#    otomatis memperbarui PR yang sama — TIDAK perlu membuat PR baru.
```

Perbaikan: fungsi baru `tandaiSemuaDibaca()` di `notifikasi.js`, tombol di
`notifikasi.html` kini memanggil `tandaiSemuaDibaca()`.

## Merge PR dan hapus branch

```bash
git checkout main
git -c user.name="Brio" -c user.email="brio@local" merge fitur/notifikasi-v2 -m "Merge pull request: Tambah logika notifikasi (notifikasi.js) + perbaikan tampilan dan validasi"
# -> Updating 3c31033..79ca97e, Fast-forward
#    (opsi -m diabaikan karena fast-forward; tidak ada merge commit baru)
#    notifikasi.html 5 ++++-, notifikasi.js 43 ++++ (baru)
#    2 files changed, 47 insertions(+), 1 deletion(-)
git branch -d fitur/notifikasi-v2   # Deleted branch fitur/notifikasi-v2 (was 79ca97e).
git push origin --delete fitur/notifikasi-v2
# -> fatal: 'origin' does not appear to be a git repository (exit 128).
#    Hapus branch remote tidak bisa dilakukan (tidak ada remote).
git branch -a   # tinggal fitur/profil (Putaran 1, belum di-merge) dan main
git log --oneline --graph --all  # main di 79ca97e, riwayat lengkap di bawah
git status      # On branch main, working tree bersih (hanya file tak terlacak
                # NOTES.md, r1_pr.md, review2_pr.md, review3_pr.md — sama
                # seperti Putaran 1 dan 2, file-file itu memang tidak di-track)
```

## Hasil pengujian

- `node --check notifikasi.js` — OK.
- `hitungNotifikasiBaru()` → 1; `tandaiDibaca(1)` → `true`, sisanya 0.
- `validasiNotifikasi({judul:'Hai',isi:'Isi'})` → `true`;
  `{judul:'   ',isi:'Isi'}` → `false`; `{judul:'Hai',isi:''}` → `false`.
- Setelah perbaikan reviewer: `tandaiSemuaDibaca()` → sisa notifikasi baru 0.
- HTML ter-parse tanpa error; tidak ada marker konflik tersisa.
- Diff akhir vs `49e5586` (main sebelum Putaran 3): 2 files changed,
  47 insertions(+), 1 deletion(-) — sudah termasuk commit rekan tim
  `3c31033` yang masuk lewat merge `977d839`.

## Refleksi singkat

Yang saya pelajari tentang konflik dan review berulang: konflik bukan tanda
pekerjaan rusak — ia muncul wajar begitu dua orang menyentuh baris yang sama,
dan penyelesaiannya adalah keputusan isi (di sini kedua perubahan sama-sama
benar, jadi digabung), bukan memilih salah satu secara membabi buta. Kuncinya
menarik `main` terbaru ke branch *sebelum* minta merge, supaya konflik
ketahuan dan selesai di branch sendiri, bukan di `main`. Review berulang pun
ternyata murah: karena PR terikat pada branch, perbaikan reviewer cukup
commit + push di branch yang sama dan PR lama otomatis diperbarui — membuat
PR baru justru membuang riwayat diskusi. Dan pesan commit yang memisahkan
perubahan logis (fitur dulu, tampilan/validasi kemudian) membuat reviewer
gampang memeriksa satu hal dalam satu waktu.

## Batasan (jujur)

- **Tidak ada remote GitHub di VM ini** (`git remote -v` kosong): `git pull`
  gagal (exit 1), `git push origin fitur/notifikasi-v2` gagal dua kali
  (exit 128), `git push origin --delete` gagal (exit 128). Push dan PR
  sungguhan di GitHub tidak dijalankan dan tidak bisa dijalankan; PR
  disimulasikan lewat file ini berdasarkan perintah git nyata. Merge dan
  hapus branch lokal dilakukan nyata — itu yang benar-benar terjadi.
- Commit `3c31033` di `main` adalah simulasi perubahan rekan tim (dibuat
  sendiri di repo lokal) agar pembaruan branch benar-benar menguji merge dan
  konflik, bukan sekadar "Already up to date".
- Branch `fitur/profil` Putaran 1 tetap ada dan belum di-merge (bukan bagian
  Putaran 3). `NOTES.md`, `r1_pr.md`, `review2_pr.md`, dan file ini
  (`review3_pr.md`) tetap tidak di-track di repo, sama seperti Putaran 1
  dan 2.
