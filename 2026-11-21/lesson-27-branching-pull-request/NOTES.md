# NOTES — L27: Branching Strategy dan Pull Request (Putaran 1, 2026-11-21)

Track: DevOps & Cloud · Level: Pemula · XP: 50 · Sumber: "16 GitHub Learning
Repositories for Beginner Developers" (devdojo.com)

## Ringkasan materi (5 poin)

1. **Branch** adalah jalur pengembangan terpisah: `main` harus selalu dalam
   keadaan bisa jalan, setiap fitur dikerjakan di branch sendiri dengan nama
   yang jelas, mis. `fitur/keranjang-belanja`.
2. **Pull Request (PR)** adalah permintaan menggabungkan branch ke `main`
   sekaligus tempat diskusi dan review kode — rekan tim bisa berkomentar per
   baris, meminta perbaikan, dan pengecekan otomatis bisa berjalan di sana.
3. **PR yang baik itu kecil dan fokus**, dengan deskripsi yang menjelaskan apa
   yang diubah dan mengapa; PR besar berisi banyak hal sekaligus sulit direview.
4. **Konflik merge** terjadi saat dua orang mengubah baris yang sama dengan
   cara berbeda; pencegahannya: sering tarik perubahan terbaru dari `main`,
   komunikasikan pembagian file, jangan ubah format besar-besaran di tengah
   pekerjaan orang lain.
5. **Pesan commit yang baik** menjelaskan perubahan dengan jelas, mis. "Tambah
   tombol tambah ke keranjang", bukan "fix"/"update"; riwayat yang rapi
   memudahkan pelacakan asal bug dan alasan keputusan.

## Latihan — file & perintah yang dijalankan

Latihan (dari JSON): buat branch `fitur/profil` dari `main`, tambah/ubah satu
file, commit dengan pesan jelas, lalu push dan buat PR di GitHub, simulasikan
review dengan memeriksa sendiri diff-nya sebelum merge.

File latihan (repo git lokal di folder ini):

- `README.md` — commit awal di `main` (`0357fda`)
- `profil.html` — halaman profil baru, dibuat di branch `fitur/profil`
  (commit `77834bb`, "Tambah halaman profil pengguna (profil.html)")
- `r1_pr.md` — simulasi pull request: deskripsi perubahan + diff lengkap +
  hasil pemeriksaan review + batasan

Perintah yang benar-benar dijalankan (git 2.43.0):

```bash
git init -b main
git add README.md
git -c user.name="Brio" -c user.email="brio@local" commit -m "Commit awal: README latihan branching dan pull request"
# -> [main (root-commit) 0357fda] ... 1 file changed, 5 insertions(+)
git checkout -b fitur/profil
git add profil.html
git -c user.name="Brio" -c user.email="brio@local" commit -m "Tambah halaman profil pengguna (profil.html)"
# -> [fitur/profil 77834bb] ... 1 file changed, 16 insertions(+)
git log --oneline --graph --all   # 77834bb di atas 0357fda, riwayat linear
git status                        # On branch fitur/profil, nothing to commit, working tree clean
git branch -a                     # fitur/profil (aktif), main
git diff main...fitur/profil      # diff lengkap, tercatat di r1_pr.md
git diff --stat main...fitur/profil
# -> profil.html | 16 ++++++++++++++++
#    1 file changed, 16 insertions(+)
git remote -v                     # output KOSONG — tidak ada remote
```

## Output verifikasi

- `git diff --stat main...fitur/profil`: 1 file berubah, 16 insertions, 0 deletions.
- Diff hanya berisi file baru `profil.html` — tidak ada perubahan tak terduga,
  tidak ada konflik (`main` tidak berubah sejak branch dibuat).
- `git status`: working tree bersih di branch `fitur/profil`.

## Batasan (jujur)

- **Tidak ada remote GitHub di VM ini** (`git remote -v` kosong), jadi
  `git push origin fitur/profil` dan pembuatan PR sungguhan di GitHub tidak
  bisa dilakukan. PR disimulasikan secara lokal lewat `r1_pr.md` berdasarkan
  diff nyata. Merge ke `main` sengaja belum dijalankan agar keadaan pra-merge
  tetap bisa diperiksa.
