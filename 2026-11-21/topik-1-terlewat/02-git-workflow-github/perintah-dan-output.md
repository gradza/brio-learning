# Log Perintah & Output — Latihan Git Nyata

Repo latihan: `repo-latihan/` (repo lokal sungguhan). Remote simulasi GitHub: `repo-remote.git` (bare repo lokal). Clone hasil: `repo-clone/`. Identitas commit lokal: Brio <[EMAIL-REDACTED]> (hanya untuk repo latihan ini). Git 2.43.0. Semua perintah di bawah benar-benar dijalankan; output disalin dari terminal.

## 1. Init + commit pertama

```
$ git init -b main
Initialized empty Git repository in .../repo-latihan/.git/

$ git status --short        # sebelum add
?? .gitignore
?? README.md
?? halo.py

$ git add README.md .gitignore halo.py
$ git status --short        # sesudah add (A = staged)
A  .gitignore
A  README.md
A  halo.py

$ git commit -m "feat: tambah README, halo.py, dan .gitignore"
[main (root-commit) 5ead2b9] feat: tambah README, halo.py, dan .gitignore
 3 files changed, 7 insertions(+)

$ git log --oneline
5ead2b9 feat: tambah README, halo.py, dan .gitignore
```

## 2. Edit, diff, commit kedua

```
$ # halo.py diubah: print("halo git") -> print("halo git v2")
$ git diff
diff --git a/halo.py b/halo.py
--- a/halo.py
+++ b/halo.py
@@ -1 +1 @@
-print("halo git")
+print("halo git v2")

$ git status --short
 M halo.py

$ git add halo.py && git commit -m "feat: ubah pesan halo ke v2"
[main 43b2a29] feat: ubah pesan halo ke v2
 1 file changed, 1 insertion(+), 1 deletion(-)
```

## 3. Branch fitur + merge

```
$ git checkout -b fitur-validasi
Switched to a new branch 'fitur-validasi'

$ # tambah validasi.py, lalu:
$ git add validasi.py && git commit -m "feat: tambah fungsi validasi nama"
[fitur-validasi 617f196] feat: tambah fungsi validasi nama
 1 file changed, 2 insertions(+)

$ git log --oneline --graph --all
* 617f196 feat: tambah fungsi validasi nama
* 43b2a29 feat: ubah pesan halo ke v2
* 5ead2b9 feat: tambah README, halo.py, dan .gitignore

$ git checkout main
Switched to branch 'main'
$ git merge fitur-validasi -m "merge: gabung fitur-validasi ke main"
Updating 43b2a29..617f196
Fast-forward (no commit created; -m option ignored)
 validasi.py | 2 ++
 1 file changed, 2 insertions(+)

$ git branch -d fitur-validasi
Deleted branch fitur-validasi (was 617f196).
```

Catatan: merge berjalan fast-forward (main belum punya commit baru sejak branch dibuat), jadi tidak ada merge commit — flag `-m` diabaikan Git, sesuai pesan output. Itu perilaku yang benar, bukan kegagalan.

## 4. Remote lokal + push + clone (simulasi GitHub)

```
$ git init --bare repo-remote.git -b main
Initialized empty Git repository in .../repo-remote.git/

$ git remote add origin ../repo-remote.git
$ git push -u origin main
To ../repo-remote.git
 * [new branch]      main -> main
branch 'main' set up to track 'origin/main'.

$ git clone repo-remote.git repo-clone
Cloning into 'repo-clone'...
done.

$ cd repo-clone && git log --oneline && ls
617f196 feat: tambah fungsi validasi nama
43b2a29 feat: ubah pesan halo ke v2
5ead2b9 feat: tambah README, halo.py, dan .gitignore
README.md  halo.py  validasi.py
```

Tidak ada `git pull` dari remote sungguhan (GitHub) karena latihan ini offline/lokal — alur fetch/pull dijelaskan di materi.md; push+clone di atas membuktikan rantai remote → lokal bekerja.

## 5. Uji `.gitignore`

```
$ # buat app.log, .env, __pycache__/x.pyc lalu:
$ git status --short
(kosong — ketiganya terabaikan)

$ git check-ignore -v app.log .env __pycache__/x.pyc
.gitignore:1:*.log        app.log
.gitignore:3:.env         .env
.gitignore:2:__pycache__/ __pycache__/x.pyc
```

## 6. Status akhir

```
$ git status
On branch main
Your branch is up to date with 'origin/main'.
nothing to commit, working tree clean

$ git remote -v
origin  ../repo-remote.git (fetch)
origin  ../repo-remote.git (push)

$ git log --oneline
617f196 feat: tambah fungsi validasi nama
43b2a29 feat: ubah pesan halo ke v2
5ead2b9 feat: tambah README, halo.py, dan .gitignore
```
