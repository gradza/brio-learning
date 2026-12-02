# NOTES — Topik 1 DevOps: Git dan Workflow GitHub

## File yang dibuat
- `materi.md` — ringkasan 8 poin (Git terdistribusi & 3 area, init/clone/status, add/commit/log/diff, pesan commit, remote/push/pull, branching, .gitignore, workflow pull request GitHub).
- `perintah-dan-output.md` — log lengkap semua perintah + output terminal (disalin dari hasil eksekusi nyata).
- `kuis.md` — 3 soal pilihan ganda + jawaban + alasan.
- `repo-latihan/` — repo Git lokal sungguhan (3 commit, branch `fitur-validasi` sudah di-merge & dihapus, remote `origin` → `../repo-remote.git`, working tree bersih).
- `repo-remote.git/` — bare repo lokal sebagai simulasi remote GitHub.
- `repo-clone/` — hasil `git clone` dari remote lokal (berisi README.md, halo.py, validasi.py).

## Hasil eksekusi
- `git init -b main` → repo dibuat; commit 1 `5ead2b9` (README, halo.py, .gitignore); `git diff` menampilkan perubahan `halo git` → `halo git v2`; commit 2 `43b2a29`.
- Branch `fitur-validasi`: commit `617f196` (validasi.py), merge ke main **fast-forward** (tidak ada merge commit — flag `-m` diabaikan Git, sesuai output; itu perilaku benar).
- `git push -u origin main` → berhasil ke bare repo lokal; `git clone` → clone berisi 3 commit yang sama dan ketiga file.
- Uji `.gitignore`: `app.log`, `.env`, `__pycache__/x.pyc` tidak muncul di `git status` (kosong); `git check-ignore -v` mengonfirmasi ketiga pola cocok. File uji lalu dihapus, repo kembali bersih.
- Status akhir: `On branch main`, `up to date with 'origin/main'`, `nothing to commit, working tree clean`.

## Kendala
- **Tidak ada remote GitHub sungguhan** — latihan offline memakai bare repo lokal sebagai pengganti remote. Alur push/clone terbukti bekerja; `git pull` dari GitHub asli dan pull request tidak dipraktikkan (hanya dijelaskan di materi.md). Identitas commit lokal `Brio <[EMAIL-REDACTED]>` hanya untuk repo latihan ini.