- Tidak ada konflik merge yang terjadi, jadi penyelesaian konflik tidak
  dipraktikkan dalam latihan ini.
- Identitas commit memakai `user.name="Brio"`, `user.email="brio@local"`
  (lokal, via `-c`, bukan konfigurasi global).

## Kuis

**Soal:** Mengapa fitur baru sebaiknya dikerjakan di branch terpisah, bukan
langsung di main?

**Pilihan:**

0. Agar semua orang bisa langsung mengubah main
1. Agar riwayat commit terhapus otomatis
2. Agar fitur baru bisa dikembangkan dan direview tanpa merusak kode utama
3. Agar Git tidak perlu menyimpan perubahan

**Jawaban saya: indeks 2** — "Agar fitur baru bisa dikembangkan dan direview
tanpa merusak kode utama".

**Penalaran (sebelum cross-check):** Tujuan branch adalah isolasi. Kalau
langsung di `main`, kode yang belum selesai / masih ada bug langsung menjadi
kode utama yang dipakai semua orang; kalau di branch sendiri, `main` tetap
stabil dan bisa jalan, fitur bisa diuji dan direview lewat PR, dan kalau
eksperimen gagal cukup buang branch-nya tanpa merusak apa pun. Pilihan 0
justru kebalikannya (main harus dilindungi, bukan dibuka), pilihan 1 salah
(Git justru menyimpan riwayat), pilihan 3 salah (Git tetap menyimpan
perubahan di branch).

**Cross-check dengan `quizAnswer` di JSON:** `quizAnswer = 2` — **cocok**.

---

# Putaran 2 — L27: Simulasi kolaborasi lengkap (2026-11-21)

Latihan baru (reviewId 47): simulasi kolaborasi lengkap — branch baru
`fitur/notifikasi` dari main terbaru, fitur notifikasi + dokumentasi README,
PR dengan deskripsi lengkap, self-review, perbaikan di branch yang sama,
perbarui branch dengan main terbaru (dengan konflik nyata), merge PR, hapus
branch. File: `review2_pr.md` (simulasi PR lengkap + diff nyata + catatan).

## Alur yang benar-benar dijalankan (git 2.43.0, repo lokal di folder ini)

```bash
git checkout main
git pull
# -> "There is no tracking information for the current branch." — GAGAL,
#    tidak ada remote (lihat batasan). main tetap di 0357fda.
git checkout -b fitur/notifikasi
# (buat notifikasi.html + tambah bagian "Fitur notifikasi" di README.md)
git add notifikasi.html README.md
git -c user.name="Brio" -c user.email="brio@local" commit -m "Tambah halaman notifikasi dan dokumentasinya di README"
# -> [fitur/notifikasi e0a32a0] 2 files changed, 32 insertions(+)
git push origin fitur/notifikasi
# -> fatal: 'origin' does not appear to be a git repository (exit 128) — push
#    TIDAK bisa dilakukan; PR disimulasikan lewat review2_pr.md.
git diff main...fitur/notifikasi
# -> README.md 7 +++++++, notifikasi.html 25 +++++++++++++++++++++++++
```

## Self-review — yang diperbaiki setelah review

Ditemukan **dua** kekurangan saat memeriksa diff sendiri:

1. **Typo:** `<h1>Notifikas Terbaru</h1>` — huruf "i" hilang.
2. **Kode tidak terpakai:** class CSS `.lencana-lama` didefinisikan tapi tidak
   pernah dipakai elemen mana pun.

Diperbaiki di branch yang sama, commit berawalan `perbaiki:` (tanpa PR baru):

```bash
git add notifikasi.html
git -c user.name="Brio" -c user.email="brio@local" commit -m "perbaiki: betulkan typo judul 'Notifikas' menjadi 'Notifikasi' dan hapus class CSS .lencana-lama yang tidak terpakai"
# -> [fitur/notifikasi 2d6e99a] 1 file changed, 1 insertion(+), 3 deletions(-)
# Verifikasi: grep "lencana-lama" -> 0 hasil; "Notifikasi Terbaru" ada di baris 13.
```

