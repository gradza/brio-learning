# Kuis — Git dan Workflow GitHub (3 soal)

## Soal 1
Urutan perintah yang benar untuk menyimpan perubahan ke riwayat Git adalah…
- A. `git commit` lalu `git add`
- B. `git add` lalu `git commit`
- C. `git push` lalu `git add`
- D. `git status` lalu `git push`

**Jawaban: B**
**Alasan:** Perubahan harus masuk staging area dulu dengan `git add`, baru disimpan sebagai snapshot dengan `git commit`. `git push` hanya mengirim commit yang sudah ada ke remote.

## Soal 2
Apa bedanya `git pull` dan `git fetch`?
- A. Tidak ada bedanya
- B. `git fetch` hanya mengunduh perubahan remote tanpa menggabung, `git pull` mengunduh sekaligus menggabungkannya ke branch lokal
- C. `git pull` hanya mengunduh, `git fetch` menggabungkan
- D. `git fetch` menghapus commit lokal

**Jawaban: B**
**Alasan:** `git pull` = `git fetch` + `git merge`. `fetch` aman untuk memeriksa dulu (`git log origin/main`) sebelum menggabung.

## Soal 3
File `.env` berisi API key tidak sengaja ter-commit. Tindakan yang benar adalah…
- A. Membiarkannya, karena repo bersifat privat
- B. Menambahkannya ke `.gitignore` saja — itu sudah menghapusnya dari riwayat
- C. Menghapusnya dari repo (dan riwayat bila perlu), merotasi API key yang bocor, lalu menambahkannya ke `.gitignore`
- D. Mengganti nama file menjadi `.env.txt`

**Jawaban: C**
**Alasan:** `.gitignore` hanya mencegah file baru terlacak, tidak menghapus riwayat commit yang sudah ada. Kredensial yang bocor harus dianggap sudah diketahui orang lain — rotasi kuncinya, bukan sekadar menyembunyikan filenya.
