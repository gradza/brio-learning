# Topik 1 — Git dan Workflow GitHub

**Jalur:** DevOps · **Tanggal:** Sabtu 2026-11-21 · **Status:** Topik 1 yang terlewat dari set hari ini (tidak ada pelajarannya di Space — dipelajari sebagai latihan file nyata)

## 1. Git adalah version control terdistribusi
Git mencatat snapshot (bukan delta) dari seluruh isi proyek pada tiap commit. Setiap clone berisi seluruh riwayat, jadi bisa bekerja offline dan berpindah antar remote. Tiga area kerja: **working directory** (file yang diedit) → **staging area/index** (`git add`) → **repository** (`git commit`). Memahami tiga area ini menjelaskan hampir semua perintah Git.

## 2. Memulai repo: `git init`, `git clone`, `git status`
- `git init` membuat repo baru di folder saat ini (membuat folder `.git/`).
- `git clone <url>` menyalin repo remote beserta seluruh riwayatnya.
- `git status` adalah perintah pertama saat bingung: menunjukkan branch aktif, file yang diubah, yang sudah di-stage, dan yang belum terlacak.

```bash
git init latihan-git
cd latihan-git
git status   # On branch main, nothing to commit
```

## 3. Siklus dasar: add → commit → log
- `git add <file>` / `git add .` memindahkan perubahan ke staging area.
- `git commit -m "pesan"` menyimpan snapshot staging area ke riwayat.
- `git log --oneline` melihat riwayat ringkas; `git show <hash>` melihat detail satu commit.
- `git diff` membandingkan working directory vs staging; `git diff --staged` membandingkan staging vs commit terakhir.

## 4. Pesan commit yang baik
Satu commit = satu perubahan logis. Format yang umum: `<tipe>: <ringkasan singkat>` lalu badan penjelasan bila perlu. Contoh: `feat: tambah validasi email`, `fix: perbaiki off-by-one di paginasi`, `docs: perbarui README`. Hindari `update`, `fix bug`, `wip` tanpa konteks — pesan dibaca manusia dan mesin (changelog, `git blame`).

## 5. Remote, push, dan pull
- `git remote add origin <url>` menghubungkan repo lokal ke remote (mis. GitHub).
- `git push -u origin main` mengirim commit lokal ke remote (flag `-u` memasang upstream agar `git push` berikutnya cukup tanpa argumen).
- `git pull` = `git fetch` + `git merge`: mengambil perubahan remote dan menggabungkannya ke branch lokal.
- `git fetch` saja hanya mengunduh tanpa menggabung — aman untuk memeriksa dulu (`git log origin/main`).

## 6. Branching: kerja paralel tanpa merusak main
- `git branch fitur-x` membuat branch; `git checkout -b fitur-x` membuat + pindah (atau `git switch -c fitur-x`).
- `git merge fitur-x` menggabungkan branch ke branch aktif.
- Aturan kerja tim: `main` selalu bisa jalan; fitur dikerjakan di branch sendiri, lalu digabung lewat pull request di GitHub. Konflik merge diselesaikan manual, lalu commit hasil penggabungannya.

## 7. `.gitignore`: yang tidak boleh masuk repo
File yang tidak perlu/bahaya dilacak: hasil build, dependensi (`node_modules/`, `__pycache__/`), file rahasia (`.env`, kunci), file lokal editor (`.vscode/`). Satu pola per baris; pola `*.log` mengabaikan semua file `.log`; `!penting.log` memberi pengecualian. File yang sudah terlanjur terlacak harus dihapus dari index dulu: `git rm --cached <file>`.

## 8. Workflow GitHub (pull request)
Alur standar tim: **fork/clone → branch fitur → commit kecil yang jelas → push → buka pull request → review → merge → hapus branch**. PR adalah tempat review kode, diskusi, dan CI berjalan. Jaga PR tetap kecil dan fokus pada satu hal agar mudah direview. Jangan pernah commit langsung ke `main` untuk fitur besar, dan jangan pernah commit kredensial.
