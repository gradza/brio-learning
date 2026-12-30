# Review 512 Ronde 3 — Technical Writing dan Mentoring

ReviewId: 382. Respons mentoring lengkap ada sebagai `RESPONSE` di main.py
(<=350 kata, divalidasi assert): dibuka 3 pertanyaan klarifikasi (bagian
mana yang lambat, bukti pengukuran dan target, seberapa sering data berubah
dan toleransi basi), membandingkan optimasi query/indeks vs cache Redis
dengan trade-off biaya, kompleksitas, dan risiko data basi, memberi kriteria
keputusan kapan masing-masing layak (termasuk kapan cache tidak tepat),
menutup eksperimen verifikasi 30 menit dengan metrik p95 sebelum-sesudah dan
kondisi yang membuktikan dugaan awal salah (indeks saja mencapai target),
lalu satu pertanyaan refleksi agar junior menyimpulkan langkah berikutnya.
Tidak ada ADR dan tidak ada langkah implementasi langsung, sesuai exercise.

## Kuis
Jawaban saya: opsi ke-3 — jelaskan konteks data sering berubah sehingga
offset berisiko duplikat/terlewat, bandingkan trade-off cursor (stabil
tetapi sulit melompat halaman acak), tunjukkan cara menguji dengan
menyisipkan data saat berpindah halaman. Alasan: itulah menjelaskan
keputusan beserta batas dan verifikasinya, bukan sekadar langkah, standar
tim, atau menyuruh membaca dokumentasi sendirian.
