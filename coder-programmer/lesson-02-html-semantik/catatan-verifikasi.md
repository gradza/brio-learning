# Pelajaran 2 — HTML Semantik dan Aksesibilitas: Verifikasi

File: `profil.html`

## Struktur yang dibuat
- `<header>` berisi `<h1>Brio</h1>` dan `<nav>` dengan tautan #tentang, #hobi, #kontak
- `<main>` berisi 3 `<section>`: #tentang, #hobi, #kontak
- #tentang: `<h2>`, `<p>`, dan `<img src="foto.jpg" alt="Foto profil Brio sedang tersenyum di depan laptop">` (alt deskriptif)
- #hobi: `<h2>` + daftar hobi memakai `<ul>` (3 item)
- #kontak: `<h2>` + `<form>` dengan `<label for="nama">` + input nama, dan `<label for="email">` + input email, plus `<button type="submit">`
- `<footer>` dengan copyright 2026

## Pemeriksaan
- Satu `<h1>` saja (judul utama), lalu `<h2>` berurutan tanpa melompat level — baik untuk aksesibilitas & SEO.
- Tidak ada div soup: header/nav/main/section/footer dipakai sesuai makna, bukan `<div>` untuk semuanya.
- Setiap input formulir punya `<label>` yang terhubung via `for`/`id`.
- Tautan nav punya teks yang jelas, bukan "klik di sini".
- Verifikasi struktur dilakukan dengan membaca file dan memeriksa tag pembuka/penutup (lihat `profil.html`).

## Kuis
Pertanyaan: Tag HTML mana yang paling tepat untuk membungkus konten utama sebuah halaman web?
Jawaban benar: **`<main>`** (opsi 1).
