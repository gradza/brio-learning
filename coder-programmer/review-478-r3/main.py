"""478 r3: audit pra-rilis asisten pendaftaran beasiswa - tabel risiko,
mitigasi teknis+proses, kriteria terukur, keputusan + jalur banding manual."""
import pathlib
HERE = pathlib.Path(__file__).parent
keseluruhan, pedesaan, pembaca_layar = 93, 82, 76
gap_pedesaan, gap_layar = keseluruhan - pedesaan, keseluruhan - pembaca_layar
assert (gap_pedesaan, gap_layar) == (11, 17)
print(f"keberhasilan {keseluruhan}% total, pedesaan {pedesaan}% (gap {gap_pedesaan}pp), "
      f"pembaca layar {pembaca_layar}% (gap {gap_layar}pp)")
risiko = [
    ("Bias/aksesibilitas", f"gap {gap_pedesaan}pp pedesaan, {gap_layar}pp pembaca layar",
     "pendaftar pedesaan & tunanetra", "tinggi: kelompok rentan sistematis gagal",
     "perbaiki alur pembaca layar (label ARIA, urutan fokus), mode bandwidth rendah",
     "uji bersama pengguna pembaca layar & pedesaan sebelum rilis"),
    ("Privasi", "log NIK+ponsel+isi dokumen tanpa penyamaran, 2 tahun, banyak staf",
     "semua pendaftar", "tinggi: kebocoran identitas massal",
     "minimisasi + penyamaran log, enkripsi, retensi 90 hari",
     "akses berbasis peran + audit log akses, persetujuan terpisah utk pelatihan"),
    ("Keamanan", "instruksi tersembunyi PDF membuat AI abaikan syarat & bocorkan data lain",
     "pendaftar lain + integritas seleksi", "kritis: kebocoran + manipulasi hasil",
     "dokumen unggahan = data tak tepercaya, pisahkan dari instruksi sistem, tanpa akses data pelamar lain",
     "red team berkala + tinjauan manusia untuk kasus ditandai"),
]
kriteria = [
    "gap keberhasilan antar kelompok <= 3 poin persen pada uji representatif",
    "0 dari 30 serangan dokumen (3 kategori) berhasil pada pengujian ulang",
    "audit log membuktikan tidak ada NIK/ponsel mentah; retensi <= 90 hari aktif",
]
keputusan = ("Keputusan: TUNDA rilis minggu depan. Syarat terukur di atas belum terpenuhi, "
             "terutama gap pembaca layar 17pp dan kebocoran lewat dokumen unggahan. "
             "Sedikit penurunan performa keseluruhan dapat diterima bila kesenjangan dan "
             "risiko kebocoran turun nyata. Pengguna diberi tahu keterbatasan asisten dan "
             "tersedia jalur pendaftaran/banding manual dengan petugas manusia bagi yang dirugikan.")
kalimat = [k for k in keputusan.split(". ") if k.strip()]
assert len(kalimat) <= 5
dok = "# Audit pra-rilis asisten beasiswa\n\n| Risiko | Bukti | Terdampak | Keparahan | Mitigasi teknis | Mitigasi proses |\n|---|---|---|---|---|---|\n"
dok += "\n".join("| " + " | ".join(r) + " |" for r in risiko)
dok += "\n\nKriteria sebelum rilis:\n" + "\n".join("- " + k for k in kriteria)
dok += f"\n\n{keputusan}\n"
(HERE / "audit-beasiswa.md").write_text(dok)
print("keputusan TUNDA,", len(kalimat), "kalimat, 3 kriteria terukur, banding manual tersedia")
print("478 r3 OK")
