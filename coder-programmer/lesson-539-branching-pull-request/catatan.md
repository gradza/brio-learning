# 539 — Branching strategy dan pull request (DevOps & Cloud, Dasar, set)

## Konsep inti (kata sendiri)
Strategi branching: main selalu stabil, pekerjaan di branch fitur berumur pendek, lalu digabung kembali. Pull request adalah permintaan merge yang membuka ruang review/CI sebelum kode masuk main — mekanismenya tetap branch+merge. Merge --no-ff mempertahankan jejak bahwa fitur datang sebagai satu kesatuan. Pesan commit yang jelas (feat: ...) membuat riwayat bisa dibaca.

## Latihan
Berkas: main.py. Latihan dikerjakan lokal di folder ini saja — TANPA commit/push GitHub (instruksi run ini), jadi bagian "commit ke GitHub" pada teks latihan Space tidak dilakukan dan tidak diklaim dilakukan.

## Refleksi
- Berhasil: Repo git lokal sungguhan: branch feature/salam, commit, main terbukti belum berubah, merge --no-ff berhasil dan grafik log memuat merge commit.
- Gagal / batas jujur: Tidak ada pull request GitHub sungguhan (instruksi: tanpa commit GitHub); yang dipraktikkan mekanisme branch/merge di balik PR, di repo temp lokal.
- Coba besok: Praktikkan rebase vs merge dan menyelesaikan konflik merge.

## Kuis
Pertanyaan Space: langkah paling efektif menguasai topik "Branching strategy dan pull request"?
Jawaban saya: opsi indeks 1 — "Menulis ulang contoh dengan tangan, mengubahnya, dan menjelaskan ulang dengan kata sendiri".
Alasan: persis pola 3 langkah di materi Space dan yang dilakukan latihan ini (tulis dari nol, ubah variabel/uji batas, jelaskan di catatan ini); membaca/menghafal/menonton tanpa praktik tidak membangun kemampuan memakai topiknya.