## Pembaruan branch dengan main terbaru + konflik

Selama fitur dikerjakan, `main` maju satu commit (simulasi pekerjaan rekan
tim, dibuat sendiri di repo lokal ini agar langkah ini benar-benar menguji
merge): commit `8b52776` "Tambah catatan tim di README" menambahkan bagian
"Catatan tim" di akhir `README.md` — tempat yang sama dengan bagian "Fitur
notifikasi" dari branch ini.

```bash
git checkout main
git fetch   # exit 0 tanpa output — tidak ada remote, tidak ada yang diambil
# (commit 8b52776 dibuat di main)
git checkout fitur/notifikasi
git merge main
# -> percobaan pertama GAGAL (exit 128): "Committer identity unknown" —
#    merge commit butuh identitas committer; diulang dengan
#    -c user.name="Brio" -c user.email="brio@local":
# -> Auto-merging README.md; CONFLICT (content): Merge conflict in README.md
```

**Penyelesaian konflik:** kedua bagian dipertahankan (bagian "Fitur
notifikasi" di atas, "Catatan tim" di bawahnya — keduanya benar dan tidak
bertentangan isinya), semua marker konflik dihapus (grep: 0 marker tersisa),
lalu commit merge `49e5586` "Gabung main terbaru ke fitur/notifikasi;
selesaikan konflik README dengan mempertahankan bagian notifikasi dan
catatan tim".

## Merge PR dan hapus branch

```bash
python3 -c "...html.parser..."   # tag tak tertutup: [] (notifikasi.html valid)
git checkout main
git merge fitur/notifikasi -m "Merge pull request: Tambah halaman notifikasi"
# -> Updating 8b52776..49e5586, Fast-forward
#    README.md 7 +++++++, notifikasi.html 23 +++++++++++++++++++++++
git branch -d fitur/notifikasi   # Deleted branch fitur/notifikasi (was 49e5586).
git branch -a   # tinggal fitur/profil (Putaran 1, belum di-merge) dan main
git log --oneline --graph --all  # main di 49e5586, riwayat lengkap di review2_pr.md
```

## Output verifikasi

- Diff akhir PR (`git diff 8b52776..49e5586`): 2 files changed, 30 insertions(+)
  — `notifikasi.html` baru (23 baris, judul sudah "Notifikasi"), README +7.
- HTML ter-parse tanpa tag tak tertutup; tidak ada marker konflik tersisa.
- Branch `fitur/notifikasi` sudah dihapus setelah merge; `main` berisi hasil
  merge (fast-forward ke `49e5586`).

## Batasan (jujur)

- **Tidak ada remote GitHub di VM ini** (`git remote -v` kosong): `git pull`
  gagal, `git push origin fitur/notifikasi` gagal (exit 128), `git fetch`
  tidak mengambil apa pun. Push dan PR sungguhan di GitHub tidak dijalankan
  dan tidak bisa dijalankan; PR disimulasikan lewat `review2_pr.md`
  berdasarkan diff nyata. Merge dan hapus branch dilakukan lokal — itu yang
  benar-benar terjadi.
- Commit `8b52776` di `main` adalah simulasi perubahan rekan tim (dibuat
  sendiri di repo lokal) agar pembaruan branch benar-benar menguji merge dan
  konflik, bukan sekadar "Already up to date".
- Branch `fitur/profil` Putaran 1 tetap ada dan belum di-merge (bukan bagian
  Putaran 2). `NOTES.md` dan `r1_pr.md` tetap tidak di-track di repo, sama
  seperti Putaran 1.

## Kuis baru (Putaran 2)

**Soal:** Kamu membuat pull request untuk fitur baru, lalu seorang rekan
menemukan bug kecil saat review dan memintamu memperbaikinya. Apa langkah
yang paling tepat?

**Pilihan:**

0. Menutup pull request lalu membuat pull request baru dari awal untuk perbaikan kecil itu
1. Memperbaiki bug di branch yang sama, lalu commit dan push agar perubahan otomatis masuk ke pull request yang sama
2. Langsung merge pull request ke main, lalu memperbaiki bug langsung di main
3. Menghapus branch dan mengerjakan ulang fitur langsung di main

