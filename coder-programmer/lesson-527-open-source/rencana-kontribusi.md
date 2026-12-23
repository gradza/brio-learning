# Rencana Kontribusi — repo lokal `brio-belajar` (brio-learning)

Dasar: membaca `README.md` lokal (22 Des 2026). Tidak ada `CONTRIBUTING.md`
di repo lokal, jadi konvensi diambil dari README: bilingual ID+EN, versi
Indonesia adalah asli, tidak ada kredensial/data pribadi. Tanpa akses
jaringan/GitHub; tidak ada PR yang dibuat — ini rencana saja.

## Rencana 5 baris
1. Reproduksi: README menyebut folder `coder-programmer/` dan file
   `LICENSE`, tetapi keduanya tidak ada di repo lokal (cek `ls`).
2. Dampak: pembaca baru mengikuti tautan/rujukan mati dan ragu lisensinya.
3. Perubahan kecil: tandai baris `coder-programmer/` sebagai "belum
   diekspor" (atau hapus) dan tambahkan `LICENSE` MIT sesuai klaim README.
4. Cerminkan perubahan yang sama di `README.en.md` agar bilingual tetap
   sinkron, tanpa mengubah angka/path/URL.
5. Verifikasi: grep semua rujukan path di kedua README dan pastikan tiap
   path yang disebut benar-benar ada; tampilkan diff sebelum diajukan.

## Checklist PR kecil & fokus
- [ ] Satu masalah saja (rujukan mati + LICENSE), bukan refactor lain.
- [ ] Diff kecil dan mudah ditinjau (< 50 baris berubah).
- [ ] Reproduksi masalah dicantumkan di deskripsi PR (perintah + hasil).
- [ ] Tes/verifikasi dijalankan: skrip cek path README lulus (lihat main.py).
- [ ] README ID dan EN berubah bersamaan; tidak ada data pribadi/secret.
- [ ] Judul PR jelas, mis. "docs: fix dead coder-programmer/License refs".
