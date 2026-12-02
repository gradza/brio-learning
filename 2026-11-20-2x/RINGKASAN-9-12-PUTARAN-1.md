# Ringkasan Putaran 1 — Pelajaran 9–12 (2026-11-20, 2x)

Status kerja subagent: latihan putaran 1 SELESAI dan TERVERIFIKASI untuk
keempat pelajaran. Penandaan selesai di Space (completeLesson) dan
putaran ulang 2–3 (generateReviewRound) TIDAK bisa dipanggil dari subagent
ini karena tool `artifact.invoke_action` / `artifact.list_actions` tidak
tersedia di sini (namespace artifact hanya berisi restore/share/unshare).
Parent perlu memanggil action tersebut, lalu mengirim isi review round 2
dan 3 ke sesi ini untuk dikerjakan.

## L9 — Cara Komputer Menjalankan Program (lessonId 9)
- Kuis putaran 1: indeks **1** — "Mengambil, memahami, dan menjalankan instruksi dari memori" (benar).
- File: `lesson-09-cara-komputer-menjalankan-program/r1_instruksi_teh.txt`
  (5 langkah instruksi teh yang sangat rinci) dan `r1_program.py`
  (tepat 5 baris: nama Melatix, umur 24, kota Jakarta).
- Verifikasi: `python3 r1_program.py` →
  `Nama: Melatix | Umur: 24 | Kota: Jakarta | Umur 5 tahun lagi: 29` (24+5=29 ✓).

## L10 — Variabel, Tipe Data, dan Operator di Python (lessonId 10)
- Kuis putaran 1: indeks **0** — "1 dan string" (7%3=1, "25" string; benar).
- File: `lesson-10-variabel-tipe-data-operator/r1_diskon.py`
  (input nama + harga, diskon 20% jika harga > 100000, operator
  perbandingan `>` dan operator logika `and`).
- Verifikasi: input Budi/150000 → diskon Rp30000, total Rp120000 ✓;
  input Sari/80000 → diskon Rp0, total Rp80000 ✓ (kedua cabang benar).

## L11 — HTML Semantik dan Aksesibilitas untuk Pemula (lessonId 11)
- Kuis putaran 1: indeks **1** — `<main>` (benar).
- File: `lesson-11-html-semantik-aksesibilitas/r1_index.html`
  (halaman profil: header, nav, main, 3 section, footer, 1 h1, 4 h2,
  1 img dengan alt deskriptif, form kontak dengan 3 label yang cocok
  dengan id input nama/email/pesan).
- Verifikasi: hitung tag via grep + HTML parse OK ✓.

## L12 — CSS Layout: Flexbox dan Grid (lessonId 12)
- Kuis putaran 1: indeks **1** — `justify-content` (benar).
- File: `lesson-12-css-flexbox-grid/r1_index.html`
  (header Flexbox logo + menu; Grid 3 kolom berisi 6 kartu produk,
  masing-masing judul + harga + tombol; media query max-width 640px
  mengubah grid menjadi repeat(2, 1fr)).
- Verifikasi: 6 kartu / 6 h2 / 6 harga / 6 tombol, `display: flex` dan
  `display: grid` ada, `repeat(3, 1fr)` dan `repeat(2, 1fr)` ada,
  HTML parse OK ✓.

## Yang masih dibutuhkan dari parent
1. `completeLesson` lessonId 9, 10, 11, 12 dengan quizCorrect=true.
2. `generateReviewRound` per pelajaran → kirim isi review (exercise +
   quiz baru + quizAnswer) ke sesi subagent ini agar putaran 2 dan 3
   dikerjakan sebagai file review2_... / review3_... dengan data berbeda,
   lalu parent memanggil `completeReviewRound` dengan reviewId terkait.
