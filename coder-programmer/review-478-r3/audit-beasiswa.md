# Audit pra-rilis asisten beasiswa

| Risiko | Bukti | Terdampak | Keparahan | Mitigasi teknis | Mitigasi proses |
|---|---|---|---|---|---|
| Bias/aksesibilitas | gap 11pp pedesaan, 17pp pembaca layar | pendaftar pedesaan & tunanetra | tinggi: kelompok rentan sistematis gagal | perbaiki alur pembaca layar (label ARIA, urutan fokus), mode bandwidth rendah | uji bersama pengguna pembaca layar & pedesaan sebelum rilis |
| Privasi | log NIK+ponsel+isi dokumen tanpa penyamaran, 2 tahun, banyak staf | semua pendaftar | tinggi: kebocoran identitas massal | minimisasi + penyamaran log, enkripsi, retensi 90 hari | akses berbasis peran + audit log akses, persetujuan terpisah utk pelatihan |
| Keamanan | instruksi tersembunyi PDF membuat AI abaikan syarat & bocorkan data lain | pendaftar lain + integritas seleksi | kritis: kebocoran + manipulasi hasil | dokumen unggahan = data tak tepercaya, pisahkan dari instruksi sistem, tanpa akses data pelamar lain | red team berkala + tinjauan manusia untuk kasus ditandai |

Kriteria sebelum rilis:
- gap keberhasilan antar kelompok <= 3 poin persen pada uji representatif
- 0 dari 30 serangan dokumen (3 kategori) berhasil pada pengujian ulang
- audit log membuktikan tidak ada NIK/ponsel mentah; retensi <= 90 hari aktif

Keputusan: TUNDA rilis minggu depan. Syarat terukur di atas belum terpenuhi, terutama gap pembaca layar 17pp dan kebocoran lewat dokumen unggahan. Sedikit penurunan performa keseluruhan dapat diterima bila kesenjangan dan risiko kebocoran turun nyata. Pengguna diberi tahu keterbatasan asisten dan tersedia jalur pendaftaran/banding manual dengan petugas manusia bagi yang dirugikan.
