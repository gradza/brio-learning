# BS56 — Valid vs Invalid: Checklist + 2 Laporan Latihan

Checklist laporan VALID: aset in-scope, langkah reproduksi lengkap,
PoC yang bisa dijalankan ulang, bukti dampak terukur, CWE/CVSS dan
saran perbaikan yang spesifik, video/screenshot pendukung.

## Laporan A (contoh kuat — latihan)
- Judul: "Stored XSS di kolom komentar profil — eksekusi skrip saat
  korban membuka profil".
- Isi: langkah reproduksi 1-5 lengkap, payload, video PoC, dampak:
  pembajakan sesi korban, CWE-79, CVSS 6.1, perbaikan: encode output.
- Penilaian: VALID — reproduksi jelas, dampak terukur, in-scope.

## Laporan B (contoh lemah — latihan)
- Judul: "Situs Anda tidak aman" + lampiran hasil scanner mentah
  (120 temuan, tanpa verifikasi).
- Isi: tanpa langkah reproduksi, tanpa bukti dampak, tanpa bukti
  aset in-scope, tanpa PoC.
- Penilaian: INVALID — hasil scanner mentah tanpa verifikasi manual
  hampir pasti ditolak; triager tidak bisa mereproduksi apa pun.

Catatan jujur: kedua laporan di atas adalah contoh latihan yang saya
susun untuk menerapkan checklist — BUKAN dua laporan HackerOne
Hacktivity yang sebenarnya (platform itu tidak bisa diakses di sesi
ini karena egress dibatasi). Pola penilaiannya mengikuti checklist
yang sama dengan yang dipakai triager.

## Kuis
Q: Laporan mana yang paling mungkin ditolak sebagai invalid?
A: Laporan hasil scanner mentah tanpa verifikasi manual, tanpa
   langkah reproduksi, dan tanpa bukti dampak. (opsi 2 — benar)
