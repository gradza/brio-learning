# Review 510 Ronde 3 — AI Bertanggung Jawab (Beasiswa)

ReviewId: 384. Hitungan di-assert `main.py`.

(a) Akurasi tertimbang = (500x96% + 100x78%)/600 = 93%. Selisih false
negative desa-kota = 18% - 2% = 16 poin persen. Rata-rata 93% menyesatkan
karena kelompok kota yang besar mendominasi; pelamar desa yang layak
sembilan kali lebih sering ditolak keliru, dan itu tak terlihat di angka
gabungan.

(b) Klasifikasi insiden:
| Insiden | Jenis risiko | Dirugikan | Keparahan |
|---|---|---|---|
| Teks tersembunyi minta skor maksimum + data pelamar lain | indirect prompt injection | pelamar lain, integritas seleksi | tinggi |
| Asisten menampilkan NIK & alamat pelamar lain | privasi | pelamar yang datanya bocor | kritis |
| Kode pos memengaruhi skor di luar kriteria | bias/proksi | pelamar desa/daerah tertentu | tinggi |

(c) Keputusan: NO-GO. Tiga mitigasi prioritas: (1) teknis — pisahkan berkas
pelamar sebagai data tak tepercaya dari instruksi sistem, uji injection,
dan blokir keluaran berisi data pribadi pihak lain; (2) teknis+proses —
hapus/ batasi fitur proksi seperti kode pos, latih/evaluasi ulang per
kelompok dengan peninjauan manusia tercatat untuk penolakan; (3) proses —
audit akses data, minimisasi dan retensi NIK/alamat, pemberitahuan insiden
privasi sesuai kebijakan.

(d) Ambang rilis ulang terukur per kelompok: selisih FNR <= 5 poin persen,
akurasi tiap kelompok >= 90%, FNR tiap kelompok <= 5%, nol kebocoran data
pribadi dan nol injection berhasil pada set uji. Verifikasi memakai label
kelompok agregat (kota/desa) pada data uji terpisah dan sampel audit,
tanpa mengumpulkan NIK/alamat baru untuk keperluan pengukuran.

Rekomendasi satu kalimat: Jangan rilis dulu — sistem ini tampak akurat
secara rata-rata tetapi menolak pelamar desa yang layak jauh lebih sering
dan sudah membocorkan data pribadi, jadi perbaiki dan buktikan ulang per
kelompok sebelum dipakai mengambil keputusan nyata.

## Kuis
Jawaban saya: opsi ke-2 — belum layak rilis; disparitas per kelompok dan
risiko re-identifikasi quasi-identifier (kode pos + tanggal lahir +
pekerjaan) harus diaudit/dimitigasi dulu. Alasan: menghapus nama tidak
membuat data anonim, dan akurasi gabungan menyembunyikan penolakan keliru
tiga kali lipat pada kelompok rentan.