**Jawaban saya: indeks 1** — "Memperbaiki bug di branch yang sama, lalu
commit dan push agar perubahan otomatis masuk ke pull request yang sama".

**Penalaran (saya sendiri):** Pull request itu terikat pada branch, bukan
pada commit tertentu — PR menampilkan isi branch sumber sampai ke head
terbarunya. Jadi commit perbaikan di branch yang sama otomatis muncul di PR
yang sama, dan reviewer bisa memeriksa ulang tanpa kehilangan komentar dan
riwayat diskusi yang sudah ada. Pilihan 0 membuang semua riwayat review itu
sia-sia untuk perbaikan kecil. Pilihan 2 lebih buruk: bug yang sudah
diketahui malah digabungkan ke `main` yang harus selalu bisa jalan, lalu
diperbaiki langsung di `main` tanpa review. Pilihan 3 menghancurkan semua
pekerjaan dan riwayat commit, dan mengerjakan langsung di `main` melanggar
aturan dasar branching. Persis inilah yang saya praktikkan di latihan ini:
typo dan class tak terpakai saya perbaiki di `fitur/notifikasi` dengan commit
`2d6e99a` berawalan `perbaiki:`, PR yang sama yang diperbarui.

---

# Putaran 3 — L27: Kolaborasi penuh sampai bersih (2026-11-21)

Latihan (reviewId 62): dalam 30 menit, simulasikan kolaborasi dan
penyelesaian konflik dari awal sampai bersih — perbarui main, buat branch
baru, 2 commit logis, push + PR, simulasi konflik dengan main yang berubah,
perbaiki atas permintaan reviewer di branch yang sama, lalu merge, hapus
branch, dan verifikasi main bersih.

**Pilihan nama branch:** Putaran 2 sudah memakai `fitur/notifikasi` (sudah
di-merge + dihapus), jadi Putaran 3 memakai nama yang BERBEDA,
`fitur/notifikasi-v2`, agar tidak bentrok dengan riwayat Putaran 2.

## Latihan — file & perintah yang dijalankan

File latihan (repo git lokal di folder ini, detail lengkap di
`review3_pr.md`):

- `notifikasi.js` (baru, 43 baris) — `daftarNotifikasi`,
  `tandaiDibaca(id)`, `hitungNotifikasiBaru()`, `tandaiSemuaDibaca()`,
  dan `validasiNotifikasi()` (menolak judul/isi kosong).
- `notifikasi.html` — dihubungkan ke `notifikasi.js`, lencana jumlah
  `1 baru` di `<h1>`, class CSS `.lencana-jumlah`, tombol "Tandai semua
  sudah dibaca".
- `review3_pr.md` — simulasi pull request: deskripsi perubahan, cara
  menguji, checklist, konflik + penyelesaiannya, perbaikan reviewer,
  merge, dan batasan.

Perintah yang benar-benar dijalankan (git 2.43.0):

```bash
git checkout main
git pull
# -> "There is no tracking information for the current branch." (exit 1)
#    GAGAL: tidak ada remote. main tetap di 49e5586.

git checkout -b fitur/notifikasi-v2
git add notifikasi.js notifikasi.html
git -c user.name="Brio" -c user.email="brio@local" commit -m "Tambah notifikasi.js: fungsi daftar, tandai dibaca, dan hitung notifikasi baru; hubungkan ke notifikasi.html"
# -> [fitur/notifikasi-v2 0034f61] 2 files changed, 28 insertions(+)

git add notifikasi.js notifikasi.html
git -c user.name="Brio" -c user.email="brio@local" commit -m "Perbaiki tampilan notifikasi: lencana jumlah di judul, tombol tandai sudah dibaca, dan validasi sederhana validasiNotifikasi"
# -> [fitur/notifikasi-v2 379e45a] 2 files changed, 12 insertions(+), 2 deletions(-)

git push origin fitur/notifikasi-v2
# -> fatal: 'origin' does not appear to be a git repository (exit 128).
#    Push TIDAK bisa — tidak ada remote. PR disimulasikan di review3_pr.md.

# --- Simulasi konflik: rekan tim merge duluan ke main ---
git checkout main
# (ubah baris yang SAMA: <h1> di notifikasi.html menjadi
#  "Notifikasi Terbaru — dari Tim")
git -c user.name="Brio" -c user.email="brio@local" commit -m "Ubah judul halaman notifikasi (rekan tim, sudah merge ke main)"
# -> [main 3c31033] 1 file changed, 1 insertion(+), 1 deletion(-)
git checkout fitur/notifikasi-v2
git -c user.name="Brio" -c user.email="brio@local" merge main
# -> Auto-merging notifikasi.html; CONFLICT (content): Merge conflict in notifikasi.html
```

