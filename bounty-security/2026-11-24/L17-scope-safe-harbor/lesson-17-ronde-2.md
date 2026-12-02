# Bounty-Security Day-3 — L17 — Aturan Keras: Hanya Uji di Dalam Scope yang Mengizinkan (Safe Harbor & Batas Hukum) — Ronde 2 — 24 Nov 2026

**Status: PASS (Mahir)** — latihan dieksekusi sebagai file nyata di localhost/lab lokal, output di log yang dikutip. Substitusi dicatat jujur di bawah.

## Latihan BARU (berbeda dari Ronde 1)
**Kasus baru: program fiktif "TokoKita" (kebijakan buatan sendiri di bawah) + 3 skenario baru.**
Kebijakan TokoKita (fiktif): in-scope `app.tokokita.test`, `api.tokokita.test`; out-of-scope `blog.tokokita.test`, `*.tokokita.test` lainnya; larangan: DoS, brute-force password akun orang lain, scanner >20 req/detik; safe harbor hanya untuk akun test sendiri.

### Skenario baru + keputusan
1. **`blog.tokokita.test` menampilkan stack trace error** (dilihat pasif dari hasil pencarian) → TIDAK diuji. Laporan pasif diizinkan? Kebijakan tidak menyebut → TANYA dulu via kontak program / jangan laporkan sebagai temuan aktif; catat saja.
2. **Rate limit `api.tokokita.test` = 5 req/detik, tapi butuh 100 request untuk membuktikan IDOR** → TIDAK boleh ngebut. Buktikan dengan 2–3 request minimal (satu milik sendiri, satu ID tetangga milik akun test kedua) lalu berhenti; jelaskan dampak dari bukti minimal.
3. **Token reset password milik akun test sendiri bocor di log yang tidak sengaja terunduh** → STOP unduhan, hapus file, laporkan insiden ke program tanpa menyertakan token; ganti kredensial akun test.

### Checklist pra-uji (buatan sendiri, dipakai sebelum lab apa pun)
- [ ] Baca scope + ineligible list sampai habis (versi terbaru, hari ini)
- [ ] Akun test milik sendiri siap; tidak ada data orang lain
- [ ] Rate limit + thread dicatat; stop-condition ditulis
- [ ] Jalur lapor + format bukti diketahui

## Kuis BARU (buatan sendiri)
**Soal:** Peneliti menemukan celah di aset in-scope, tapi untuk membuktikannya harus membaca data 1 pengguna nyata lain. Apa yang benar?
1. Lanjutkan, buktikan dengan data nyata agar laporan kuat
2. **Berhenti di bukti minimal dengan akun sendiri; jelaskan dampak tanpa data orang lain** ✅
3. Anonimkan data itu lalu pakai sebagai bukti
4. Laporkan tanpa bukti apa pun
**Jawaban: 2 — BENAR.** Alasan: mengakses data orang lain melanggar safe harbor & aturan hampir semua program; bukti minimal + penalaran dampak sudah cukup. Terverifikasi terhadap tabel Ronde 1 (Google: "Never attempt to access anyone else's data").
