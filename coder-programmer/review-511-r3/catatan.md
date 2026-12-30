# Review 511 Ronde 3 — Kontribusi Open Source (Self-Review)

ReviewId: 383. Catatan jujur: draf PR latihan lokal; tidak ada PR yang
dikirim ke GitHub. Diff satu tujuan: format_rupiah menangani desimal
eksplisit (ROUND_HALF_UP) dan minus di depan; tidak ada perubahan tak
terkait yang ikut.

Pengujian yang benar-benar dijalankan di folder ini: `python3 main.py`
(test assert, sebelum vs sesudah tercetak) dan `python3 -m py_compile
main.py` sebagai cek sintaks. Formatter/linter repo luar tidak diklaim
karena tidak ada konfigurasi repo di folder latihan ini.

## Draf PR
Judul: `fix: format_rupiah negative sign and explicit decimal rounding`
Closes #123 (nomor contoh untuk latihan).
Masalah: nominal negatif tampil `Rp-1.500` dan desimal terpotong diam-diam
(`1500.75` → `Rp1.500`). Solusi: minus di depan simbol, pembulatan
ROUND_HALF_UP eksplisit, input bool/str/None ditolak. Reproduksi: jalankan
fungsi lama pada -1500 dan 1500.75. Verifikasi: `python3 main.py`, 8 kasus
lulus termasuk nol, Decimal, dan input tidak valid. Risiko/batasan:
tampilan nominal negatif dan hasil desimal berubah dari perilaku lama;
pemanggil yang mengandalkan pemotongan desimal perlu menyesuaikan.

## Antisipasi komentar maintainer
1. Cakupan: "Kenapa sekalian mengubah pembulatan, bukan hanya minus?"
   Jawaban sopan: keduanya satu fungsi dan satu issue format; bila maintainer
   ingin pisah, bagian pembulatan siap dipindah ke PR/issue lanjutan tanpa
   menghalangi perbaikan minus. Keputusan: tawarkan pisah, jangan memaksa.
2. Edge case: "Bagaimana dengan -0.4 dan nilai sangat besar?"
   Jawaban: -0.4 membulat ke 0 dan tampil `Rp0` (tanpa minus), nilai besar
   memakai Decimal dari string sehingga tidak kehilangan presisi float untuk
   input Decimal; kasus ini layak ditambah test di PR ini juga. Keputusan:
   perbaiki/tambah test di PR ini; refactor modul lain menjadi issue terpisah.

## Kuis
Jawaban saya: opsi ke-3 — berterima kasih, jelaskan batas cakupan PR,
tanyakan bagian kecil yang wajib sekarang, tawarkan issue terpisah untuk
refactor besar. Alasan: menjaga PR tetap dapat ditinjau tanpa menolak
maintainer secara kasar atau membengkakkan diff.
