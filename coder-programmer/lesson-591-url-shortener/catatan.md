# 591 — System Design URL Shortener: Kecil tapi Kaya Pelajaran
Track: System Design & Karier | 26 Des 2026

## Konsep (kata sendiri)
Dua operasi: membuat kode pendek untuk URL panjang, dan redirect kode -> URL asal. Mulai dari kebutuhan (dibuat/hari, dibaca, masa berlaku). Bacaan jauh lebih banyak daripada tulisan, jadi cache sangat cocok. Kode dari ID unik naik yang dienkode base62 (huruf+angka) memberi kode singkat tanpa tabrakan; hash URL alternatifnya tetapi wajib menangani tabrakan. Produksi menambah rate limit anti-penyalahgunaan, masa berlaku, dan analitik klik.

## Latihan & uji
main.py prototipe in-memory: base62 teruji (0, 61, 62, ID besar tetap 5 karakter), buat+redirect, kode tak dikenal -> None (404), 10 redirect hanya 1x baca DB berkat cache, rate limit 5/menit menolak lalu pulih setelah jendela lewat. Assert lulus.

## Kuis
Q: Mengapa cache sangat cocok untuk URL shortener?
A: Karena pembacaan redirect jauh lebih sering daripada pembuatan tautan. Alasan: data yang sama dibaca berulang dan jarang berubah — profil ideal cache.

## Refleksi
Rasio baca:tulis adalah pertanyaan pertama system design; jawabannya menentukan hampir semua keputusan berikutnya.

## Catatan jujur
Prototipe in-memory Python stdlib, bukan endpoint HTTP/DB sungguhan; rencana cache+rate-limit justru sudah diimplementasikan di prototipe. Lokal, tanpa commit GitHub.