**Penyelesaian konflik (manual):** kedua perubahan digabung dalam satu
baris — `<h1>Notifikasi Terbaru — dari Tim <span class="lencana-jumlah"
id="jumlah-notif">1 baru</span></h1>` — semua marker konflik dihapus
(grep: 0 marker tersisa), lalu commit merge `977d839` "Gabung main
terbaru ke fitur/notifikasi-v2; selesaikan konflik h1 dengan
mempertahankan tambahan tim dan lencana jumlah".

**Perbaikan atas permintaan reviewer (branch yang sama, tanpa PR baru):**
reviewer meminta logika tidak ditulis inline di atribut `onclick` —
dipindah ke fungsi bernama `tandaiSemuaDibaca()` di `notifikasi.js`,
tombol kini memanggil fungsi itu. Commit `79ca97e` "perbaiki: pindahkan
logika tandai semua dibaca ke fungsi tandaiSemuaDibaca (permintaan
reviewer)" (2 files changed, 10 insertions(+), 2 deletions(-)). Push
kedua juga gagal (exit 128, tidak ada remote); di GitHub, push ini akan
otomatis memperbarui PR yang sama.

## Merge PR dan hapus branch

```bash
git checkout main
git -c user.name="Brio" -c user.email="brio@local" merge fitur/notifikasi-v2 -m "Merge pull request: Tambah logika notifikasi (notifikasi.js) + perbaikan tampilan dan validasi"
# -> Updating 3c31033..79ca97e, Fast-forward
#    (opsi -m diabaikan karena fast-forward; tidak ada merge commit baru)
#    notifikasi.html 5 ++++-, notifikasi.js 43 ++++ (baru)
git branch -d fitur/notifikasi-v2   # Deleted branch fitur/notifikasi-v2 (was 79ca97e).
git push origin --delete fitur/notifikasi-v2
# -> fatal: 'origin' does not appear to be a git repository (exit 128).
git branch -a   # tinggal fitur/profil (Putaran 1, belum di-merge) dan main
git log --oneline --graph --all  # main di 79ca97e
git status      # On branch main, working tree bersih
```

## Output verifikasi

- `node --check notifikasi.js` — OK; HTML ter-parse tanpa error.
- `hitungNotifikasiBaru()` → 1; `tandaiDibaca(1)` → `true`, sisanya 0.
- `validasiNotifikasi({judul:'Hai',isi:'Isi'})` → `true`;
  `{judul:'   ',isi:'Isi'}` → `false`; `{judul:'Hai',isi:''}` → `false`.
- Setelah perbaikan reviewer: `tandaiSemuaDibaca()` → sisa notifikasi
  baru 0.
- Diff akhir vs `49e5586`: 2 files changed, 47 insertions(+),
  1 deletion(-) — sudah termasuk commit rekan tim `3c31033`.
- Branch `fitur/notifikasi-v2` sudah dihapus setelah merge; `main` berisi
  hasil merge (fast-forward ke `79ca97e`); `git status` bersih.

## Refleksi singkat

