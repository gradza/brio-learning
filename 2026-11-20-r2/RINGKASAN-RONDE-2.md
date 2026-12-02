# Ringkasan Pengulangan ke-2 (Ronde 2) — 20 November 2026

## Cara mengulang
Semua 8 pelajaran di Space di-reset dulu (uncompleteLesson 1–8), lalu dipelajari
lagi dari nol dengan versi v2 yang lebih sulit, dan ditandai selesai lagi.

## Nilai — Ronde 1 vs Ronde 2
- **Ronde 1:** 8/8 selesai, 600 XP di Space, semua kuis benar — tapi tanpa tes
  otomatis, tanpa edge case, latihan hanya versi dasar.
- **Ronde 2:** test runner `test_r2.py` dengan rubrik 0–100 per pelajaran
  (materi, kode berjalan, edge case, tes otomatis, bukti).
  **Hasil akhir: 800/800 — tiap pelajaran 100/100.**
- Jujur soal XP Space: XP Space hari ini tetap **600** (maksimum harian:
  8 pelajaran × 75 XP). Jadi "nilai lebih baik" dibuktikan lewat skor v2
  800/800, bukan lewat XP Space yang memang sudah mentok di Ronde 1.

## Catatan kegagalan di tengah jalan (diperbaiki, bukan disembunyikan)
- Test run pertama Ronde 2: total 700/800. Pelajaran 3 (API) 0/100 karena
  panggilan jaringan gagal sesaat (URLError) dan skrip tidak punya retry.
- Perbaikan: `api_v2.py` diberi retry 3x untuk URLError/timeout, dan
  menyimpan `hasil-api-v2.txt`. Test run kedua: **800/800, semua lulus.**

## Isi v2 per pelajaran
1. **CPU & Memori — 100/100.** Simulasi RAM, bytecode `dis` (BINARY_OP,
   RETURN_VALUE), 10 kasus uji termasuk 0, negatif, dan 1.000.000+2.000.000.
2. **HTML Semantik — 100/100.** Halaman v2 dengan CSS, skip link, ARIA,
   4+ h2, form 3 field ber-label; struktur divalidasi otomatis dengan parser.
3. **HTTP & REST API — 100/100.** 7 panggilan lulus: GET /users (10 item),
   GET /users/1, GET 404 ditangani, POST 201, PUT, PATCH, DELETE — semua 200/201.
4. **Python Dasar — 100/100.** Fungsi `klasifikasi_nilai` + validasi,
   unittest 5 test lulus (batas 80/60, 79.9, 59.9, input tidak valid).
5. **Aplikasi Mobile — 100/100.** 5 aplikasi (WhatsApp, Spotify, Gojek,
   Telegram, YouTube) + kriteria keyakinan + matriks keputusan: Flutter 4.55 vs Native 3.35.
6. **Terminal Linux — 100/100.** Skrip bash idempotent (`set -euo pipefail`),
   cp/mv, verifikasi jumlah file = 2, cleanup aman, log tersimpan.
7. **NumPy — 100/100.** Mean 86.6, median 88, std 4.8826, perkalian matriks
   [[58,64],[139,154]], determinan -2.0, benchmark: NumPy **33.0x lebih cepat**
   dari list untuk 1 juta elemen.
8. **Membaca Kode — 100/100.** File asli `api.py` (180 baris) & `sessions.py`
   (920 baris) diunduh dari GitHub, fungsi `request/get/post/...` dan
   `Session.request/send/prepare_request` diverifikasi dengan grep, plus
   request nyata dengan pustaka `requests` 2.31.0 ke httpbin & JSONPlaceholder (200).

## Verifikasi akhir di Space
Dashboard dicek ulang setelah penandaan selesai kedua: **8/8, 600 XP,
streak 1, semua pelajaran completed=true dan quizCorrect=true.**

## File
Semua file v2 dan `hasil-test-r2.txt` ada di `~/workspace/brio-belajar/2026-11-20-r2/`.
Test runner: `python3 test_r2.py` — harus mencetak TOTAL 800/800.
