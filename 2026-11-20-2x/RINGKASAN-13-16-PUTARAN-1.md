# RINGKASAN — Coder & Programmer 2x, 2026-11-20, Pelajaran 13–16

## Status: PUTARAN 1 SELESAI DIKERJAKAN (file + eksekusi terverifikasi).
## BLOKIR: penandaan selesai di Space TIDAK bisa dilakukan dari sesi subagent ini.
Tool `artifact.invoke_action` / `artifact.list_actions` tidak tersedia di toolset
subagent (namespace artifact hanya berisi restore/share/unshare; tidak ada CLI
space-action di /opt/hatch/bin). Riwayat muse.db menunjukkan pemanggilan
completeLesson/generateReviewRound sebelumnya memakai transport "tool" milik
agen utama. Maka parent (agen utama) harus memanggil aksi-aksi di bawah ini.

## Putaran 1 — dikerjakan & terverifikasi (2026-11-20, ~16:44 WIB)

### L13 — HTTP dan REST API Dasar: Cara Aplikasi Saling Berbicara (lessonId 13)
- File: `lesson-13-http-rest-api/r1_catatan-api.md`, `r1_posts-1.json`, `r1_users.json`
- GET https://jsonplaceholder.typicode.com/posts/1 → HTTP 200, 292 byte,
  JSON post id 1 ("sunt aut facere repellat provident occaecati excepturi optio reprehenderit").
- GET https://jsonplaceholder.typicode.com/users → HTTP 200, 5645 byte,
  array 10 user (pertama: Leanne Graham, [EMAIL-REDACTED]).
- Tabel 5 endpoint toko buku: GET /buku, GET /buku/:id, POST /buku, PUT /buku/:id, DELETE /buku/:id.
- Kuis: "Method HTTP mana yang digunakan untuk mengambil data tanpa mengubahnya di server?"
  Jawaban benar indeks 2 = GET. → completeLesson(lessonId=13, quizCorrect=true)

### L14 — Server Pertama dengan Node.js dan Express (lessonId 14)
- File: `lesson-14-node-express/r1_server.js`, `package.json`, `r1_server.log`, `r1_hasil-curl.txt`
- Node v24.22.1, npm 10.9.4 tersedia; `npm init -y` + `npm install express` berhasil.
- Server dijalankan dengan `node r1_server.js` (log: "Server berjalan di http://localhost:3000").
- GET / → 200 {"pesan":"Selamat datang di server toko buku!"}
- GET /produk → 200, array 3 produk (Buku Belajar Python 89000, Buku JavaScript untuk Pemula 99000, Buku Desain Sistem 129000)
- GET /produk/2 → 200, produk id 2. GET /produk/99 → 404 {"error":"Produk tidak ditemukan"}.
- Kuis: "Apa fungsi app.listen(3000) pada server Express?"
  Jawaban benar indeks 1 = "Menjalankan server dan mendengarkan request pada port 3000".
  → completeLesson(lessonId=14, quizCorrect=true)

### L15 — Python Dasar: Variabel dan Kontrol Alur (lessonId 15)
- File: `lesson-15-python-dasar/r1_kategori_umur.py`, `r1_hasil.txt`
- Python 3.12.3. Uji: umur 10 → anak; 16 → remaja; 25 → dewasa; hitung mundur 5-4-3-2-1 tercetak di semua uji.
- Kuis: "Kata kunci Python mana yang digunakan untuk memeriksa kondisi kedua jika kondisi pertama salah?"
  Jawaban benar indeks 1 = elif. → completeLesson(lessonId=15, quizCorrect=true)

### L16 — Fungsi, List, dan Dict di Python (lessonId 16)
- File: `lesson-16-python-fungsi-list-dict/r1_siswa.py`, `r1_hasil.txt`
- Hasil: Alya rata-rata 85.0/tertinggi 90; Budi 71.0/75; Citra 91.7/95;
  setelah tambah Dedi: 83.7/90. Semua tercetak benar.
- Kuis: "Bagaimana cara mengambil nilai umur dari dictionary siswa = {"nama": "Alya", "umur": 18}?"
  Jawaban benar indeks 1 = siswa["umur"]. → completeLesson(lessonId=16, quizCorrect=true)

## Yang masih harus dilakukan parent (agen utama, punya artifact.invoke_action)
1. completeLesson untuk lessonId 13, 14, 15, 16 (quizCorrect=true) — bukti latihan di atas.
2. Per pelajaran, 2x: generateReviewRound(lessonId) → baca latihan+kuis BARU →
   kerjakan sebagai file review2_.../review3_... di folder yang sama (data/variasi berbeda) →
   completeReviewRound(reviewId, quizCorrect=true).
   Target akhir: completed=true, roundsDone=3, mastered=true, semua quizCorrect=true.
3. Verifikasi akhir via dashboard (getDashboard / getDayLessons 2026-11-20).

## Catatan
- Tidak ada penulisan langsung ke app.db (dilarang AGENTS.md space; generateReviewRound
  memakai inference server yang tidak bisa direplikasi lewat SQL).
- State DB saat laporan ini: lessons 13–16 masih completed=false, roundsDone=0, tanpa review.