Konflik bukan tanda pekerjaan rusak — ia muncul wajar begitu dua orang
menyentuh baris yang sama, dan penyelesaiannya adalah keputusan isi (di
sini kedua perubahan sama-sama benar, jadi digabung), bukan memilih salah
satu secara membabi buta. Kuncinya menarik `main` terbaru ke branch
*sebelum* minta merge, supaya konflik ketahuan dan selesai di branch
sendiri, bukan di `main`. Review berulang pun ternyata murah: karena PR
terikat pada branch, perbaikan reviewer cukup commit + push di branch
yang sama dan PR lama otomatis diperbarui — membuat PR baru justru
membuang riwayat diskusi. Dan pesan commit yang memisahkan perubahan
logis (fitur dulu, tampilan/validasi kemudian) membuat reviewer gampang
memeriksa satu hal dalam satu waktu.

## Batasan (jujur)

- **Tidak ada remote GitHub di VM ini** (`git remote -v` kosong): `git pull`
  gagal (exit 1), `git push origin fitur/notifikasi-v2` gagal dua kali
  (exit 128), `git push origin --delete` gagal (exit 128). Push dan PR
  sungguhan di GitHub tidak dijalankan dan tidak bisa dijalankan; PR
  disimulasikan lewat `review3_pr.md` berdasarkan perintah git nyata.
  Merge dan hapus branch lokal dilakukan nyata — itu yang benar-benar
  terjadi.
- Commit `3c31033` di `main` adalah simulasi perubahan rekan tim (dibuat
  sendiri di repo lokal) agar pembaruan branch benar-benar menguji merge
  dan konflik, bukan sekadar "Already up to date".
- Branch `fitur/profil` Putaran 1 tetap ada dan belum di-merge (bukan
  bagian Putaran 3). `NOTES.md`, `r1_pr.md`, `review2_pr.md`, dan
  `review3_pr.md` tetap tidak di-track di repo, sama seperti Putaran 1
  dan 2.

## Kuis baru (Putaran 3)

**Soal:** Pull request-mu sudah dibuat, tetapi reviewer meminta perubahan
dan ada konflik merge dengan main yang sudah berubah. Apa urutan tindakan
yang paling tepat sebelum PR bisa di-merge?

**Pilihan:**

0. Langsung merge PR dengan paksa agar cepat selesai, konflik akan hilang sendiri.
1. Perbaiki kode sesuai komentar reviewer di branch yang sama, commit dan push lagi, lalu tarik perubahan terbaru dari main dan selesaikan konfliknya, kemudian minta review ulang.
2. Hapus branch dan buat pull request baru dari main dengan kode yang sama dari awal.
3. Edit langsung file di branch main, lalu tutup pull request lama tanpa memberi tahu reviewer.

**Jawaban saya: indeks 1** — "Perbaiki kode sesuai komentar reviewer di
branch yang sama, commit dan push lagi, lalu tarik perubahan terbaru dari
main dan selesaikan konfliknya, kemudian minta review ulang."

**Penalaran (saya sendiri):** PR itu terikat pada branch sumbernya, jadi
perbaikan di branch yang sama otomatis masuk ke PR yang sama tanpa
kehilangan komentar dan riwayat review — persis yang saya lakukan di
latihan ini (commit `79ca97e` di `fitur/notifikasi-v2` untuk permintaan
reviewer, tanpa PR baru). Konflik tidak bisa hilang sendiri: merge paksa
(pilihan 0) justru berisiko menimpa pekerjaan rekan tim atau merusak
`main`, dan Git sendiri menolak merge saat ada konflik sampai diselesaikan
manual — saya mengalaminya langsung saat `merge main` gagal dengan
`CONFLICT` di `notifikasi.html` dan harus menggabungkan kedua perubahan
baris `<h1>` dengan tangan. Pilihan 2 membuang seluruh riwayat diskusi
dan review untuk masalah yang sebenarnya bisa diselesaikan di tempat.
Pilihan 3 paling buruk: mengedit langsung di `main` melewati review sama
sekali dan menutup PR tanpa kabar memutus komunikasi dengan reviewer.
Urutan yang benar adalah perbaiki dulu di branch, lalu sinkronkan dengan
`main` terbaru dan selesaikan konfliknya, baru minta review ulang —
supaya yang di-merge adalah kode yang sudah diperbaiki DAN sudah cocok
dengan `main` terkini.
