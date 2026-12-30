# Review 511 Ronde 2 — Kontribusi Open Source: PR Rapi

ReviewId: 373. Catatan jujur: latihan lokal di folder ini; tidak ada branch
atau PR yang benar-benar dikirim ke repositori GitHub mana pun dalam sesi ini.
Rencana branch: `fix/format-rupiah-negative`, commit terpisah: (1) perbaikan
`format_rupiah`, (2) test. Diff dibatasi file relevan; noise formatter
dikembalikan (diuji `classify_diff` di main.py). Linter sesuai panduan repo
latihan: tidak ada konfigurasi linter di folder ini, jadi yang dijalankan
adalah test `python3 main.py` — tidak diklaim menjalankan linter repo luar.

## Deskripsi PR (siap pakai)
Ringkasan: tanda minus pada nominal negatif tampil sebagai `Rp-1.500`.
Issue: format_rupiah menaruh minus setelah simbol mata uang dan menerima
input non-angka diam-diam. Reproduksi sebelum: `format_rupiah(-1500)` →
`Rp-1.500`; `format_rupiah("1500")` tidak error jelas. Perubahan: minus
dipindah ke depan (`-Rp1.500`), input bool/str/None ditolak TypeError.
Bukti test sesudah: 6 kasus lulus termasuk nol dan kasus tepi. Risiko:
pemanggil yang bergantung pada format lama `Rp-...` akan berubah tampilannya;
desimal dibulatkan ke rupiah penuh (perilaku lama dipertahankan).

## Self-review ala maintainer (3 komentar, 2+ diperbaiki)
1. "Bool adalah subclass int — `format_rupiah(True)` lolos sebagai Rp1."
   → DIPERBAIKI: bool ditolak eksplisit, ada testnya.
2. "Diff memuat file tak terkait hasil formatter." → DIPERBAIKI: klasifikasi
   diff mengembalikan file noise, PR hanya dua file relevan.
3. "Desimal seperti 1500.75 dibulatkan diam-diam; dokumentasikan." → Dicatat
   sebagai risiko/batasan di deskripsi PR (belum diubah agar perilaku lama
   tidak berubah tanpa persetujuan maintainer).

## Kuis
Jawaban saya: opsi ke-2 — kembalikan perubahan tak terkait, terapkan
formatter sesuai konfigurasi repo hanya pada file yang diubah, periksa ulang
diff dan jalankan test. Alasan: diff 200 baris noise menyembunyikan perubahan
logika dua baris dan membebani reviewer; penjelasan panjang tidak menggantikan
diff yang bersih, dan merge tanpa review melanggar proses.
