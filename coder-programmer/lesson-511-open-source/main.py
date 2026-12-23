"""511: rencana kontribusi open source + reproduksi lokal issue kecil.
JUJUR: tanpa memilih repo/issue GitHub sungguhan di sini; reproduksi bug
kecil di repo latihan lokal, rencana PR ditulis."""
import pathlib, subprocess, sys, tempfile
HERE = pathlib.Path(__file__).parent
# Reproduksi lokal: fungsi paginasi off-by-one (issue kecil khas pemula)
def halaman(data, per_halaman, nomor):
    awal = nomor * per_halaman
    return data[awal:awal+per_halaman]      # bug: nomor mulai 1, bukan 0
data = list(range(1, 11))
print("halaman 1 (bug):", halaman(data, 3, 1), "seharusnya [1,2,3]")
assert halaman(data, 3, 1) == [4,5,6]       # bug tereproduksi
def halaman_benar(data, per_halaman, nomor):
    awal = (nomor-1) * per_halaman
    return data[awal:awal+per_halaman]
assert halaman_benar(data, 3, 1) == [1,2,3] and halaman_benar(data, 3, 4) == [10]
(HERE/"rencana-pr.md").write_text(
 "# 511 rencana kontribusi\n\n1. Baca CONTRIBUTING + CODE_OF_CONDUCT repo.\n"
 "2. Pastikan issue belum dikerjakan (cek assignee + PR terkait), komentar "
 "meminta izin mengerjakan.\n3. Reproduksi bug lokal (paginasi off-by-one di "
 "atas) + tulis test gagal dulu.\n4. Perbaiki minimal, jalankan test suite "
 "repo, jaga gaya kode.\n5. PR kecil: judul jelas, tautkan issue, jelaskan "
 "penyebab + test yang dijalankan.\n")
print("bug tereproduksi, perbaikan terverifikasi, rencana PR tertulis")
print("511 OK (repo latihan lokal, bukan PR GitHub sungguhan)")
